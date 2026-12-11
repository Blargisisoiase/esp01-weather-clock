# Changelog

## Full build 0.1.1

- First-time setup now asks for location as well as Wi-Fi: Latitude/Longitude fields on the setup page (prefilled with the current location), saved with the Wi-Fi — a new owner no longer lives with the Cerritos preset until they find the settings page. The settings page can still change it later.
- The setup network name is now unique every boot (WeatherClock-XXXX, like the simple build), so laptops/phones don't reuse a stale saved password against the rotating per-boot password.


## Simple build 0.3.6-simple

- Join screen timing is now a bottom progress bar instead of status text, with the state model the project settled on: the bar drains over the full window while nobody has connected; connecting to the setup network stops the countdown and removes the bar (no timeout while connected); disconnecting after that starts a short 15-second grace bar, after which the portal is closed early (via the loop callback) and the clock boots normally — instead of the remaining time restarting at the full window length.


## Simple build 0.3.5-simple

- Power-on setup window raised 60 s -> 90 s.
- The join screen now shows live status on its top line, redrawn about once a second via WiFiManager's portal loop callback: "Join: connected" while a phone/laptop is on the setup network (no countdown running), switching to "Join: Ns left" counting down once the client disconnects, so you can see exactly how much time is left before the window closes.


## Simple build 0.3.4-simple

- Fixed laptops intermittently failing to join the setup network ("can't connect to this network"): the setup network name is now unique every boot (WeatherClock-XXXX), so clients no longer reuse the previous boot's saved password for the same SSID while the password itself rotates. Also disabled the SDK's background auto-reconnect during the setup window so the radio is not channel-hopping while the AP is up. The join screen now shows the full name on its own line.


## Simple build 0.3.3-simple

- Fixed intermittent "won't connect" after the setup window: the saved-network connect after the portal closes is now a retrying helper (disconnect, settle, up to 3 attempts x 20 s, with the Wi-Fi status code printed to serial) instead of a single WiFi.begin() with a 15 s wait, which raced the AP-to-station switch. WiFiManager clean-connect is also enabled for the portal's own connect attempt.


## Simple build 0.3.2-simple

- Setup window idle timeout is now 60 seconds on a power-on boot (reset reason "Power on" / "External reset"); automatic software restarts keep 30 seconds. The window still stays open indefinitely while a device is connected to the setup network.


## Simple build 0.3.1-simple

- Setup window idle timeout changed from 20 to 30 seconds (still stays open while a phone is connected to the setup network). No other changes from 0.3.0-simple. Superseded by 0.3.2 above for power-on boots.


## Simple build 0.3.0-simple

- Every boot now opens a setup window first (30 seconds as of 0.3.1) (the setup network stays up while a phone is connected to it). Ignoring the window boots normally on the saved Wi-Fi/location; using it changes Wi-Fi and/or location with no flash erase. Connection loss still never wipes anything and retries forever.
- Supersedes 0.2.1-simple below, where changing location required erasing flash.


## Simple build 0.2.1-simple (in `firmware/weather_clock_simple/`)

- Same display layouts and first-time setup as 0.1.0, but the settings web page, mDNS, and the boot IP screen are removed — after setup the clock runs no web server.
- The first-time setup page (192.168.4.1, behind the random per-boot AP password) now also takes latitude/longitude; the location and the learned time zone offset are the only things saved in flash. All other settings are fixed defaults in the code.
- Not yet compiled in the Arduino IDE or tested on hardware — the full build below is the hardware-tested one.

## 0.1.0 (first release; core functions confirmed on the author's hardware — Wi-Fi, time/weather display, and the settings page via IP — some features not yet individually confirmed on hardware)

- Offline screen: after Wi-Fi has been down ~20 s, Detailed, Simple and Weather only show "No connection", the time and the date from the internal clock.
- The clock keeps running when Wi-Fi drops and reconnects on its own instead of restarting; the time zone is saved in flash so the time stays correct after a restart. Wi-Fi power saving is turned off so the settings page answers reliably.
- Settings are reset to defaults when updating from a build that predates this entry (the saved settings layout changed).

- Open-Meteo weather (no API key) with NTP time; time zone follows the location.
- Four screen layouts: Detailed, Simple, Clock only, Weather only. Optional Bad Apple video layout (you supply the video).
- Settings page on the local network: location with city search, units, 12/24-hour, wind, rotation, layout, brightness, dimming, screen-off schedule, optional password, forget Wi-Fi.
- Optional layout button on RX (GPIO3).
- Day/night/sunset icons from sunrise and sunset times; dimming until sunrise.
- Self-recovery restarts and a corner mark for stale weather or Wi-Fi down.
- Setup network has a random per-boot password; the settings page is protected against cross-site requests and password guessing.
