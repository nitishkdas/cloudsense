# ESP32 Simulator

A Python script that simulates ESP32 sensor devices for testing the IoT Dashboard without actual hardware.

## Setup

```bash
cd simulator
pip install -r requirements.txt
```

## Usage

```bash
# Simulate 1 device (default)
python esp32_simulator.py

# Simulate 3 devices
python esp32_simulator.py --devices 3

# Faster updates (every 2 seconds)
python esp32_simulator.py --interval 2

# Multiple devices with fast updates
python esp32_simulator.py --devices 3 --interval 2

# Connect to a different broker
python esp32_simulator.py --broker 192.168.1.100
```

## Options

| Option | Short | Default | Description |
|--------|-------|---------|-------------|
| `--broker` | `-b` | localhost | MQTT broker hostname |
| `--port` | `-p` | 1883 | MQTT broker port |
| `--devices` | `-d` | 1 | Number of devices to simulate |
| `--interval` | `-i` | 5.0 | Publish interval in seconds |
| `--prefix` | | esp | Device ID prefix |

## Example Output

```
============================================================
🚀 ESP32 Device Simulator
============================================================
   Broker:   localhost:1883
   Devices:  3
   Interval: 2s
============================================================

✅ Connected to MQTT broker at localhost:1883
📱 Simulated Devices:
   • esp_01 (base: 24.5°C, 55.2%)
   • esp_02 (base: 27.1°C, 62.8%)
   • esp_03 (base: 22.3°C, 48.9%)

📡 Publishing sensor data... (Ctrl+C to stop)
------------------------------------------------------------
[14:32:15] esp_01   │ 🌡️  24.3°C │ 💧  54.8%
[14:32:15] esp_02   │ 🌡️  27.5°C │ 💧  63.1%
[14:32:15] esp_03   │ 🌡️  22.1°C │ 💧  49.2%
```

