#!/bin/sh
# Mosquitto initialization script
# Creates password file automatically from environment variables

if [ ! -f /mosquitto/config/passwd ] && [ -n "$MQTT_USERNAME" ] && [ -n "$MQTT_PASSWORD" ]; then
    echo "🔐 Creating MQTT password file..."
    echo "$MQTT_PASSWORD" | mosquitto_passwd -c -b /mosquitto/config/passwd "$MQTT_USERNAME"
    echo "✅ Password file created for user: $MQTT_USERNAME"
    chmod 644 /mosquitto/config/passwd
elif [ -f /mosquitto/config/passwd ]; then
    echo "ℹ️  Password file already exists, skipping creation"
else
    echo "⚠️  Warning: MQTT_USERNAME or MQTT_PASSWORD not set"
    echo "   MQTT will not start with authentication enabled"
fi

# Start mosquitto
exec /usr/sbin/mosquitto -c /mosquitto/config/mosquitto.conf