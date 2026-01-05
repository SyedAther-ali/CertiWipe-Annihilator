# CertiWipe - Enterprise Remote Data Sanitization Platform

![CertiWipe](https://img.shields.io/badge/CertiWipe-Enterprise-blue)
![Python](https://img.shields.io/badge/Python-3.8+-green)
![Flask](https://img.shields.io/badge/Flask-3.0+-red)
![License](https://img.shields.io/badge/License-MIT-yellow)

**CertiWipe** is a professional, enterprise-grade remote data sanitization platform designed for secure, centralized management of disk wiping operations across multiple machines. Built with modern web technologies and real-time communication, CertiWipe provides comprehensive control, monitoring, and auditing capabilities for data destruction operations.

## 🌟 Key Features

### 🔐 Security & Authentication
- **Secure Login System**: Password-protected access to the dashboard
- **Session Management**: Secure session handling with Flask sessions
- **Audit Logging**: Complete audit trail of all operations
- **Operation Tracking**: Track every wipe operation with timestamps and user attribution

### 📊 Real-Time Dashboard
- **Live Agent Monitoring**: Real-time status updates from all connected agents
- **Statistics Panel**: Comprehensive statistics including total wipes, success/failure rates, data wiped
- **Progress Tracking**: Real-time progress bars and metrics during wipe operations
- **Drive Information**: Automatic detection and display of all drives on agent machines

### 🚀 Advanced Wipe Algorithms
- **Quick Wipe** (1 Pass): Fast single-pass overwrite
- **Secure Wipe** (3 Passes): Multi-pass secure deletion
- **DoD 5220.22-M** (7 Passes): Department of Defense standard
- **Gutmann Method** (35 Passes): Maximum security multi-pass wipe

### 📈 Enterprise Features
- **Multi-Agent Support**: Manage multiple remote machines simultaneously
- **Cross-Platform**: Works on Windows and Linux systems
- **Export Capabilities**: Export audit logs in JSON format
- **Real-Time Logs**: Live streaming of wipe operation logs
- **Operation Cancellation**: Ability to cancel running operations

### 🎨 Professional UI/UX
- **Modern Cyberpunk Theme**: Sleek, professional dashboard design
- **Responsive Layout**: Works on desktop and tablet devices
- **Toast Notifications**: Real-time notifications for important events
- **Modal Confirmations**: Safety confirmations before destructive operations

## 🏗️ Architecture

### Technology Stack
- **Backend**: Python Flask with Flask-SocketIO
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Real-Time Communication**: WebSockets (Socket.IO)
- **Cross-Platform Compatibility**: Windows (threading) and Linux (eventlet)
- **Deployment Ready**: Supports Render, Railway, and other cloud platforms

### System Components

1. **Server (`server.py`)**
   - Flask web server with SocketIO
   - Authentication and session management
   - Real-time WebSocket communication
   - Audit logging and statistics tracking
   - REST API endpoints for data export

2. **Agent (`agent.py`)**
   - Lightweight client application
   - Automatic drive detection (Windows/Linux)
   - Secure connection to server
   - Real-time log streaming
   - Wipe operation execution

3. **Dashboard (`templates/index.html`)**
   - Real-time agent monitoring
   - Statistics and analytics
   - Operation controls
   - Audit log viewing

## 📋 Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Network connectivity between server and agents

## 🚀 Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd CertiWipe_Final
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables (Optional)
```bash
# Windows PowerShell
$env:PORT = "5000"
$env:ADMIN_USERNAME = "admin"
$env:ADMIN_PASSWORD = "your-secure-password"
$env:SECRET_KEY = "your-secret-key"

# Linux/Mac
export PORT=5000
export ADMIN_USERNAME=admin
export ADMIN_PASSWORD=your-secure-password
export SECRET_KEY=your-secret-key
```

### 4. Start the Server
```bash
python server.py
```

The server will start on `http://127.0.0.1:5000` (or your configured PORT).

### 5. Configure and Start Agents

Edit `agent.py` and set the `SERVER_URL`:
```python
SERVER_URL = "http://your-server-ip:5000"
```

Run the agent:
```bash
python agent.py
```

## 🔧 Configuration

### Default Credentials
- **Username**: `admin`
- **Password**: `admin123`

⚠️ **Important**: Change these credentials in production using environment variables!

### Server Configuration
- Default port: `5000`
- Configurable via `PORT` environment variable
- Supports `0.0.0.0` binding for network access

### Agent Configuration
- Update `SERVER_URL` in `agent.py` to point to your server
- Supports reconnection with automatic retry
- Configurable reconnection attempts and delays

## 📖 Usage Guide

### Starting a Wipe Operation

1. **Login** to the dashboard at `http://your-server:5000`
2. **Select Wipe Method** from the sidebar (Quick, Secure, DoD, or Gutmann)
3. **Choose Agent** from the connected agents list
4. **Click "Initiate Wipe"** button
5. **Confirm** by typing the agent's hostname
6. **Monitor** real-time progress, logs, and metrics

### Monitoring Operations

- **Real-Time Progress**: Watch progress bars update in real-time
- **Live Logs**: View detailed operation logs as they happen
- **Metrics**: Monitor speed (MB/s) and estimated time remaining (ETR)
- **Statistics**: View aggregate statistics in the sidebar

### Exporting Audit Logs

1. Click **"Export Audit Log"** button in the sidebar
2. Download will start automatically
3. Logs are in JSON format with complete operation history

## 🔒 Security Considerations

### Production Deployment
- ✅ Change default admin credentials
- ✅ Use strong `SECRET_KEY` for session encryption
- ✅ Enable HTTPS/TLS encryption
- ✅ Use firewall rules to restrict access
- ✅ Implement rate limiting
- ✅ Regular security updates

### Best Practices
- Use strong, unique passwords
- Restrict network access to trusted IPs
- Regularly review audit logs
- Keep dependencies updated
- Implement backup procedures

## 🌐 Deployment

### Deploy to Render/Railway

1. **Create `Procfile`**:
```
web: gunicorn --worker-class eventlet -w 1 server:app
```

2. **Set Environment Variables**:
   - `PORT`: Automatically set by platform
   - `ADMIN_USERNAME`: Your admin username
   - `ADMIN_PASSWORD`: Strong password
   - `SECRET_KEY`: Random secret key

3. **Deploy**:
   - Push to Git repository
   - Connect to Render/Railway
   - Set environment variables
   - Deploy!

### Docker Deployment (Optional)

Create `Dockerfile`:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "server.py"]
```

## 📊 API Endpoints

### WebSocket Events
- `connect`: Client connection
- `register_agent`: Agent registration
- `trigger_wipe`: Initiate wipe operation
- `trigger_cancel`: Cancel wipe operation
- `update_agent_list`: Agent list updates
- `agent_status_update`: Status changes
- `agent_log_update`: Log streaming
- `drive_info_update`: Drive information

### REST API
- `GET /`: Dashboard page
- `GET /login`: Login page
- `POST /login`: Authentication
- `GET /logout`: Logout
- `GET /api/statistics`: Get statistics (JSON)
- `GET /api/audit-log`: Get audit log (JSON)
- `GET /api/export-audit`: Export audit log (JSON file)

## 🧪 Testing

### Local Testing
1. Start server: `python server.py`
2. Create test file: `fsutil file createnew dummy_disk.img 10485760` (Windows)
3. Start agent: `python agent.py`
4. Access dashboard and test operations

### Testing Wipe Operations
- Use test files (dummy_disk.img) for safe testing
- Never test on production data without backups
- Verify operations on isolated test systems

## 📝 Project Structure

```
CertiWipe_Final/
├── server.py              # Main server application
├── agent.py               # Agent client application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/
│   ├── index.html        # Dashboard UI
│   └── login.html        # Login page
└── .gitignore           # Git ignore rules
```

## 🛠️ Development

### Adding New Features
- Follow existing code structure
- Maintain security best practices
- Update audit logging for new operations
- Test thoroughly before deployment

### Code Style
- Follow PEP 8 Python style guide
- Use meaningful variable names
- Add comments for complex logic
- Keep functions focused and modular

## 🤝 Contributing

This is a portfolio/internship project. For improvements:
1. Fork the repository
2. Create feature branch
3. Make changes
4. Test thoroughly
5. Submit pull request

## 📄 License

MIT License - See LICENSE file for details

## 👤 Author

Developed as a demonstration project showcasing:
- Full-stack web development
- Real-time communication systems
- Security-aware application design
- Enterprise application architecture
- Cross-platform compatibility

## 🎯 Future Enhancements

Potential improvements for production use:
- [ ] Database integration (PostgreSQL/MySQL)
- [ ] Role-based access control (RBAC)
- [ ] Email notifications
- [ ] Scheduled wipe operations
- [ ] Advanced reporting and analytics
- [ ] Multi-user support
- [ ] API authentication (JWT tokens)
- [ ] Docker containerization
- [ ] Kubernetes deployment support
- [ ] Advanced encryption for data in transit

## 📞 Support

For questions or issues:
- Review the documentation
- Check audit logs for error details
- Verify network connectivity
- Ensure all dependencies are installed

---

**Note**: This project is designed for educational and portfolio purposes. Use responsibly and in accordance with applicable laws and regulations regarding data destruction.

