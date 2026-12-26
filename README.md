# M88 Pro Smart Glasses — Unofficial FTP & BLE Notes

Notes on pulling media from **M88 Pro** glasses without the proprietary app.

## Connection Details
- **Hotspot SSID:** `M88 Pro-B69E`
- **Host / Port:** `192.168.48.1:21` (FTP)
- **Username:** `bk7258`
- **Password:** `123456`
- **BLE Hotspot Trigger:** Write `54 13 01` (zero-padded to 20 bytes) to `33f3` to bring up the AP.

## How to Pull Files
1. Connect to the glasses over BLE and write `54 13 01` to `33f3` (skip `0xFEF5` OTA/DFU).
2. Join the `M88 Pro-B69E` Wi-Fi hotspot and confirm `192.168.48.1` responds.
3. Connect via FTP (`bk7258` / `123456`) on port `21` and download `.mp4` files in binary mode (`TYPE I`).
4. Power-cycle the glasses when finished to exit AP mode.

## Known Quirks
- **Windows drops:** `WinError 10053` / `10051` and missing ARP entries on `192.168.48.1` can abort transfers if Wi-Fi roams or the AP stack stalls.
- **Safety:** Do not write to `0xFEF5` and avoid `DELE` until local playback is verified.
