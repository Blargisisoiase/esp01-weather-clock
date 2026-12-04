# Handoff: ESP-01 Weather Clock

Written 2026-11-27 for the next agent/maintainer. Owner: Ryan Yang (Cerritos, CA; B.S. EE). Treat the README as user docs and this file as project state.

## What this is
Custom firmware for a cheap ESP-01 (ESP8266, 1 MB flash) "mini weather clock" kit with a 0.96" 128x64 SSD1306 I2C OLED (SDA/SCL on IO0/IO2). Flashed with a CH341T USB-serial adapter from the Arduino IDE. Goals: Open-Meteo weather (no key), NTP time, WiFiManager setup, a settings web page on the clock, and an open-source GitHub release (private first; public after hardware testing).

**Never publish the owner's `original.bin` (backup of the stock firmware). `.gitignore` already excludes `*.bin`, `badapple.h` and video files.**

## Repo layout
- `firmware/weather_clock/weather_clock.ino`: the whole firmware (~1,340 lines, `FW_VERSION = "0.1.0"`).
- `tools/make_badapple.py`: converts the user's own video into `badapple.h` (RLE/delta 1-bit frames in PROGMEM). Place the output beside the .ino. Optional; the sketch compiles without it (`__has_include`).
- `tools/sprites/`: scripts that generated the 32x32 and 48x48 weather icon bitmaps.
- `README.md`, `CHANGELOG.md`, `LICENSE` (MIT, Ryan Yang), `docs/README.md` (placeholder for photos), `.github/ISSUE_TEMPLATE/*`.
- `HANDOFF.md`: this file.

## Features (all in the one sketch)
- Layouts 0-4: Detailed, Simple, Clock only (seconds), Weather only (48x48 icon), Bad Apple (optional). Boot layout set on the settings page; optional button on RX (GPIO3, INPUT_PULLUP, 40 ms debounce) switches temporarily. Serial is TX-only (`SERIAL_TX_ONLY`) to free RX.
- Offline screen (new this session): once Wi-Fi has been down >20 s, layouts other than Clock only/Bad Apple show "No connection" (6x13B, top), time (logisoso30, with AM/PM in 12 h) and "Wed Oct 28, 2026" date. If time never synced: `--:--` only.
- Weather: Open-Meteo every 15 min, `timezone=auto`; ArduinoJson 7 filter; BearSSL `setInsecure()`. Local time = NTP UTC + `utcOffset`; offset persisted to EEPROM (`tzOffset/tzKnown`) so time stays right after restarts without weather.
- Wi-Fi: WiFiManager captive portal (random per-boot setup AP password), remembers credentials, reconnect every 30 s, no restart on Wi-Fi loss (restart only if Wi-Fi up but weather failing for 2 h). `WIFI_NONE_SLEEP` so the web server answers reliably. Boot shows IP for 10 s (or "No Wi-Fi / Clock keeps running / Retrying..." if offline).
- Settings page (ESP8266WebServer :80, also `weatherclock.local` via mDNS): location + city search, units, 12/24 h, wind units (off/mph/km/h/m/s/kt), rotation, layout, day/night brightness, dim start, screen-off schedule, optional password (auth + lockout), Forget Wi-Fi. Guards against cross-site/DNS-rebinding via Host/Origin checks.
- Settings struct in EEPROM, magic `0x57435A04`, must stay <= 64 bytes (static_assert). Bump the magic when the layout changes (this resets users' settings once).
- Corner health mark (x125-127, y0-2): solid = stale weather, blinking = Wi-Fi down.

## Update (2026-12-04, from the owner)

The owner confirms this version **was tested on the real hardware and worked**: the clock connected to Wi-Fi and displayed the time and weather, and the settings page initially loaded in a browser via the clock's IP address. The PC-test-only statement below is therefore outdated for those core functions. Individual features not yet confirmed on hardware: timezone persistence, password, button, Bad Apple, offline screen, 48x48 icons. The later "settings page unreachable from the owner's PC" issue (item 1 below, different subnet) still stands as a separate incident after that initial success.

## Verification done (all on a PC, none on hardware)
Cloned the esp8266 core, WiFiManager, ArduinoJson, U8g2 into a scratch dir and: syntax-checked against real headers; ran the settings-page code in a host emulation with curl (auth, lockout, cross-site rejection, persistence); ran a font-metrics "fit harness" with the real U8g2 fonts over wide value sweeps for every layout (0 overlaps/off-screen; offline screen: 145,158 combos, 0 problems, min gap 5 px); round-trip tested the Bad Apple converter and C++ player; parsed a realistic Open-Meteo response.
**The offline-screen edit was re-applied after a session reset and has NOT been re-compiled or re-run through the fit harness since** (the host build dir was lost). First task: compile it in Arduino IDE (ESP8266 core 3.x; libs: WiFiManager by tzapu, ArduinoJson 7, U8g2) and eyeball it.

## Known state / open problems
1. **Settings page unreachable from the owner's PC.** Clock got 192.168.10.20; PC was on 192.168.11.x (same router, dual-band, mask 255.255.255.0); ping timed out. Suspects: router client/band isolation or Smart Connect splitting 2.4/5 GHz into separate subnets, not firmware. Next steps: test from a phone on the clock's 2.4 GHz SSID, move the PC to that band, check AP isolation, flash the latest firmware (sleep fix), and add serial logging of requests if it still fails. Never confirmed whether the clock itself responds on real hardware.
2. **Clock lost Wi-Fi once** and showed "No data". Cause unknown. Time handling and offline screen were added in response. Ask the owner whether the drop recurs; watch serial for "Wi-Fi lost"/"Wi-Fi back".
3. **Not tested on hardware:** settings page, timezone persistence, password, button, Bad Apple, offline screen, 48x48 icons.
4. No OTA (sketch too large for 1 MB split); re-flash with the adapter. Memory at last report: RAM 34,816/80,192 B (43%), IROM 490,572/1,048,576 B (46%) before the later layouts were added; re-check.
5. Flash settings reset to defaults once after the magic bump (defaults: Cerritos 33.8644,-118.0539, °F, 12 h, mph, rot180=1, day 80%/night 40%).

## Remaining tasks
- Compile and flash; confirm the offline screen and settings page on hardware.
- Create the GitHub repo (suggested name `esp01-weather-clock`, private first). Upload the repo contents (not the zip). Add photos under `docs/`. Confirm license holder/default location. Make public after hardware testing; optionally attach a pre-built `.bin` release (not the owner's backup).
- Optional: serial request logging, Clock-only offline indicator (currently only the corner mark), precompiled release binary.

## Conventions / owner preferences
- Owner wants short answers, practical help, and one layout screen at a time (no rotating pages; the screen is too small for more).
- Do not claim hardware behavior is verified unless it was.
