# Simple build — test package (v0.2.1-simple)

## Wiring: ESP-01 to USB-serial adapter (for flashing)

Adapter must be set to **3.3 V logic** (TTL / 3.3 V switches on a CH341T). **Never connect 5 V to the ESP-01.**

| Adapter | ESP-01 |
|---|---|
| 3.3 V | 3V3 **and** EN |
| GND | GND **and** IO0 (IO0 to GND at power-up = flash mode) |
| TX | RX |
| RX | TX |

- TX/RX are **crossed**: adapter TX goes to ESP RX, adapter RX goes to ESP TX.
- If flashing fails randomly, add a 10–100 µF capacitor between 3V3 and GND at the ESP (some adapters can't supply enough current).
- After uploading: remove the IO0-to-GND wire and power-cycle, or the clock boots back into flash mode.

## Flash it
1. Arduino IDE: ESP8266 board package installed; libraries: WiFiManager (tzapu), U8g2, ArduinoJson 7.x
2. Open `weather_clock_simple/weather_clock_simple.ino`
3. Board: Generic ESP8266 Module · Flash Size: 1MB (FS:none OTA:~502KB) · Upload Speed: 115200
4. For a true first-run test, first set Tools → Erase Flash: "All Flash Contents" for one upload (wipes saved Wi-Fi + location), then set it back afterwards.
5. Wire IO0 to GND at power-up (see above), upload, remove the IO0 wire, power-cycle.

## What to check
1. Screen shows "Join: WeatherClock", a Pass: number, and "Open 192.168.4.1"
2. Join WeatherClock Wi-Fi with that password, open http://192.168.4.1
3. Pick your 2.4 GHz network, enter its password, AND fill in Latitude / Longitude (decimal degrees) on the same page, then save
4. Clock should connect and show time + weather for YOUR location (not Cerritos)
5. Power-cycle: it should reconnect on its own, no setup page, no IP shown, straight to time/weather
6. Optional: open Serial Monitor (115200) — look for "Setup location saved: <lat>, <lon>" and "Weather updated"

## Notes
- No settings page in this build. To change Wi-Fi/location later: Erase Flash "All Flash Contents" once, re-upload, and setup returns.
- If anything fails, note what the screen showed and any serial output and send it back.
