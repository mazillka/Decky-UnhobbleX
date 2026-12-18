#!/bin/sh
# Run on the Steam Deck (Desktop Mode terminal): installs the latest release into Decky.
set -e
URL=$(curl -sL https://api.github.com/repos/mazillka/decky-UnhobbleX/releases/latest | grep -o 'https://[^"]*decky-UnhobbleX.zip' | head -1)
[ -n "$URL" ] || { echo "no release found"; exit 1; }
curl -sL "$URL" -o /tmp/decky-UnhobbleX.zip
sudo rm -rf ~/homebrew/plugins/UnhobbleX
sudo unzip -oq /tmp/decky-UnhobbleX.zip -d ~/homebrew/plugins/
sudo systemctl restart plugin_loader
echo "Installed. Open the Decky menu."
