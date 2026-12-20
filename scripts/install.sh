#!/bin/sh
# Run on the Steam Deck (Desktop Mode terminal): installs the latest release into Decky, after checking its SHA-256.
set -e
BASE=https://github.com/mazillka/Decky-UnhobbleX/releases/latest/download
T=$(mktemp -d)
curl -fsSL "$BASE/decky-UnhobbleX.zip" -o "$T/decky-UnhobbleX.zip"
curl -fsSL "$BASE/SHA256SUMS.txt" -o "$T/SHA256SUMS.txt"
(cd "$T" && sha256sum -c SHA256SUMS.txt) || { echo "checksum mismatch, nothing installed"; exit 1; }
sudo rm -rf ~/homebrew/plugins/UnhobbleX
sudo unzip -oq "$T/decky-UnhobbleX.zip" -d ~/homebrew/plugins/
rm -rf "$T"
sudo systemctl restart plugin_loader
echo "Installed. Open the Decky menu."
