#!/usr/bin/env python3
"""
ESP32 Device Simulator.

Simulates one or more ESP32 sensors publishing temperature and humidity
data to the MQTT broker. Useful for testing without actual hardware.

Usage:
    python esp32_simulator.py                    # Single device
    python esp32_simulator.py --devices 3        # Multiple devices
    python esp32_simulator.py --interval 2       # Custom interval (seconds)
    python esp32_simulator.py --broker localhost # Custom broker address
"""

import argparse
import json
import random
import time
import signal
import sys
from datetime import datetime

try:
    import paho.mqtt.client as mqtt
except ImportError:
    print("❌ paho-mqtt not installed. Run: pip install paho-mqtt")
    sys.exit(1)


class DeviceSimulator:
    """
    Simulates an ESP32 sensor device.
    
    Generates realistic temperature and humidity values with
    small random variations to simulate real sensor behavior.
    """
    
    def __init__(self, device_id: str, base_temp: float = 25.0, base_humidity: float = 60.0):
        """
        Initialize the device simulator.
        
        Args:
            device_id: Unique identifier for this simulated device
            base_temp: Base temperature to vary around (Celsius)
            base_humidity: Base humidity to vary around (%)
        """
        self.device_id = device_id
        self.base_temp = base_temp
        self.base_humidity = base_humidity
        self.temp_trend = 0  # Simulates gradual temperature changes
        self.humidity_trend = 0
    
    def read_sensor(self) -> dict:
        """
        Generate a simulated sensor reading.
        
        Returns:
            dict: Sensor data with device_id, temperature, humidity, timestamp
        """
        # Add larger random walk for visible fluctuation
        self.temp_trend += random.uniform(-1.5, 1.5)
        self.temp_trend = max(-10, min(10, self.temp_trend))  # Clamp trend to +/- 10 degrees
        
        self.humidity_trend += random.uniform(-3, 3)
        self.humidity_trend = max(-20, min(20, self.humidity_trend))
        
        # Generate values with significant noise
        temperature = round(
            self.base_temp + self.temp_trend + random.uniform(-1.0, 1.0), 
            1
        )
        humidity = round(
            self.base_humidity + self.humidity_trend + random.uniform(-2.0, 2.0), 
            1
        )
        
        # Clamp to valid ranges
        temperature = max(-40, min(80, temperature))
        humidity = max(0, min(100, humidity))
        
        return {
            "device_id": self.device_id,
            "temperature": temperature,
            "humidity": humidity,
            "timestamp": int(datetime.now().timestamp())
        }


class MQTTSimulator:
    """
    MQTT client for publishing simulated sensor data.
    """
    
    def __init__(self, broker: str, port: int = 1883, username: str = None, password: str = None):
        """
        Initialize the MQTT simulator.
        
        Args:
            broker: MQTT broker hostname
            port: MQTT broker port
            username: MQTT username (optional)
            password: MQTT password (optional)
        """
        self.broker = broker
        self.port = port
        self.client = mqtt.Client(client_id=f"simulator_{random.randint(1000, 9999)}")
        self.connected = False
        
        # Set MQTT authentication if credentials are provided
        if username and password:
            self.client.username_pw_set(username, password)
        
        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
    
    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self.connected = True
            print(f"✅ Connected to MQTT broker at {self.broker}:{self.port}")
        else:
            print(f"❌ Failed to connect. Return code: {rc}")
    
    def _on_disconnect(self, client, userdata, rc):
        self.connected = False
        print(f"⚠️  Disconnected from MQTT broker (rc={rc})")
    
    def connect(self) -> bool:
        """Connect to the MQTT broker."""
        try:
            self.client.connect(self.broker, self.port, keepalive=60)
            self.client.loop_start()
            time.sleep(1)  # Wait for connection
            return self.connected
        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False
    
    def publish(self, device_id: str, data: dict) -> bool:
        """
        Publish sensor data to MQTT topic.
        
        Args:
            device_id: Device identifier for topic
            data: Sensor data dictionary
            
        Returns:
            bool: True if published successfully
        """
        topic = f"sensors/{device_id}/data"
        payload = json.dumps(data)
        
        result = self.client.publish(topic, payload)
        return result.rc == mqtt.MQTT_ERR_SUCCESS
    
    def disconnect(self):
        """Disconnect from the MQTT broker."""
        self.client.loop_stop()
        self.client.disconnect()


def main():
    parser = argparse.ArgumentParser(
        description="ESP32 Device Simulator - Test IoT Dashboard without hardware"
    )
    parser.add_argument(
        "--broker", "-b",
        default="localhost",
        help="MQTT broker hostname (default: localhost)"
    )
    parser.add_argument(
        "--port", "-p",
        type=int,
        default=1883,
        help="MQTT broker port (default: 1883)"
    )
    parser.add_argument(
        "--devices", "-d",
        type=int,
        default=1,
        help="Number of devices to simulate (default: 1)"
    )
    parser.add_argument(
        "--interval", "-i",
        type=float,
        default=5.0,
        help="Publish interval in seconds (default: 5.0)"
    )
    parser.add_argument(
        "--prefix",
        default="esp",
        help="Device ID prefix (default: esp)"
    )
    parser.add_argument(
        "--username", "-u",
        default=None,
        help="MQTT username (optional, required if broker uses authentication)"
    )
    parser.add_argument(
        "--password", "-w",
        default=None,
        help="MQTT password (optional, required if broker uses authentication)"
    )
    
    args = parser.parse_args()
    
    # Setup signal handler for graceful shutdown
    running = True
    def signal_handler(sig, frame):
        nonlocal running
        print("\n🛑 Shutting down simulator...")
        running = False
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Print banner
    print()
    print("=" * 60)
    print("🚀 ESP32 Device Simulator")
    print("=" * 60)
    print(f"   Broker:   {args.broker}:{args.port}")
    print(f"   Devices:  {args.devices}")
    print(f"   Interval: {args.interval}s")
    print("=" * 60)
    print()
    
    # Create MQTT client
    mqtt_sim = MQTTSimulator(args.broker, args.port, args.username, args.password)
    
    if not mqtt_sim.connect():
        print()
        print("❌ Failed to connect to MQTT broker. Is it running?")
        print("   Try: docker-compose up -d mosquitto")
        print()
        sys.exit(1)
    
    # Create simulated devices with varying base values
    devices = []
    print("📱 Simulated Devices:")
    for i in range(args.devices):
        device_id = f"{args.prefix}_{str(i + 1).zfill(2)}"
        base_temp = random.uniform(20, 30)
        base_humidity = random.uniform(40, 70)
        devices.append(DeviceSimulator(device_id, base_temp, base_humidity))
        print(f"   • {device_id} (base: {base_temp:.1f}°C, {base_humidity:.1f}%)")
    
    print()
    print("📡 Publishing sensor data... (Ctrl+C to stop)")
    print("-" * 60)
    
    # Main loop
    message_count = 0
    while running:
        for device in devices:
            data = device.read_sensor()
            
            if mqtt_sim.publish(device.device_id, data):
                message_count += 1
                print(
                    f"[{datetime.now().strftime('%H:%M:%S')}] "
                    f"{data['device_id']:8} │ "
                    f"🌡️  {data['temperature']:5.1f}°C │ "
                    f"💧 {data['humidity']:5.1f}%"
                )
            else:
                print(f"⚠️  Failed to publish for {device.device_id}")
        
        # Wait for next interval
        time.sleep(args.interval)
    
    print("-" * 60)
    print(f"📊 Total messages sent: {message_count}")
    mqtt_sim.disconnect()
    print("👋 Simulator stopped")


if __name__ == "__main__":
    main()

