# ESP32 Firmware

This firmware code is for ESP32 devices to read temperature and humidity from a DHT sensor and publish the data to an MQTT broker.

## Hardware Requirements

- ESP32 development board
- DHT22 or DHT11 temperature/humidity sensor
- Jumper wires

## Connections

- DHT22/DHT11 VCC → ESP32 3.3V
- DHT22/DHT11 GND → ESP32 GND
- DHT22/DHT11 DATA → ESP32 GPIO 4

## Libraries Required

Install these libraries in Arduino IDE:

1. **WiFi** (built-in)
2. **PubSubClient** by Nick O'Leary
   - Install via: Tools → Manage Libraries → Search "PubSubClient"
3. **DHT sensor library** by Adafruit
   - Install via: Tools → Manage Libraries → Search "DHT sensor library"
4. **NTPClient** by Fabrice Weinberg
   - Install via: Tools → Manage Libraries → Search "NTPClient"

## Configuration

Before uploading, update these values in `esp32_sensor.ino`:

1. **WiFi Credentials:**
   ```cpp
   const char* ssid = "YOUR_WIFI_SSID";
   const char* password = "YOUR_WIFI_PASSWORD";
   ```

2. **MQTT Broker IP:**
   ```cpp
   const char* mqtt_server = "YOUR_MQTT_BROKER_IP";  // Your GCP VM IP address
   ```

3. **Device ID:**
   ```cpp
   const char* device_id = "esp_01";  // Change for each device (esp_01, esp_02, etc.)
   ```

4. **Timezone (optional):**
   ```cpp
   const long gmtOffset_sec = 0;  // UTC offset in seconds (e.g., 3600 for UTC+1)
   ```

## Upload Instructions

1. Open Arduino IDE
2. Select Board: Tools → Board → ESP32 Arduino → Your ESP32 board
3. Select Port: Tools → Port → Your ESP32 port
4. Install required libraries (see above)
5. Update configuration values
6. Upload the sketch

## Testing

1. Open Serial Monitor (115200 baud)
2. You should see:
   - WiFi connection status
   - NTP time synchronization
   - MQTT connection status
   - Published messages every 5 seconds

## Troubleshooting

- **WiFi not connecting:** Check SSID and password
- **MQTT not connecting:** Verify MQTT broker IP and port (1883)
- **Sensor readings fail:** Check wiring, especially DATA pin connection
- **Time sync fails:** Check internet connection and NTP server availability

