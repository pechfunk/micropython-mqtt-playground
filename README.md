# Experimentation with MicroPython and MQTT

This contains experiments with MicroPython and MQTT on ESP32 devboards.
The devboard here has a NeoPixel-compatible RGB LED on Pin(32).

## Simple MQTT LED server

In `mqtt_rgb.py`, there is a simple MicroPython program that interacts
with two topics on an MQTT broker:

* it reads from `terrible/terrible/led`, and if the data is a hex triple like `FF0080`,
  it changes the LED color and updates the change counter

* on `horrible/horrible/counter`, it publishes the change counter when it changes.

### WLAN setup

The script uses a settings file `wlan_settings.json` to store WLAN credentials.
It is stored in the MicroPython filesystem. You can initialize the settings file
by calling `setup_wlan("My SSID", "my_secr3t_passw0rd!!!!")` in the MicroPython console.

