import os
import sys
import json
import hashlib
from datetime import datetime
from functools import wraps

from flask import Flask, render_template, request, session, redirect, url_for, jsonify
from flask_socketio import SocketIO, emit, join_room
from flask_cors import CORS

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
CORS(app) # Crucial: Allows your local agent to connect to the cloud server

# Use threading mode for Windows, eventlet for Linux/production
# Threading mode works better for Windows local development
if sys.platform == 'win32':
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')
else:
    # For Linux/production (Render/Railway), use eventlet
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode='eventlet')

agents = {}
audit_log = []  # Store audit trail
statistics = {
    'total_wipes': 0,
    'total_data_wiped_gb': 0,
    'active_agents': 0,
    'completed_operations': 0,
    'failed_operations': 0
}

# Simple authentication (in production, use proper password hashing)
ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME', 'admin')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')  # Change in production!

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def log_audit(event_type, details):
    """Log all operations for audit trail"""
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'event_type': event_type,
        'details': details,
        'user': session.get('username', 'system')
    }
    audit_log.append(log_entry)
    # Keep only last 1000 entries
    if len(audit_log) > 1000:
        audit_log.pop(0)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['logged_in'] = True
            session['username'] = username
            log_audit('login', {'username': username})
            return redirect(url_for('index'))
        return render_template('login.html', error='Invalid credentials')
    return render_template('login.html')

@app.route('/logout')
def logout():
    log_audit('logout', {'username': session.get('username')})
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def index():
    """Serves the main dashboard page."""
    return render_template('index.html')

@app.route('/about')
@login_required
def about():
    """About/Overview page"""
    return render_template('about.html')

@app.route('/settings')
@login_required
def settings():
    """Settings/Configuration page"""
    return render_template('settings.html')

@app.route('/history')
@login_required
def history():
    """History/Logs viewing page"""
    return render_template('history.html')

@app.route('/help')
@login_required
def help_page():
    """Help/Documentation page"""
    return render_template('help.html')

@app.route('/api/statistics')
@login_required
def get_statistics():
    """API endpoint for statistics"""
    stats = statistics.copy()
    stats['active_agents'] = len(agents)
    stats['total_logs'] = len(audit_log)
    return jsonify(stats)

@app.route('/api/audit-log')
@login_required
def get_audit_log():
    """API endpoint for audit log"""
    event_type = request.args.get('event_type', None)
    limit = int(request.args.get('limit', 100))
    
    filtered_log = audit_log
    if event_type:
        filtered_log = [log for log in audit_log if log.get('event_type') == event_type]
    
    return jsonify(filtered_log[-limit:])  # Last N entries

@app.route('/api/export-audit')
@login_required
def export_audit():
    """Export audit log as JSON"""
    from flask import Response
    log_audit('export_audit', {})
    return Response(
        json.dumps(audit_log, indent=2),
        mimetype='application/json',
        headers={'Content-Disposition': 'attachment; filename=audit_log.json'}
    )

@socketio.on('connect')
def handle_connect():
    emit('update_agent_list', agents)

@socketio.on('register_agent')
def handle_agent_registration(data):
    machine_id = data.get('machine_id')
    if machine_id:
        agents[machine_id] = {
            'sid': request.sid,
            'hostname': data.get('hostname'),
            'os': data.get('os'),
            'connected_at': datetime.now().isoformat(),
            'status': 'Online'
        }
        join_room(machine_id)
        log_audit('agent_connected', {'machine_id': machine_id, 'hostname': data.get('hostname')})
        socketio.emit('update_agent_list', agents)
        statistics['active_agents'] = len(agents)

@socketio.on('drive_info')
def handle_drive_info(data):
    socketio.emit('drive_info_update', data)

@socketio.on('wipe_metrics')
def handle_wipe_metrics(data):
    socketio.emit('wipe_metrics_update', data)

@socketio.on('trigger_wipe')
def handle_wipe_command(data):
    target = data.get('machine_id')
    passes = data.get('passes', 1)
    if target in agents:
        log_audit('wipe_initiated', {
            'machine_id': target,
            'hostname': agents[target].get('hostname'),
            'passes': passes,
            'initiated_by': session.get('username', 'unknown')
        })
        statistics['total_wipes'] += 1
    socketio.emit('wipe_command', {'passes': passes}, room=target)

@socketio.on('trigger_cancel')
def handle_cancel_command(data):
    target = data.get('machine_id')
    socketio.emit('cancel_wipe', {}, room=target)

@socketio.on('agent_status_update')
def handle_agent_status(data):
    machine_id = data.get('machine_id')
    status = data.get('status')
    
    if machine_id in agents:
        agents[machine_id]['status'] = status
        
        if status == 'Complete':
            statistics['completed_operations'] += 1
            log_audit('wipe_completed', {
                'machine_id': machine_id,
                'hostname': agents[machine_id].get('hostname')
            })
        elif status == 'Error':
            statistics['failed_operations'] += 1
            log_audit('wipe_failed', {
                'machine_id': machine_id,
                'hostname': agents[machine_id].get('hostname'),
                'error': data.get('message', 'Unknown error')
            })
    
    socketio.emit('agent_status_update', data)

@socketio.on('agent_log_update')
def handle_agent_log(data):
    socketio.emit('agent_log_update', data)

@socketio.on('disconnect')
def handle_disconnect():
    for mid, info in list(agents.items()):
        if info['sid'] == request.sid:
            log_audit('agent_disconnected', {
                'machine_id': mid,
                'hostname': info.get('hostname')
            })
            del agents[mid]
            statistics['active_agents'] = len(agents)
            socketio.emit('update_agent_list', agents)
            break

if __name__ == '__main__':
    # Render assigns a dynamic PORT; this line captures it
    port = int(os.environ.get('PORT', 5000))
    print("=" * 50)
    print("CertiWipe Server Starting...")
    print("=" * 50)
    print(f"Server running at http://127.0.0.1:{port}")
    print(f"Dashboard available at http://127.0.0.1:{port}/")
    print("=" * 50)
    try:
        socketio.run(app, host='0.0.0.0', port=port, debug=True, allow_unsafe_werkzeug=True)
    except Exception as e:
        print(f"Error starting server: {e}")
        import traceback
        traceback.print_exc()