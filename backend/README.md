# Backend - FastAPI IoT Sensor Dashboard

FastAPI backend service for the IoT Sensor Dashboard.

## 📁 Project Structure

```
backend/
├── app/                      # Main application package
│   ├── __init__.py          # Package initialization
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Configuration & environment variables
│   ├── database.py          # MongoDB connection & operations
│   ├── models.py            # Pydantic schemas/models
│   ├── websocket.py         # WebSocket connection manager
│   ├── mqtt_handler.py      # MQTT client & message handling
│   └── routes/              # API route modules
│       ├── __init__.py      # Routes package init
│       ├── data.py          # /api/data/* endpoints
│       ├── devices.py       # /api/devices endpoint
│       └── health.py        # Health check endpoints
├── main.py                  # Legacy entry point (backwards compatible)
├── requirements.txt         # Python dependencies
├── Dockerfile              # Container configuration
└── README.md               # This file
```

## 🚀 Local Development Setup

### Using uv (Recommended)

1. **Create virtual environment:**
   ```bash
   uv venv .venv --python 3.11
   ```

2. **Activate virtual environment:**
   ```bash
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   uv pip install -r requirements.txt
   ```

4. **Run the server:**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

### Using pip (Alternative)

1. **Create virtual environment:**
   ```bash
   python3.11 -m venv .venv
   source .venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the server:**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

## ⚙️ Environment Variables

Set these environment variables or create a `.env` file:

| Variable | Default | Description |
|----------|---------|-------------|
| `MQTT_BROKER` | `mosquitto` | MQTT broker hostname |
| `MQTT_PORT` | `1883` | MQTT broker port |
| `MONGODB_URL` | `mongodb://mongodb:27017` | MongoDB connection string |
| `MONGODB_DB` | `iot_sensors` | MongoDB database name |
| `LOG_LEVEL` | `INFO` | Logging level (DEBUG, INFO, WARNING, ERROR) |

Example `.env` file:
```env
MQTT_BROKER=mosquitto
MQTT_PORT=1883
MONGODB_URL=mongodb://mongodb:27017
MONGODB_DB=iot_sensors
LOG_LEVEL=INFO
```

## 🔌 API Endpoints

### Health & Status
| Endpoint | Method | Description |
|----------|--------|-------------|
| `GET /` | GET | Basic API status |
| `GET /health` | GET | Detailed health check with component status |

### Sensor Data
| Endpoint | Method | Description |
|----------|--------|-------------|
| `GET /api/data/latest` | GET | Get latest sensor reading (optional: `?device_id=esp_01`) |
| `GET /api/data/history` | GET | Get historical data (`?device_id=esp_01&limit=20`) |

### Devices
| Endpoint | Method | Description |
|----------|--------|-------------|
| `GET /api/devices` | GET | Get list of all unique device IDs |

### WebSocket
| Endpoint | Description |
|----------|-------------|
| `WS /ws` | Real-time sensor data stream |

## 📖 API Documentation

When running locally, access the interactive API docs:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## 🐳 Docker

The backend is containerized and runs as part of the Docker Compose setup.

**Build and run with Docker Compose:**
```bash
docker-compose up --build backend
```

**View logs:**
```bash
docker-compose logs -f backend
```

## 🧪 Development Tips

### Code Structure

- **`config.py`** - All settings and environment variables
- **`database.py`** - MongoDB operations and connection management
- **`models.py`** - Pydantic models for request/response validation
- **`websocket.py`** - WebSocket connection manager
- **`mqtt_handler.py`** - MQTT client for sensor data ingestion
- **`routes/`** - Modular API endpoints organized by domain

### Adding New Endpoints

1. Create a new file in `app/routes/` (e.g., `alerts.py`)
2. Define your router: `router = APIRouter(prefix="/api/alerts", tags=["Alerts"])`
3. Add your endpoints
4. Import and include router in `app/routes/__init__.py`
5. Include router in `app/main.py`

### Logging

The application uses Python's built-in logging module. Set `LOG_LEVEL` environment variable to control verbosity:
- `DEBUG` - Detailed diagnostic output
- `INFO` - General operational messages (default)
- `WARNING` - Warning messages
- `ERROR` - Error messages only
