#!/usr/bin/env bash
set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
"$DIR/setup.sh"

BIN_DIR="$HOME/.local/bin"
mkdir -p "$BIN_DIR"
CMD_PATH="$BIN_DIR/rgb"

cat > "$CMD_PATH" <<EOF
#!/usr/bin/env bash
exec "$DIR/.venv/bin/python" "$DIR/keyboard_sync.py" --fps 40 --smoothing 0.15 --threshold 1 "\$@"
EOF
chmod +x "$CMD_PATH"

# Allow writing to ASUS TUF keyboard LED sysfs without sudo (if present)
RGB_SYSFS="/sys/class/leds/asus::kbd_backlight/kbd_rgb_mode"
if [ -e "$RGB_SYSFS" ] && [ ! -w "$RGB_SYSFS" ]; then
    echo ""
    echo "Granting non-root permission for ASUS TUF keyboard RGB (requires sudo once)..."
    RULE_FILE="/etc/udev/rules.d/99-asus-tuf-rgb.rules"
    if sudo tee "$RULE_FILE" >/dev/null <<'RULE'
ACTION=="add", SUBSYSTEM=="leds", KERNEL=="asus::kbd_backlight", RUN+="/bin/chmod 0666 /sys/class/leds/asus::kbd_backlight/kbd_rgb_mode /sys/class/leds/asus::kbd_backlight/brightness"
ACTION=="add", SUBSYSTEM=="platform", DRIVER=="asus-nb-wmi", RUN+="/bin/chmod 0666 /sys/devices/platform/asus-nb-wmi/kbd_rgb_mode"
RULE
    then
        sudo udevadm control --reload-rules
        sudo udevadm trigger --subsystem-match=leds --subsystem-match=platform || true
    fi
fi

echo ""
echo "Setup complete! Open any terminal and type: rgb"
case ":$PATH:" in
    *":$BIN_DIR:"*) ;;
    *) echo "Note: Add ~/.local/bin to your PATH if 'rgb' is not found: export PATH=\"\$HOME/.local/bin:\$PATH\"" ;;
esac
