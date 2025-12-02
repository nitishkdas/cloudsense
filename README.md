# IoT Sensor Dashboard - Cloud-Based Real-Time Monitoring System

A complete IoT monitoring system that collects sensor data from multiple ESP32 devices via MQTT, stores it in MongoDB, and displays real-time updates on a React dashboard. All services are containerized with Docker and designed for deployment on GCP.

## 🏗️ Architecture

```
ESP32 Devices (NTP) → Mosquitto MQTT Broker → FastAPI Backend → MongoDB
                                                      ↓
                                              WebSocket → React Dashboard → Nginx
```

## 🚀 Tech Stack

- **Backend:** FastAPI (Python)
- **Frontend:** React + Vite
- **Database:** MongoDB
- **MQTT Broker:** Mosquitto
- **Reverse Proxy:** Nginx
- **Containerization:** Docker + Docker Compose
- **Cloud:** GCP VM (Ubuntu 22.04)

## 📋 Prerequisites

- Docker and Docker Compose installed
- GCP VM with Ubuntu 22.04 (or local machine for testing)
- ESP32 development boards with DHT22/DHT11 sensors
- Arduino IDE (for ESP32 firmware)
- **For local development:** `uv` package manager (optional but recommended) or Python 3.11+

## 🛠️ Setup Instructions

### 1. Clone and Navigate

```bash
cd /home/luffy/work/cc_project
```

### 2. Local Development Setup (Optional)

For local backend development with `uv`:

```bash
cd backend
./setup.sh  # Or manually: uv venv .venv --python 3.11 && source .venv/bin/activate && uv pip install -r requirements.txt
source .venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

See `backend/README.md` for more details.

### 3. Configure Environment (Optional)

Create a `.env` file in the root directory (or use defaults):

```env
MQTT_BROKER=mosquitto
MQTT_PORT=1883
MONGODB_URL=mongodb://mongodb:27017
MONGODB_DB=iot_sensors
```

### 4. Build and Start Services

```bash
docker-compose up --build -d
```

This will start:
- Mosquitto MQTT broker (port 1883)
- MongoDB (port 27017, internal)
- FastAPI backend (port 8000, internal)
- React frontend (built and served via Nginx)
- Nginx reverse proxy (port 80)

### 5. Access the Dashboard

Open your browser and navigate to:
- **Local:** `http://localhost`
- **GCP VM:** `http://<your-vm-ip>`

### 6. Configure ESP32 Devices

1. Open `esp32_firmware/esp32_sensor.ino` in Arduino IDE
2. Update WiFi credentials:
   ```cpp
   const char* ssid = "YOUR_WIFI_SSID";
   const char* password = "YOUR_WIFI_PASSWORD";
   ```
3. Update MQTT broker IP (your GCP VM IP):
   ```cpp
   const char* mqtt_server = "YOUR_GCP_VM_IP";
   ```
4. Set unique device ID for each ESP32:
   ```cpp
   const char* device_id = "esp_01";  // Change for each device
   ```
5. Upload to ESP32

See `esp32_firmware/README.md` for detailed instructions.

## 📡 MQTT Topics

- **Subscribe:** `sensors/+/data` (wildcard for all devices)
- **Publish:** `sensors/<device_id>/data`

## 🔌 API Endpoints

### REST APIs

- `GET /api/data/latest?device_id=<device_id>` - Get latest reading
- `GET /api/data/history?device_id=<device_id>&limit=20` - Get historical data
- `GET /api/devices` - Get list of all devices

### WebSocket

- `WS /ws` - Real-time sensor data stream

## 📊 Features

- ✅ Multi-device support
- ✅ Real-time data visualization with charts
- ✅ Historical data table (last 20 readings)
- ✅ Online/offline device status
- ✅ Auto-detection of new devices
- ✅ WebSocket reconnection with exponential backoff
- ✅ Responsive dashboard UI

## 🐳 Docker Services

| Service | Container Name | Port | Description |
|---------|---------------|------|-------------|
| Mosquitto | `iot_mosquitto` | 1883 | MQTT broker |
| MongoDB | `iot_mongodb` | 27017 | Database |
| FastAPI | `iot_backend` | 8000 | Backend API |
| React | `iot_frontend` | - | Frontend (built) |
| Nginx | `iot_nginx` | 80 | Reverse proxy |

## 📁 Project Structure

```
cc_project/
├── backend/              # FastAPI backend
│   ├── main.py          # Main application
│   ├── requirements.txt # Python dependencies
│   └── Dockerfile       # Backend container
├── frontend/            # React frontend
│   ├── src/
│   │   ├── components/  # React components
│   │   ├── App.jsx      # Main app component
│   │   └── main.jsx     # Entry point
│   ├── package.json     # Node dependencies
│   └── Dockerfile       # Frontend container
├── nginx/               # Nginx configuration
│   └── nginx.conf       # Reverse proxy config
├── mosquitto/           # MQTT broker config
│   └── config/
│       └── mosquitto.conf
├── esp32_firmware/      # ESP32 Arduino code
│   ├── esp32_sensor.ino # Main firmware
│   └── README.md        # Firmware instructions
├── docker-compose.yml   # Docker orchestration
└── README.md           # This file
```

## 🔧 Troubleshooting

### Services not starting

```bash
# Check logs
docker-compose logs

# Restart services
docker-compose restart

# Rebuild containers
docker-compose up --build -d
```

### ESP32 not connecting to MQTT

1. Verify MQTT broker IP is correct
2. Check firewall rules (port 1883 should be open)
3. Verify WiFi connection on ESP32
4. Check Serial Monitor for error messages

### WebSocket connection issues

1. Verify Nginx configuration includes WebSocket upgrade headers
2. Check backend logs: `docker-compose logs backend`
3. Ensure frontend is using correct WebSocket URL

### Database connection errors

1. Check MongoDB container: `docker-compose ps mongodb`
2. Verify MongoDB URL in environment variables
3. Check backend logs for connection errors

## 🌐 GCP Deployment

1. **Create GCP VM:**
   - Ubuntu 22.04
   - Allow HTTP traffic (port 80)
   - Allow custom TCP port 1883 (for MQTT)

2. **SSH into VM:**
   ```bash
   gcloud compute ssh <instance-name> --zone=<zone>
   ```

3. **Install Docker:**
   ```bash
   sudo apt update
   sudo apt install docker.io docker-compose -y
   sudo usermod -aG docker $USER
   # Log out and back in
   ```

4. **Clone and deploy:**
   ```bash
   git clone <your-repo>
   cd cc_project
   docker-compose up --build -d
   ```

5. **Configure firewall:**
   ```bash
   gcloud compute firewall-rules create allow-mqtt \
     --allow tcp:1883 \
     --source-ranges 0.0.0.0/0
   ```

## 📝 Notes

- MQTT broker allows anonymous connections (for MVP)
- MongoDB data persists in Docker volume
- Frontend is built during Docker build and served as static files
- ESP32 devices publish data every 5 seconds
- Device online status is based on last 10 seconds of activity

## 🎓 For College Project

This project demonstrates:
- ✅ Containerization with Docker
- ✅ Microservices architecture
- ✅ Cloud deployment (GCP)
- ✅ Real-time communication (WebSocket)
- ✅ IoT integration (MQTT)
- ✅ Modern web stack (FastAPI, React)
- ✅ Reverse proxy pattern (Nginx)

## 📄 License

This project is for educational/demonstration purposes.

## 🤝 Contributing

This is a college project. Feel free to use and modify as needed.

