import uuid
import time
import subprocess
import os
import socketio
import re
import platform
import socket
import json
import csv

# --- CONFIGURATION ---
# IMPORTANT: Replace this with your Render URL after deployment!
SERVER_URL = "https://certiwipe-annihilator.onrender.com" 

sio = socketio.Client(reconnection_attempts=5, reconnection_delay=3)
machine_id = ':'.join(['{:02x}'.format((uuid.getnode() >> i) & 0xff) for i in range(0, 8*6, 8)][::-1])
current_wipe_process = None

def analyze_drives():
    physical_drives = []
    current_os = platform.system()
    try:
        if current_os == "Linux":
            result = subprocess.run(['lsblk', '-J', '-o', 'NAME,SIZE,MODEL'], capture_output=True, text=True, check=True)
            drives_data = json.loads(result.stdout)
            physical_drives = [d for d in drives_data['blockdevices'] if d['type'] == 'disk']
        elif current_os == "Windows":
            command = "wmic diskdrive get model,size,name /format:csv"
            result = subprocess.run(command, capture_output=True, text=True, check=True, shell=True, creationflags=0x08000000)
            reader = csv.reader(result.stdout.strip().splitlines())
            next(reader)  # Skip header
            for row in reader:
                if len(row) >= 4 and row[1]:  # Ensure we have enough columns and model exists
                    try:
                        model = row[1] if row[1] else "Unknown"
                        name = row[2] if len(row) > 2 and row[2] else "Unknown"
                        size_str = row[3] if len(row) > 3 and row[3] else "0"
                        if size_str and size_str.isdigit() and int(size_str) > 0:
                            size_gb = int(size_str) / (1024**3)
                            physical_drives.append({'name': name, 'size': f'{size_gb:.2f}G', 'model': model})
                    except (ValueError, IndexError) as e:
                        continue  # Skip malformed rows
        sio.emit('drive_info', {'machine_id': machine_id, 'drives': physical_drives})
    except Exception as e:
        print(f"Error: {e}")

def execute_wipe(target_drive_path, passes=1):
    global current_wipe_process
    start_time = time.time()
    try:
        if not os.path.exists(target_drive_path):
            sio.emit('agent_status_update', {'machine_id': machine_id, 'status': 'Error', 'message': f'Target path does not exist: {target_drive_path}'})
            sio.emit('agent_log_update', {'machine_id': machine_id, 'log_line': f'Error: Target path does not exist: {target_drive_path}\n'})
            return
        
        file_size_bytes = os.path.getsize(target_drive_path)
        sio.emit('agent_status_update', {'machine_id': machine_id, 'status': 'Wiping', 'progress': 0})
        sio.emit('agent_log_update', {'machine_id': machine_id, 'log_line': f'Starting wipe operation: {target_drive_path} ({passes} passes)\n'})
        
        # Use shred on Linux, warn on Windows (shred doesn't exist on Windows)
        current_os = platform.system()
        if current_os == "Windows":
            sio.emit('agent_log_update', {'machine_id': machine_id, 'log_line': 'Warning: shred command not available on Windows. This is a demo using dummy_disk.img\n'})
            sio.emit('agent_status_update', {'machine_id': machine_id, 'status': 'Error', 'message': 'shred not available on Windows. Use Linux for real disk wiping.'})
            return
        
        command = ['shred', '-v', '-n', str(passes), '-z', '-u', target_drive_path]
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1, universal_newlines=True)
        current_wipe_process = process
        last_progress, last_progress_time = 0, start_time

        for line in iter(process.stdout.readline, ''):
            if not line:
                break
            line = line.rstrip() + '\n'
            sio.emit('agent_log_update', {'machine_id': machine_id, 'log_line': line})
            match = re.search(r'(\d+)%', line)
            if match:
                progress = int(match.group(1))
                sio.emit('agent_status_update', {'machine_id': machine_id, 'status': 'Wiping', 'progress': progress})
                current_time = time.time()
                if current_time - last_progress_time > 1:
                    bytes_wiped = file_size_bytes * ((progress - last_progress) / 100.0)
                    speed = bytes_wiped / (current_time - last_progress_time) if (current_time - last_progress_time) > 0 else 0
                    speed_mb_s = speed / (1024*1024)
                    remaining_bytes = file_size_bytes * ((100 - progress) / 100.0)
                    etr_seconds = (remaining_bytes / speed) if speed > 0 else 0
                    etr_formatted = time.strftime('%M:%S', time.gmtime(etr_seconds)) if etr_seconds > 0 else "--:--"
                    sio.emit('wipe_metrics', {'machine_id': machine_id, 'speed': speed_mb_s, 'etr': etr_formatted})
                    last_progress, last_progress_time = progress, current_time
        
        process.wait()
        current_wipe_process = None
        if process.returncode == 0:
            sio.emit('agent_status_update', {'machine_id': machine_id, 'status': 'Complete', 'progress': 100})
            sio.emit('agent_log_update', {'machine_id': machine_id, 'log_line': 'Wipe operation completed successfully.\n'})
        else:
            sio.emit('agent_status_update', {'machine_id': machine_id, 'status': 'Error', 'message': f'Wipe process exited with code {process.returncode}'})
            sio.emit('agent_log_update', {'machine_id': machine_id, 'log_line': f'Wipe process exited with code {process.returncode}\n'})
    except KeyboardInterrupt:
        current_wipe_process = None
        sio.emit('agent_status_update', {'machine_id': machine_id, 'status': 'Cancelled', 'progress': 0})
        sio.emit('agent_log_update', {'machine_id': machine_id, 'log_line': 'Wipe operation interrupted.\n'})
    except Exception as e:
        current_wipe_process = None
        sio.emit('agent_status_update', {'machine_id': machine_id, 'status': 'Error', 'message': str(e)})
        sio.emit('agent_log_update', {'machine_id': machine_id, 'log_line': f'Error during wipe: {str(e)}\n'})

@sio.event
def connect():
    print("Connected to server.")
    sio.emit('register_agent', {'machine_id': machine_id, 'hostname': socket.gethostname(), 'os': platform.system()})
    sio.start_background_task(analyze_drives)

@sio.on('wipe_command')
def on_wipe_command(data):
    if os.path.exists("dummy_disk.img"):
        sio.start_background_task(execute_wipe, "dummy_disk.img", data.get('passes', 1))

@sio.on('cancel_wipe')
def on_cancel_wipe(data):
    global current_wipe_process
    if current_wipe_process:
        try:
            current_wipe_process.terminate()
            current_wipe_process = None
            sio.emit('agent_status_update', {'machine_id': machine_id, 'status': 'Cancelled', 'progress': 0})
            sio.emit('agent_log_update', {'machine_id': machine_id, 'log_line': 'Wipe operation cancelled by user.\n'})
        except Exception as e:
            sio.emit('agent_log_update', {'machine_id': machine_id, 'log_line': f'Error cancelling wipe: {str(e)}\n'})

if __name__ == "__main__":
    sio.connect(SERVER_URL)
    sio.wait()
