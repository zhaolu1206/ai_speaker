#!/usr/bin/env bash
MAC="$1"
if [ -z "$MAC" ]; then
  echo "Usage: sudo $0 AA:BB:CC:DD:EE:FF"
  exit 1
fi
set -e
sudo systemctl enable --now bluetooth
bluetoothctl <<EOF
power on
agent on
default-agent
scan on
pair $MAC
trust $MAC
connect $MAC
quit
EOF
sleep 2
if command -v pactl >/dev/null 2>&1; then
  SINK=$(pactl list short sinks | grep bluez || true)
  if [ -n "$SINK" ]; then
    NAME=$(echo "$SINK" | awk '{print $2}')
    pactl set-default-sink "$NAME"
    echo "Set default sink to $NAME"
  else
    echo "No bluez sink found yet."
  fi
else
  echo "pactl not found."
fi
