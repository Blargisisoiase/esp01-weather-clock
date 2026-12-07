# Simple build — test package (v0.3.6-simple)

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

### Compile & flash
- [ ] Compiles with no errors (libraries: WiFiManager, U8g2, ArduinoJson 7.x; board: Generic ESP8266 Module, Flash 1MB FS:none)
- [ ] Uploads and the clock boots after removing the IO0 wire and power-cycling

### Setup window (every boot)
- [ ] Screen shows "Join:", a network name like "WeatherClock-4821" (different number every boot), a Pass: number, and "Open 192.168.4.1"
- [ ] Joining the WeatherClock-XXXX network with the wrong password fails; the shown password works. Your laptop should ask for the password fresh each boot (new network name) instead of silently reusing last boot's
- [ ] The password is different on the next boot
- [ ] While your phone or laptop is connected to the WeatherClock network, the window stays open past the timeout
- [ ] Power-on boot (plug in / power-cycle), nobody connected: the bar along the bottom of the join screen drains over ~90 seconds and the window closes when it empties
- [ ] While your laptop/phone is connected to the setup network, the bar is gone and no countdown runs; disconnect and a short bar drains over ~15 seconds, then the window closes and the clock boots

### First-time setup
- [ ] At http://192.168.4.1 the page lists nearby 2.4 GHz networks
- [ ] Latitude and Longitude fields are on the same page as the Wi-Fi choice
- [ ] Save with your Wi-Fi + your lat/lon: clock connects and shows time + weather for YOUR location (not Cerritos)
- [ ] Serial Monitor (115200) shows "Setup location saved: <your lat>, <your lon>" and "Weather updated"
- [ ] Weather looks right: temp, high/low, condition, rain %, wind all plausible for where you are

### Normal boot (ignore the window)
- [ ] Power-cycle, don't touch setup: after the ~90 s power-on window (connecting to the saved Wi-Fi retries up to 3 times, ~20 s each, so allow up to about a minute on a bad day) it joins the saved Wi-Fi on its own
- [ ] No IP address is shown; no settings page exists if you browse to the clock's IP
- [ ] Time is correct for your time zone, including AM/PM

### Changing things (no flash erase)
- [ ] Power-cycle, use the window: change ONLY the location (re-pick network, re-enter password, new lat/lon) → clock comes up showing the new location's weather
- [ ] Power-cycle, use the window: switch to a different Wi-Fi network → clock connects to the new network and keeps working after another power-cycle

### Losing connection
- [ ] Turn the router off (or walk the clock out of range) while running: after ~20 s the "No connection" screen appears with the time still counting
- [ ] Leave it >45 min if you can: corner mark shows stale weather (or just trust the code on this one)
- [ ] Router back on: clock reconnects by itself within ~30 s, weather refreshes a few seconds later, normal layout returns
- [ ] Saved Wi-Fi and location are NOT wiped by any of this — no setup needed after a dropout

### Display & extras
- [ ] Detailed layout: icon, temp, H/L, condition, rain %, wind + arrow, time, date all fit, nothing overlapping or cut off
- [ ] Screen dims at night (from midnight until sunrise) and brightens again in the morning
- [ ] If you have the button wired: each press cycles Detailed → Simple → Clock only → Weather only, and a power-cycle returns to Detailed
- [ ] Unplug mid-run and plug back in: it recovers on its own through the normal boot flow

## Notes
- No settings page in this build. To change Wi-Fi/location later: power-cycle and use the setup window (90 seconds on a power-on boot). Erasing flash is no longer needed for changes.
- If connecting to the saved Wi-Fi fails, check the Serial Monitor (115200) for "Saved Wi-Fi connect attempt" lines and the "Wi-Fi status N" code after a failed attempt (1 = router not found, 4 = connect failed / wrong password, 6 = disconnected) and send those back.
