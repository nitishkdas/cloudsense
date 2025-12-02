#include <WiFi.h>
#include <PubSubClient.h>
#include <DHT.h>
#include <time.h>
#include <NTPClient.h>
#include <WiFiUdp.h>

// WiFi credentials - UPDATE THESE
const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";

// MQTT configuration - UPDATE THESE
const char* mqtt_server = "YOUR_MQTT_BROKER_IP";  // GCP VM IP address
const int mqtt_port = 1883;
const char* device_id = "esp_01";  // Change for each device

// DHT Sensor configuration
#define DHTPIN 4        // GPIO pin connected to DHT sensor
#define DHTTYPE DHT22   // DHT22 or DHT11

// NTP configuration
const char* ntpServer = "pool.ntp.org";
const long gmtOffset_sec = 0;  // Adjust for your timezone (e.g., 3600 for UTC+1)
const int daylightOffset_sec = 0;

// Objects
WiFiClient espClient;
PubSubClient client(espClient);
DHT dht(DHTPIN, DHTTYPE);
WiFiUDP ntpUDP;
NTPClient timeClient(ntpUDP, ntpServer, gmtOffset_sec);

// Timing
unsigned long lastMsg = 0;
const unsigned long publishInterval = 5000;  // 5 seconds

void setup_wifi() {
  delay(10);
  Serial.println();
  Serial.print("Connecting to WiFi: ");
  Serial.println(ssid);

  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("");
  Serial.println("WiFi connected!");
  Serial.print("IP address: ");
  Serial.println(WiFi.localIP());
}

void setup_ntp() {
  timeClient.begin();
  timeClient.update();
  
  // Set timezone
  configTime(gmtOffset_sec, daylightOffset_sec, ntpServer);
  
  // Wait for time to be set
  struct tm timeinfo;
  if (!getLocalTime(&timeinfo)) {
    Serial.println("Failed to obtain time");
    return;
  }
  
  Serial.println("Time synchronized:");
  Serial.println(&timeinfo, "%A, %B %d %Y %H:%M:%S");
}

void reconnect_mqtt() {
  while (!client.connected()) {
    Serial.print("Attempting MQTT connection...");
    
    if (client.connect(device_id)) {
      Serial.println("connected!");
    } else {
      Serial.print("failed, rc=");
      Serial.print(client.state());
      Serial.println(" try again in 5 seconds");
      delay(5000);
    }
  }
}

void setup() {
  Serial.begin(115200);
  
  // Initialize DHT sensor
  dht.begin();
  Serial.println("DHT sensor initialized");
  
  // Setup WiFi
  setup_wifi();
  
  // Setup NTP
  setup_ntp();
  
  // Setup MQTT
  client.setServer(mqtt_server, mqtt_port);
  
  Serial.println("Setup complete!");
}

void loop() {
  // Reconnect WiFi if disconnected
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi disconnected, reconnecting...");
    setup_wifi();
    setup_ntp();  // Re-sync time
  }
  
  // Reconnect MQTT if disconnected
  if (!client.connected()) {
    reconnect_mqtt();
  }
  client.loop();
  
  // Publish sensor data every 5 seconds
  unsigned long now = millis();
  if (now - lastMsg > publishInterval) {
    lastMsg = now;
    
    // Read sensor data
    float temperature = dht.readTemperature();
    float humidity = dht.readHumidity();
    
    // Check if readings are valid
    if (isnan(temperature) || isnan(humidity)) {
      Serial.println("Failed to read from DHT sensor!");
      return;
    }
    
    // Get current timestamp
    timeClient.update();
    unsigned long epochTime = timeClient.getEpochTime();
    
    // Create JSON payload
    String payload = "{";
    payload += "\"device_id\":\"" + String(device_id) + "\",";
    payload += "\"temperature\":" + String(temperature) + ",";
    payload += "\"humidity\":" + String(humidity) + ",";
    payload += "\"timestamp\":" + String(epochTime);
    payload += "}";
    
    // Publish to MQTT
    String topic = "sensors/" + String(device_id) + "/data";
    
    if (client.publish(topic.c_str(), payload.c_str())) {
      Serial.print("Published to ");
      Serial.print(topic);
      Serial.print(": ");
      Serial.println(payload);
    } else {
      Serial.println("Failed to publish message");
    }
  }
  
  // Update NTP time every hour
  static unsigned long lastNTPUpdate = 0;
  if (now - lastNTPUpdate > 3600000) {  // 1 hour
    timeClient.update();
    lastNTPUpdate = now;
    Serial.println("NTP time updated");
  }
}

