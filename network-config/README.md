# macOS Wi-Fi configuration profile and QR helper

This folder contains a macOS-friendly way to share Wi-Fi settings:

- a `.mobileconfig` profile, which is the closest match to macOS network configuration;
- a standard `WIFI:` QR payload for phones and camera apps;
- a generator script that keeps the profile and QR payload in sync.

> Security note: both the generated `.mobileconfig` and QR payload contain the Wi-Fi password in plain text. Share them only with people who should know the network password.

## Quick start

Generate files for your network:

```bash
python3 network-config/tools/create_wifi_config.py \
  --ssid "Your Wi-Fi Name" \
  --password "Your Wi-Fi Password"
```

The command writes files into `network-config/generated/`:

- `Your-Wi-Fi-Name.mobileconfig` — install this on macOS from **System Settings → Privacy & Security → Profiles** after opening the file.
- `Your-Wi-Fi-Name-wifi-qr.txt` — the raw Wi-Fi QR payload.
- `Your-Wi-Fi-Name-wifi-qr.svg` — a scannable QR SVG, written only when the optional `qrcode` dependency is installed.

Install the optional QR renderer first if you want the generator to write a scannable SVG QR code:

```bash
python3 -m pip install -r network-config/requirements.txt
python3 network-config/tools/create_wifi_config.py \
  --ssid "Your Wi-Fi Name" \
  --password "Your Wi-Fi Password"
```

## Options

Common options:

```bash
# Open network
python3 network-config/tools/create_wifi_config.py --ssid "Guest Wi-Fi" --security none

# Hidden SSID
python3 network-config/tools/create_wifi_config.py --ssid "Hidden Wi-Fi" --password "secret" --hidden

# Put generated files somewhere else
python3 network-config/tools/create_wifi_config.py \
  --ssid "Office" \
  --password "secret" \
  --output-dir /tmp/office-wifi
```

The default `--security wpa` works for normal WPA/WPA2/WPA3 personal Wi-Fi networks. Use `--security wep` only for legacy networks, or `--security none` for an open network.

## Included placeholder files

`network-config/generated/` includes placeholder files for `CHANGE_ME_WIFI_SSID` and `CHANGE_ME_WIFI_PASSWORD`. Regenerate them with your real SSID and password before sharing.
