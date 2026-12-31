#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sudo pacman -S --needed python android-tools playerctl
dest="$HOME/.local/share/rogdeck"
mkdir -p "$HOME/.config/rogdeck"
[ -s "$HOME/.config/rogdeck/token" ] || (umask 077; head -c24 /dev/urandom | od -An -tx1 | tr -d ' \n' > "$HOME/.config/rogdeck/token")
mkdir -p "$dest" "$HOME/.local/bin" "$HOME/.config/systemd/user"
cp -r server.py sensors.py actions.py commands.json web "$dest/"
install -m755 rogdeck "$HOME/.local/bin/rogdeck"
cat > "$HOME/.config/systemd/user/rogdeck.service" <<UNIT
[Unit]
Description=Panel rogdeck
[Service]
ExecStart=/usr/bin/python3 $dest/server.py
Restart=on-failure
[Install]
WantedBy=default.target
UNIT
systemctl --user daemon-reload
systemctl --user enable rogdeck
systemctl --user restart rogdeck
cat > "$HOME/.config/systemd/user/rogdeck-usb.service" <<UNIT
[Unit]
Description=rogdeck: abrir el panel al conectar el celular
[Service]
ExecStart=$HOME/.local/bin/rogdeck
# No matar el servidor adb al reiniciar: lo comparten otros programas
KillMode=process
Restart=always
RestartSec=5
[Install]
WantedBy=default.target
UNIT
systemctl --user daemon-reload
if adb -d get-state >/dev/null 2>&1; then
  adb -d install -r rogdeck.apk
else
  echo "No veo el celular: conéctalo y vuelve a ejecutar ./install.sh"
fi
systemctl --user enable rogdeck-usb
systemctl --user restart rogdeck-usb
echo "Listo."
