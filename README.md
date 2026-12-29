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
- Service `0000fef5-...` — advertised service, confirmed by bundled library
  strings to be Dialog Semiconductor's standard **SUOTA** BLE firmware-update
  protocol. **Never write to this.**
- Service `0000fa00-...` (`ea01`/`ea02`) — confirmed this session: these are
  the real "boarding" characteristics used to open the camera's TCP/UDP video
  service ports (see Live Video below), not a dead channel as previously
  noted.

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

- FTP on port 21 — login `bk7258` / `123456` (same as the Wi-Fi password),
  root dir contains one folder: `photo`
- TCP 7100/7140/7150 and UDP 7170/7180 — camera video service (see below).
  Closed by default; only opens after a BLE boarding command. Full port scan
  (1–10000) confirmed nothing else is listening.

## Live video (new this session)

The BK7258 runs Beken's own "doorbell" media service (`bk_avdk`). Once the
Wi-Fi hotspot is open (above), writing a 4-byte "boarding" command to
`0000ea02-...` (`04 00 00 00` for TCP) opens the video service ports. A pure
Python client (BLE via `bleak` + raw TCP sockets, no vendor SDK required)
then:

1. Connects to `192.168.48.1:7100` (command) and `:7150` (image)
2. Sends a `SET_CAMERA_TURN_ON` command over the 16-byte-header transport
   protocol (`0xF0D5` magic, optional CRC8)
3. Reassembles H.264 NAL units from the image stream, reinjecting cached
   SPS/PPS before IDR frames to survive packet loss
4. Pipes the raw H.264 stream live into `ffplay`

Resolution is capped at 640×480 on this firmware regardless of what's
requested in the camera-on command — that's the hardware's real ceiling,
not a client-side limit.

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
- AndroidManifest.xml exposes only ordinary app components (plus three
  `android:exported="true"` OTA activities — `JianYunOtaActivity`,
  `DhOtaActivity`, `DhTOtaActivity` — none usable, see below), no
  debug/admin interface.
- Port 21 (FTP) is the only always-open port on the hotspot; video ports
  only open on explicit BLE request.
- No hardcoded API keys, tokens, or secrets found in the decompiled
  strings.

## Scripts

- `glasses.py` — connect, read battery, open Wi-Fi hotspot
- `video.py` — live camera streaming (BLE boarding + TCP video, piped to
  `ffplay`)
- FTP photo pull — login, `cwd("photo")`, download everything via `ftplib`

## Firmware/OS replacement — investigated in depth, not pursued

Four separate OTA mechanisms bundled in the app were traced and ruled out
for this specific device via cross-dex-file string-pool analysis (a method
name only reachable if it exists in a dex file the calling code can also
reference):

1. **keepfit SDK file-OTA** — bundled but never called by any reachable
   app-layer code path.
2. **JieLi OTA** (`com.jieli.jl_bt_ota`) — for a second BT chip this device
   doesn't have (confirmed via MAC cross-check: classic-BT and BLE report
   the same MAC, meaning one radio).
3. **Bluetrum fota** (`Lcom/bluetrum/fota/OtaManager`) — bundled SDK string,
   never referenced by app-layer code.
4. **Wi-Fi TCP OTA** (`DhOtaActivity`/`DhTOtaActivity`, launchable via
   `adb am start` since they're exported) — fully reverse-engineered
   (hardcoded target `192.168.169.1:5007`, handshake byte `0xA0`, etc.) but
   targets a different "T-series" product bundled in the same APK; its BLE
   trigger command writes to GATT characteristics (`aa12`–`aa15` family)
   that don't exist on this hardware — structurally incompatible, not just
   the wrong product code.

**SUOTA** itself (service `0000fef5`) is real, standard, and has a working
app client — but no firmware package has ever been published for this
device's backend registration (`equipmentCode 00390043`). The one firmware
file that does exist publicly (`V189.bin`) is for a confirmed different
product code (`0039000B`) — separate backend registration, not a batch
variant.

Beken's own official SDK (`bk_aidk`/`bk_avdk`, github.com/bekencorp) is real
and semi-open. The bootloader ships as a closed, pre-compiled blob never
touched by OTA — only the app partition is replaceable, and validation is
CRC32 integrity-only, not a cryptographic signature. So pushing a
self-built app image is possible in principle. In practice: this board has
no UART-accessible console, no published schematic/pinout beyond partial
community teardown photos, and — critically — no bootloader-level fallback
slot confirmed (consumer single-slot bootloaders have no A/B recovery), so
a first flash that corrupts the BLE stack bricks the device permanently
with zero recovery path reachable on the sealed board. Community flash
tools (`BK7231GUIFlashTool`, `bk7231tools`, `ltchiptool`) all assume UART
wiring for exactly this reason. Not attempted — the risk is total,
irreversible loss of the device for a first flash with no eject seat.

Physical UART access (BK7258 pins 41/42 = DL_UART0 RX/TX per datasheet
DS-BK7258-E13) is the only route that changes this calculus, and it
requires opening the frame and soldering to test pads.

## Official Companion APK Release

- **Release:** [Official Glasses Companion APK (wheat.pro 2.0.20)](https://github.com/jake56667788/M88-Pro-Smart-Glasses/releases/tag/wheat.pro-2.0.20)
- **Asset:** [`wheat.pro-2.0.20-gp-split-apks.zip`](https://github.com/jake56667788/M88-Pro-Smart-Glasses/releases/download/wheat.pro-2.0.20/wheat.pro-2.0.20-gp-split-apks.zip) (~147.7 MB)
- **SHA-256:** `a3701d18bdb6b0557c313b33ba61320450c8673e41ae8a8300bf32f1849cd0a6`

This is the official companion APK for the M88 Pro smart glasses, not something made or built in this repository. It is hosted here so an AI (like Claude) can download and inspect it, and so users without Google Play can still download it.

Credit: [mur1ll0/m88-suite](https://github.com/mur1ll0/m88-suite) for independently reverse-engineering and documenting much of the video/boarding protocol used here.
