# M88 Pro Smart Glasses — Unofficial BLE & FTP Helper

Unofficial notes and script for triggering the **M88 Pro** Wi-Fi hotspot over BLE and pulling media via FTP without the proprietary app.

## Network & Protocol Findings
- **Hotspot SSID:** `M88 Pro-B69E`
- **Host:** `192.168.48.1`
- **Port Scan Result:** Only TCP port **21** (FTP) was found open; no web UI, RTSP, SSH, or secondary service responded.
- **FTP Credentials:** `bk7258` / `123456`
- **BLE Hotspot Trigger:** Write `54 13 01` (zero-padded to 20 bytes) to `33f3` after subscribing to telemetry notifications (`33f4`, `33f6`).

## Usage
1. Ensure Bluetooth and Wi-Fi are available on your machine.
2. Run `glasses.py` to subscribe to notifications, send the hotspot trigger (`54 13 01`), and wait while you connect to `M88 Pro-B69E`.
3. Press Enter once connected to `192.168.48.1` to log in with `bk7258` / `123456` and list files.
4. Power-cycle the glasses after finishing to exit AP mode.

## Safety & Known Quirks
- **OTA/DFU excluded:** Service `0xFEF5` is skipped/blocked so you don't accidentally brick the firmware.
- **No destructive FTP commands:** This flow does not send `DELE`; verify local copies before freeing space.
- **Windows connection drops:** `WinError 10053` (connection aborted) and `WinError 10051` (unreachable network) can happen if Wi-Fi auto-reconnects or `192.168.48.1` is missing from ARP. Disable auto-connect on your normal Wi-Fi during transfers and confirm `ping 192.168.48.1` responds.
- **Unofficial / best-effort:** Firmware behavior may vary across units; use at your own risk.
