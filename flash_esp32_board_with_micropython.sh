#!/bin/bash

# you need https://micropython.org/resources/firmware/ESP32_GENERIC-20250911-v1.26.1.bin
# you need `pip install esptool`

esptool erase_flash
esptool write_flash 0x1000 ESP32_GENERIC-20250911-v1.26.1.bin
