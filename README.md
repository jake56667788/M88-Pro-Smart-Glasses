# M88 Pro Smart Glasses — BLE Protocol Notes

Reverse-engineered from the "wheat pro" Android companion app (com.wheatpro.app,
v2.0.20-gp) and verified against a real M88 Pro unit over BLE from a PC
(Python + bleak).

## Hardware

- Chip: Beken BK7258 (string found literally in app code, used as part of
  the default Wi-Fi hotspot credentials)
- Advertises as "M88 Pro"

## GATT layout actually used

- Service `000056ff-...`
  - `000033f3-...` — write (commands go here)
  - `000033f4-...` — notify (replies come back here)
- Service `000057ff-...`
  - `000033f5-...` — write (secondary)
  - `000033f6-...` — notify (secondary)
- Service `0000fef5-...` — advertised service, likely firmware/OTA. **Never
  write to this.**
- Service `0000fa00-...` (`ea01/ea02/ea05/ea06`) — present but not the
  primary channel.

This is the embedded `com.sxr.sdk.ble.keepfit` SDK's channel, not the
wheat-pro app's own `BlueConstant` UUIDs (`aa12/aa13/aa14/aa15`) — those
don't exist on this hardware at all.

## Packet format

Fixed 20-byte frames on 33f3/33f4:

```
byte[0]      = command
byte[1..19]  = parameters, zero-padded
```

## Confirmed working commands

| Cmd  | Function              | Notes |
|------|------------------------|-------|
| 0x0b | Read battery           | write `[0x0b]+19×0x00`, reply byte[1] = % |
| 0x0c | Device info            | includes glasses' own BT MAC |
| 0x54 0x13 0x01 | Open Wi-Fi hotspot | reply: `54 04 01 <IP octets>` |
| 0x45 | Classic BT info (unsolicited) | repeats glasses' BT MAC |
| 0x49 | Phone volume request (unsolicited) | |

Hotspot SSID pattern: `M88 Pro-<last 4 hex of MAC>`, Wi-Fi join password
`12345678` (hardcoded in the app).

## Wi-Fi hotspot services

- FTP on port 21 — **only** open port (confirmed via full 1–10000 scan)
  - login: `bk7258` / `123456` (same as the Wi-Fi password)
  - root dir contains one folder: `photo`

## Full command table (from the embedded SDK's dispatch method)

The app recognizes roughly 100 command codes (0x01–0x78 range, plus 0x80+
"failure" variants). Everything outside the table above maps to ordinary
wearable features: user info, sport/activity data, vibration signal,
photo mode, idle/sleep timers, heart-rate test and detail data, hour
format, language, device code, e-card sync, SMS reply sync, equalizer
type, ChatGPT voice action, device-binding notification, and OTA/firmware
fetch. None of it is a hidden shell or admin interface.

### "Hidden"/engineering commands — tested, dead ends

- `0x50` — factory test mode toggle (`[0x50,0x01,0x00]` enable /
  `[0x50,0x00,0x00]` disable). Echoes back cleanly but produces no extra
  diagnostic data stream on this firmware build.
- `0x3a` — device test command (sent as `[0x00,0x3a]` padded to 20 bytes,
  per the decompiled byte order). Echoes back, no extra data.

## Security findings

- No SSH, telnet, or shell access anywhere — Apache Commons Net's
  `TelnetClient` class is bundled but never instantiated/called in app
  code.
- AndroidManifest.xml exposes only ordinary app components, no debug/admin
  interface.
- Port 21 (FTP) is the only open port on the hotspot.
- No hardcoded API keys, tokens, or secrets found in the decompiled
  strings.

## Scripts

- `glasses.py` — connect, read battery, open Wi-Fi hotspot
- FTP photo pull — login, `cwd("photo")`, download everything via `ftplib`

## Firmware/OS replacement — not pursued

Chip is almost certainly BK7258. Community tools exist
(`BK7231GUIFlashTool`, `bk7231tools`, `ltchiptool`) but all require UART
wiring (soldering to board test points), and no existing open firmware
supports a device this complex (camera + BLE + display). High risk of
permanently bricking the device with no backup path. Not attempted.

## Official Companion APK Release

- **Release:** [Official Glasses Companion APK (wheat.pro 2.0.20)](https://github.com/jake56667788/M88-Pro-Smart-Glasses/releases/tag/wheat.pro-2.0.20)
- **Asset:** [`wheat.pro-2.0.20-gp-split-apks.zip`](https://github.com/jake56667788/M88-Pro-Smart-Glasses/releases/download/wheat.pro-2.0.20/wheat.pro-2.0.20-gp-split-apks.zip) (~147.7 MB)
- **SHA-256:** `a3701d18bdb6b0557c313b33ba61320450c8673e41ae8a8300bf32f1849cd0a6`

This is the official companion APK for the M88 Pro smart glasses, not something made or built in this repository. It is hosted here so an AI (like Claude) can download and inspect it, and so users without Google Play can still download it.
