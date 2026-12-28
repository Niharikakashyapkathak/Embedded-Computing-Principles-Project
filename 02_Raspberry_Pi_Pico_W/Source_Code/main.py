"""
Project: Raspberry Pi Pico W - LED Blinking
Author: Niharika Kashyap
Course: B.Tech ECE (AI & ML)

MicroPython example for three external LEDs connected to GP2, GP3 and GP4.
IMPORTANT: These GPIO connections are examples only. Confirm your own wiring
before running this program.
"""

from machine import Pin
from time import sleep

# Assumed example GPIO assignments (not confirmed physical connections).
LED_PINS = (2, 3, 4)

# Create one output pin object for each LED.
leds = [Pin(pin_number, Pin.OUT) for pin_number in LED_PINS]

# Start with all LEDs switched off.
for led in leds:
    led.value(0)

BLINK_DELAY_SECONDS = 0.5

try:
    while True:
        # Turn each LED on and then off, one after another.
        for led in leds:
            led.value(1)
            sleep(BLINK_DELAY_SECONDS)
            led.value(0)
            sleep(BLINK_DELAY_SECONDS)

except KeyboardInterrupt:
    # Leave all LEDs off when the program is stopped in Thonny.
    for led in leds:
        led.value(0)
