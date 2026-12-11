# ESP-01 Weather Clock

**Replacement firmware for the cheap ESP-01 "mini weather clock" kits — free weather from Open-Meteo, no account, no API key, no phone verification.**

![License: MIT](https://img.shields.io/badge/license-MIT-green)
![Platform: ESP8266](https://img.shields.io/badge/platform-ESP8266%20%2F%20ESP--01-blue)
![Full build](https://img.shields.io/badge/full%20build-v0.1.1-orange)
![Simple build](https://img.shields.io/badge/simple%20build-v0.3.6-lightgrey)

The stock firmware for these kits is locked to a weather service that wants an account, an API key, and a phone verification that often never arrives. This firmware throws that out: weather comes from [Open-Meteo](https://open-meteo.com/) (free, keyless), time from NTP, and Wi-Fi setup happens from your phone or laptop in about a minute.

**Which build?** The **full build** (`firmware/weather_clock/`) is the main firmware — that's the one to flash. A **simple build** (no settings page; a setup window opens on every boot instead) also exists as an alternate; its setup flow is hardware-tested, but it is not the default.

![The finished clock running the Detailed layout](docs/images/clock-running.jpg)

*The clock running this firmware (Detailed layout, night icon): 56 °F and clear, high/low, rain chance, wind, time and date on one 128×64 screen.*

## What it looks like

The four display layouts (renders that mirror the real layout code, using the same values as the photo above):

| Detailed | Simple |
|---|---|
| ![Detailed layout](docs/images/layout-detailed.png) | ![Simple layout](docs/images/layout-simple.png) |

| Clock only | Weather only |
|---|---|
| ![Clock layout](docs/images/layout-clock.png) | ![Weather layout](docs/images/layout-weather.png) |

First-time setup (simple build) — the clock makes its own Wi-Fi network, shows a per-boot password, and counts down with the bar at the bottom:

![Setup screen](docs/images/setup-screen.png)

> **Status: running on real hardware.** Tested on one kit: Wi-Fi connects, time and weather display, the setup flow works end to end. Reports from other kits are welcome. Built with AI assistance and tested on real hardware. See [Known limitations](#known-limitations-and-issues) and the [changelog](CHANGELOG.md) for details.
>
> **Limitations, up front:** 2.4 GHz Wi-Fi only · no over-the-air updates (re-flash with the adapter) · full-build layout button, Bad Apple layout, settings password and offline screen are implemented but not yet individually confirmed on hardware · the simple build's setup flow is hardware-tested, its long-term running is less proven than the full build's · full build v0.1.1's new setup page (location fields, per-boot network name) is not yet hardware-tested.

## Quick start

1. **Get the parts** — the kit (ESP-01 + SSD1306 OLED), plus a 3.3 V USB-serial adapter for flashing (see [Hardware](#hardware)).
2. **(Recommended) back up the stock firmware** — one `esptool` command, see [below](#back-up-the-original-firmware-first-recommended).
3. **Wire for flashing and upload** — 6 wires, IO0 to GND at power-up, see [Wiring for flashing](#wiring-for-flashing) and [Build and flash](#build-and-flash-arduino-ide). Flash the **full build** — it's the main firmware. (The simple build is an alternate with no settings page; see [Two builds](#two-builds-full-and-simple).)
4. **Power it up and do the 1-minute setup** — join the `WeatherClock-XXXX` network the screen shows, open `192.168.4.1`, enter your Wi-Fi and location (see [First-time Wi-Fi setup](#first-time-wi-fi-setup)).
5. **Done.** Time and weather appear; weather refreshes itself every 15 minutes. To change Wi-Fi or location later, power-cycle and use the setup window again.

## Repository layout

```
firmware/weather_clock/weather_clock.ino          the full firmware — the main build (settings page included)
firmware/weather_clock_simple/                    the simple firmware — alternate build, no settings page (see below)
tools/make_badapple.py                            optional: converts your own video for the video layout
tools/sprites/                                    the icon generator
docs/                                             photos and wiring pictures
```

## Two builds: full and simple

- **Full** (`firmware/weather_clock/`, v0.1.1) — **the main firmware.** Everything in [Features](#features) below, including the settings page on your home network. Flash this one unless you have a reason not to.
- **Simple** (`firmware/weather_clock_simple/`, v0.3.6) — an alternate build with the same screens but **no settings page on your network**; the clock's home-network IP is never shown. Instead, every boot opens a **setup window** first (below), where Wi-Fi and location are entered together and saved in flash. Everything else is fixed in the code at the defaults in the table below — change them in `defaultSettings()` and re-flash. Its setup flow is hardware-tested; it exists for people who want no web server on their network at all.

### Simple build setup window

On every boot the screen shows a `WeatherClock-XXXX` network name (the number is random per boot), a random password, and `192.168.4.1`, with a progress bar along the bottom:

```mermaid
flowchart TD
    A[Power on] --> B["Setup window opens<br/>WeatherClock-XXXX + progress bar"]
    B -->|nobody connects, bar empties| D[Connect to saved Wi-Fi]
    B -->|phone / laptop connects| E["Countdown stops, bar gone<br/>enter Wi-Fi + location on the page"]
    E -->|Save| D
    E -->|disconnect| F[15-second grace bar]
    F --> D
    D --> G["NTP time + Open-Meteo weather"]
    G --> H["Clock running<br/>weather refreshes every 15 min"]
```

Timing: the bar drains over **90 seconds on a power-on boot** (plugged in or power-cycled — the deliberate way to change settings) and 30 seconds after an automatic software restart. While a phone or laptop is connected to the setup network there is **no countdown at all** and the bar disappears; after that device disconnects, a short **15-second grace bar** runs out, the setup network turns off, and the clock boots normally on the saved Wi-Fi. Note that phones and some laptops auto-switch away from a network with no internet, which also starts the grace period — if setup keeps vanishing mid-edit, turn off "connect automatically" for your home network during setup.

On the setup page you enter your Wi-Fi **and your latitude/longitude**; both are saved in flash and used after every restart. If nobody uses the window, the clock connects to the saved Wi-Fi and runs as normal — so to change Wi-Fi or location later, just power-cycle and use the window (re-pick the network and re-enter its password along with the new location). A lost connection never erases anything; the clock retries forever.

**Simple build, fixed defaults** (from `defaultSettings()` in the sketch):

| Setting | Value |
|---|---|
| Location | Whatever setup saved (fallback: Cerritos, CA — 33.8644, -118.0539) |
| Temperature | °F |
| Time format | 12-hour |
| Wind | mph, with direction arrow |
| Layout | Detailed (an optional button on GPIO3 can cycle layouts until the next restart) |
| Screen orientation | Upside down (matches the kit's socket) |
| Brightness | 80% day / 40% night |
| Settings page | None — setup happens only in the boot window |

## Features

The full build; the simple build has the same screens and weather, minus the settings page (fixed defaults instead).

- **No rotating pages.** Pick one of four screen layouts on the settings page (or switch with an optional push button). Detailed is the default and the one confirmed on hardware (photo at the top); the other three are fully implemented and selectable, but haven't been individually verified on a real display yet:
  - **Detailed:** weather icon, temperature, high/low, condition, rain chance, wind, time, weekday, month and day on one screen.
  - **Simple:** icon, temperature and a one-word condition, a big time, and a short date.
  - **Clock only:** the time with seconds fills the top half; weekday, date, month and year fill the bottom half.
  - **Weather only:** a big 48×48 icon, big temperature, condition, high/low under the icon, rain chance and wind.
  - **Bad Apple** (optional, you supply the video: see below).
- **Weather from [Open-Meteo](https://open-meteo.com/)**, refreshed every 15 minutes (about 96 requests a day, far below the free limits).
- **Time from NTP.** The time zone, including daylight saving, follows your location automatically.
- **Day/night aware icons:** sun by day, moon at night, and a sunset/sunrise icon in the hour around sunrise and sunset on clear skies. Covers all standard WMO weather codes (clear, partly cloudy, overcast, fog, drizzle, rain, showers, snow, thunderstorm).
- **Wind** speed with an arrow showing the direction the wind is blowing toward (8 directions). Units: mph, km/h, m/s or knots, or off.
- **Wi-Fi setup from your phone** (captive portal, no code editing).
- **Settings page on your own network:** location (with a city search), °F/°C, 12/24-hour clock, wind units, screen rotation, brightness, dimming and a screen-off schedule. Saved in flash, so they survive power loss.
- **Automatic dimming** from a time you choose until sunrise, plus an optional schedule that turns the OLED off (helps OLED lifetime).
- **Keeps running without Wi-Fi.** If the network drops, the clock keeps counting the time and showing the last weather, and retries the connection every 30 seconds. After Wi-Fi has been down for about 20 seconds, the screen switches to a simple offline view: "No connection" on top, then the time and the date ("Wed Oct 28, 2026"; just `--:--` if the time was never synced). It returns to your layout when Wi-Fi is back. Clock only and the video layout are not replaced. A small corner mark shows when the weather is stale (solid) or Wi-Fi is down (blinking). The time zone is saved in flash, so the local time stays right even after a restart before the weather has been fetched. It restarts itself only if Wi-Fi is up but weather has failed for 2 hours.
- **Remembers your Wi-Fi** and reconnects after a power cycle (or after the router comes back). The full build shows the clock's IP address for 10 seconds at every boot; the simple build never shows it (it has no settings page to visit).
- **Optional password** for the settings page.
- **Version number** shown at the bottom of the settings page, for bug reports.

## Hardware

| Part | Notes |
|---|---|
| ESP-01 module (ESP8266, 1 MB flash) | The kit's main chip |
| 0.96" SSD1306 128×64 I²C OLED | Wired to GPIO0 and GPIO2 on the kit's base board |
| USB-to-serial adapter, **3.3 V logic** | Needed once, to flash. The kit does not include one. A CH341T board worked (set its switches to **TTL** and **3.3 V**). CP2102 and FTDI at 3.3 V also work. |

The firmware detects which of GPIO0/GPIO2 is SDA and which is SCL automatically, so it should work with either wiring.

> **Do not connect 5 V to the ESP-01.** It is a 3.3 V part.

![The kit taken apart: OLED board, base board with the ESP-01, acrylic case](docs/images/clock-disassembled.jpg)

*The kit apart: OLED board on top, base board with the ESP-01 underneath, acrylic case pieces around it.*

![Wiring diagram](docs/images/wiring.svg)

## Wiring for flashing

The ESP-01 pins are: `3V3, RX, RST, IO0, EN, IO2, TX, GND`.

| Adapter | ESP-01 |
|---|---|
| 3.3 V | 3V3 **and** EN |
| GND | GND **and** IO0 (this puts the chip in flash mode) |
| TX | RX |
| RX | TX |

![Flashing setup: USB-serial adapter and jumper wires](docs/images/flashing-setup.jpg)

*A flashing setup: a 3.3 V USB-serial adapter with jumper wires (a mini breadboard makes the split connections — 3.3 V to both 3V3 and EN, GND to both GND and IO0 — easy).*

Notes:
- TX and RX are **crossed**: adapter TX goes to ESP RX.
- IO0 must be tied to GND **at power-up** to flash. After flashing, remove the IO0 wire and power-cycle.
- Some adapters can't supply enough current from the 3.3 V pin. If flashing fails randomly, add a 10 µF to 100 µF capacitor between 3V3 and GND at the ESP.
- You can also flash from an Arduino Uno/Mega by using it as a plain serial bridge, but it is much less reliable than a real USB-serial adapter.

## Optional: layout button

The ESP-01 header exposes four usable GPIO pins: IO0, IO2, TX and RX. This kit's OLED uses **IO0 and IO2** for I²C, so they are taken. **RX (GPIO3)** is free (the firmware always uses the serial port transmit-only), so that is where the button goes. On the kit this was written for, the module just plugs into a socket and RX goes nowhere, so a wire soldered to RX's joint under the socket is enough.

Wire a normal push button between **RX and GND** (no resistor needed, the firmware turns on the internal pull-up). Each press shows the next layout. The choice is temporary: the layout set on the settings page returns after a restart.

- Check with a multimeter (continuity) that RX is not already connected to something on your board, and that your solder does not bridge RX to a neighbouring pin. A bridge to IO0 would put the clock in flash mode at power-up.
- Take the button out of the circuit, or don't press it, while the USB adapter is connected for flashing. The adapter drives RX.
- RST and EN are reset/enable pins, so they are not suitable for a layout button.

## Back up the original firmware first (recommended)

```
pip install esptool
python -m esptool --port COM4 flash-id
python -m esptool --port COM4 read-flash 0 0x100000 original.bin
```

Replace `COM4` with your port (`/dev/ttyUSB0` on Linux). Keep `original.bin` somewhere safe. **Do not publish it**, because it's the vendor's firmware. To restore it later: `python -m esptool --port COM4 write-flash 0 original.bin`.

## Build and flash (Arduino IDE)

1. Install the **ESP8266 board package**: in File → Preferences, add `https://arduino.esp8266.com/stable/package_esp8266com_index.json` under "Additional boards manager URLs", then Boards Manager → install "esp8266 by ESP8266 Community". (Skipping this is the #1 beginner error — the sketch then fails with `ESP8266WiFi.h: No such file or directory`.)
2. Install these libraries (Library Manager):
   - **WiFiManager** by tzapu
   - **U8g2** by olikraus
   - **ArduinoJson** version **7.x**
3. Open the `.ino` from the build you want — `firmware/weather_clock_simple/` (recommended) or `firmware/weather_clock/` — and choose:
   - Board: **Generic ESP8266 Module**
   - Flash Size: **1MB (FS:none OTA:~502KB)**
   - Upload Speed: **115200**
   - Optional: Tools → SSL Support → **Basic SSL ciphers (lower ROM use)** to free some flash.
4. Wire the ESP-01 for flashing (above), plug in the adapter, hold IO0 to GND at power-up.
5. **Upload.** Then remove the IO0 wire and power-cycle the clock.

Size: an earlier build of this firmware reported about 491 KB of code in flash (46% of 1 MB) and 43% of RAM. The current build, with four layouts and the settings page, is somewhat larger (check the "Sketch uses" line in the IDE). There is plenty of room on a 1 MB chip because there is no over-the-air update.

## First-time Wi-Fi setup

1. Power the clock. The screen shows a network name like **"WeatherClock-4821"** and a password such as `Pass: 12345678`. Both the name's number and the password are random and change every boot (a fresh name each time stops your laptop/phone reusing last boot's saved password and failing with a misleading "can't connect").
2. On your phone or laptop, join the **WeatherClock-XXXX** network shown on the screen, with that password. If the phone says "no internet", stay connected and turn mobile data off.
3. Open `http://192.168.4.1`, choose your **2.4 GHz** network, enter its password, and set **Latitude** and **Longitude** to your location before saving (decimal degrees, e.g. `33.8644` and `-118.0539`; long-press a spot in Google Maps to get them). Both builds ask for location on this page — the fields start prefilled with the previous location (a Cerritos, CA default on a fresh clock), so change them to yours; the location is saved with the Wi-Fi and the time zone follows it automatically.
4. The clock reconnects and starts showing the time and weather. (Layout, units and brightness are not on this setup page — on the full build they live on the settings page, next section.) The full build also shows its IP address for 10 seconds (that's the settings page address); the simple build skips that because it has no settings page. On the full build the setup network only reappears if the saved Wi-Fi can't be reached or you press **Forget Wi-Fi**; on the simple build the setup window opens on **every** boot, so changing Wi-Fi or location later is just: power-cycle, join, edit, save.

The setup window closes after 5 minutes (full build). Power-cycle to open it again. **Simple build:** the window opens on every boot instead (90 seconds on a power-on boot, with the progress-bar behavior described in "Two builds" above). If the simple build's saved network can't be reached after the window, the clock runs on its own and keeps retrying the saved network in the background every 30 seconds.

## Optional: Bad Apple screen

The firmware can play a looping black-and-white video on its fifth layout. **No video is included, and none should be committed here**: it is someone else's copyrighted work, so you convert your own copy.

1. Install Python 3 and [ffmpeg](https://ffmpeg.org).
2. `python3 tools/make_badapple.py your_video.mp4 --auto -o firmware/weather_clock/badapple.h`
3. Use `-o firmware/weather_clock/badapple.h` (or move the file there) so `badapple.h` sits next to `weather_clock.ino`, then rebuild. Without that file the layout is left out.

The script scales the video to 128×64 (or 64×32 or 32×16, scaled up on screen), thresholds it, compresses it, checks that it decodes back correctly, and tries to stay under a size budget (default 380 KB). It needs to: the firmware already takes about half of the 1 MB flash. Options: `--width 128|64|32`, `--fps N`, `--max-kb N`, `--crop`, `--invert`, `--start S`, `--duration S`.

Real playback speed is limited by how fast the ESP-01 can push frames to the OLED over software I²C. Open the serial monitor (115200) to see the frames per second actually drawn. If it falls behind, the player skips frames to keep in time. The weather refresh every 15 minutes pauses the video for a second or two. Adding a video makes the firmware too large for any over-the-air update (this firmware has none anyway). Always check the "Sketch uses" line stays under the limit.

## Settings page

Once the clock is on your Wi-Fi, open the IP address shown at boot (for example `http://192.168.1.50`) from a phone or PC **on the same network**. Use `http`, not `https`. `http://weatherclock.local` also works on most iPhones, Macs and Windows PCs, but often not on Android.

Settings:

| Setting | Options |
|---|---|
| Location | Latitude/longitude, with a "Find your city" search |
| Temperature | °F or °C |
| Time | 12-hour or 24-hour |
| Wind | Off, mph, km/h, m/s, knots |
| Screen layout | Detailed, Simple, Clock only, Weather only (and Bad Apple if built in) |
| Screen | Normal or upside down |
| Brightness | Daytime and night, 5-100% |
| Start dimming at | Any hour (dims until sunrise) |
| Screen off schedule | On/off and from/to hours |
| Password | Optional (user name `admin`) |
| Forget Wi-Fi | Clears the saved network and reopens setup |

Saving restarts the clock (about 10 seconds). Out of the box the defaults are °F, 12-hour, mph, upside-down screen, and a Cerritos, CA location prefilled on the setup page — first-time setup is where you replace that with your own location (above).

The page answers a few seconds after the clock joins Wi-Fi. It may be slow for a second or two every 15 minutes while the clock fetches weather.

## Security notes

- **Simple build:** after setup there is no web server on the clock at all. The only web page it ever serves is the setup page, on its own temporary `WeatherClock-XXXX` network, protected by the random per-boot password shown on the screen, and only during the boot setup window (90 seconds on a power-on boot if nobody connects; no time limit while a device is connected; 15-second grace after it disconnects).
- The settings page (full build) runs on your local network only. It is not reachable from the internet unless you forward a port (don't).
- It uses plain HTTP, so the optional password and settings travel **unencrypted** over your Wi-Fi. Keep untrusted devices on a separate guest network.
- Without a password, anyone on your Wi-Fi can change the clock's settings.
- Protections included: requests must be addressed to the clock's own name or IP and saves must come from its own page (blocks other websites from changing settings), 8 wrong password attempts lock the page for 60 seconds, and the setup network has a random per-boot password.
- The weather connection uses HTTPS but **does not verify the server certificate** (`setInsecure`). Someone intercepting your traffic could show fake weather, nothing worse.
- **Your Wi-Fi credentials** are stored in the ESP-01's flash by the SDK (that's how it reconnects after a power cycle). They are never sent anywhere except to your own router, but anyone with physical access to the board can read them back out of flash — treat a lost or sold clock like a device that knows your Wi-Fi password, and change the password if it leaves your hands.
- Over-the-air firmware updates are intentionally **not** included.
- The serial port is transmit-only, so the firmware cannot receive anything over USB serial. Debug text still prints on TX.

## Known limitations and issues

- **No over-the-air update.** The sketch is too large (over half the flash) to download a new copy of itself on a 1 MB chip. Re-flash with the adapter.
- **`weatherclock.local`** does not resolve on many Android devices. Use the IP shown at boot.
- **Guest Wi-Fi / client isolation:** if your phone can't reach the clock, check that both are on the same network (and subnet).
- **2.4 GHz only.** The ESP8266 can't join 5 GHz networks.
- **Wind arrows** are 9×9 pixels, so the diagonals are simple corner shapes.
- **The layout button is temporary.** It changes the screen until the next restart; the settings page sets the boot layout.
- **The time needs a network sync after a power cut.** The ESP-01 has no battery clock, so after unplugging it shows `--:--` until it reaches an NTP server. While it stays powered, it keeps time without Wi-Fi.
- **Weather fetch blocks briefly** (a second or two, up to 10 s on a bad connection) because the ESP8266 has one core.
- Only one weather location is stored. There is no multi-location switch.
- Weather and icons use Open-Meteo's WMO weather codes. Unknown codes fall back to a cloud icon.
- **Core functions confirmed on real hardware** (Wi-Fi connect, time and weather display, settings page via IP, simple-build setup flow). Some features — the layout button, Bad Apple layout, settings password, and the offline screen — have not yet been individually confirmed on hardware.

## Troubleshooting

| Problem | Try |
|---|---|
| esptool: "No serial data received" | IO0 not tied to GND at power-up; TX/RX not crossed; adapter switch not on 3.3 V/TTL; add a capacitor on 3V3 |
| "Access is denied" on the COM port | Close the Serial Monitor and other programs using it; replug the adapter |
| Screen is upside down | Change **Screen** on the settings page |
| Blank screen | Check OLED wiring; the firmware prints the detected pins on the serial monitor at 115200 |
| Compile error: `ESP8266WiFi.h: No such file or directory` | The ESP8266 board package isn't installed, or the wrong board is selected. Install "esp8266 by ESP8266 Community" (see Build and flash, step 1) and select **Generic ESP8266 Module** |
| Laptop says "can't connect" to the WeatherClock network | Forget any old saved `WeatherClock` network on the laptop (from before the per-boot names) so it stops reusing a stale password; then join the `WeatherClock-XXXX` name on the screen and type the password shown |
| Laptop/phone keeps leaving the setup network mid-edit | It is auto-switching back to a network with internet. Turn off "connect automatically" for your home network during setup, or use a computer/phone that stays put; while you are connected there is no countdown, and after a disconnect you still have a 15-second grace to rejoin |
| Browser error right after clicking Save on the setup page | Usually harmless: saving makes the clock tear down the setup network, so the browser loses the page mid-load. Watch the clock — if it goes on to show the time and weather with your new settings, the save worked |
| Setup page "site blocked" | Use `http://` (not https); disconnect mobile data; make sure you joined the `WeatherClock-XXXX` network shown on the screen; turn off VPN/private DNS |
| Settings page won't load | Same Wi-Fi/subnet as the clock; `http` not `https`; wait until the time shows; try `ping <clock IP>` |
| Wrong time or time zone | Set the correct latitude/longitude; the zone comes from the location |
| Weather mark in the corner | Solid = data older than 45 minutes; blinking = Wi-Fi down |
| Layout button does nothing | Wire goes to RX (not TX); other leg to GND; adapter unplugged; touch the wire to GND by hand to test |
| Video layout missing | `badapple.h` must sit next to `weather_clock.ino` when you build |

## How it works

- `fetchWeather()` calls the Open-Meteo forecast API (current conditions plus today's daily values), keeps only the fields it needs, and stores them.
- Local time is NTP time plus the UTC offset Open-Meteo returns for your location, so daylight saving is handled by the server.
- Day/night is decided from today's sunrise and sunset, not a fixed schedule.
- Settings are stored in EEPROM-emulated flash with a version marker; if the layout changes, defaults are restored.
- The simple build stores only two things: the setup location and the learned UTC offset, in a small checksummed EEPROM struct. Everything else is a constant in the code, and the Wi-Fi credentials are kept by the ESP8266 SDK itself (saved by WiFiManager).
- The screen is drawn with U8g2 using hand-made 32×32 (and 48×48) weather bitmaps and a few built-in fonts. `tools/sprites` regenerates them.

## Credits and licenses

- Weather data by **[Open-Meteo](https://open-meteo.com/)**, licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The free API is for **non-commercial** use; please read their [terms](https://open-meteo.com/en/terms) and keep requests low.
- [WiFiManager](https://github.com/tzapu/WiFiManager) (tzapu), [U8g2](https://github.com/olikraus/u8g2) (olikraus), [ArduinoJson](https://arduinojson.org/) (Benoit Blanchon), and the [ESP8266 Arduino core](https://github.com/esp8266/Arduino).
- U8g2 fonts used: logisoso (18, 20, 22, 24, 26, 30), 5x8, 6x12, 6x13B, 7x13B, 10x20 and open_iconic_weather. Their licenses differ, so **check each font's license** in the U8g2 repository before redistributing anything that bundles them.
- This project is not affiliated with the kit's maker or with QWeather.

The code in this repository is released under the **MIT License** (see `LICENSE`).

## Contributing

Issues and pull requests are welcome, especially: photos of other compatible kits and their wiring, new or cleaner icons, a smaller build, translated labels, and confirmation reports from other hardware revisions (use the "different kit" issue template). Please include the firmware version (bottom of the settings page on the full build; `FW_VERSION` at the top of the sketch on the simple build). If you are testing the simple build on hardware, `firmware/weather_clock_simple/TESTING.md` is the hardware test checklist — reports against it are especially useful.
