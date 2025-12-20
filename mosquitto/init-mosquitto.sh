#!/bin/sh
# Mosquitto initialization script
# Creates password file automatically from environment variables

# Ensure directories exist and are writable
mkdir -p /mosquitto/log
mkdir -p /mosquitto/config
mkdir -p /mosquitto/data

# Make log directory writable by all (needed for mounted volumes)
chmod 777 /mosquitto/log
chmod 755 /mosquitto/config
chmod 755 /mosquitto/data

# Ensure log file can be created and written to
touch /mosquitto/log/mosquitto.log 2>/dev/null || true
chmod 666 /mosquitto/log/mosquitto.log 2>/dev/null || true

if [ ! -f /mosquitto/config/passwd ] && [ -n "$MQTT_USERNAME" ] && [ -n "$MQTT_PASSWORD" ]; then
    echo "🔐 Creating MQTT password file..."
    echo "   Username: $MQTT_USERNAME"
    # Create password file using -b flag (batch mode with password as argument)
    mosquitto_passwd -c -b /mosquitto/config/passwd "$MQTT_USERNAME" "$MQTT_PASSWORD"
    if [ $? -eq 0 ]; then
        echo "✅ Password file created for user: $MQTT_USERNAME"
        chmod 644 /mosquitto/config/passwd
    else
        echo "❌ Failed to create password file"
        exit 1
    fi
elif [ -f /mosquitto/config/passwd ]; then
    echo "ℹ️  Password file already exists, skipping creation"
else
    echo "⚠️  Warning: MQTT_USERNAME or MQTT_PASSWORD not set"
    echo "   MQTT_USERNAME: ${MQTT_USERNAME:-not set}"
    echo "   MQTT_PASSWORD: ${MQTT_PASSWORD:+set}${MQTT_PASSWORD:-not set}"
    echo "   MQTT will not start with authentication enabled"
fi

# Start mosquitto
exec /usr/sbin/mosquitto -c /mosquitto/config/mosquitto.conf