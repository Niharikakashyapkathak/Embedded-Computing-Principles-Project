"""
BlinkSafe - Raspberry Pi Pico W
MicroPython implementation. USB serial commands:
0=OFF, 1=NORMAL, 2=SEQUENTIAL, 3=ALTERNATE, 4=LEFT,
5=RIGHT, 6=HAZARD, 7=RUNNING. Set speed with S=50..2000 (ms).
"""
from machine import Pin
from time import ticks_ms, ticks_diff, sleep_ms
import sys
import uselect

LED_PINS = (2, 3, 4, 5, 6, 7, 8, 9, 10, 11)
LEFT_INDICES = (0, 1, 2, 3, 4)
RIGHT_INDICES = (5, 6, 7, 8, 9)
DEFAULT_INTERVAL_MS = 300
MIN_INTERVAL_MS = 50
MAX_INTERVAL_MS = 2000

MODE_OFF = 0
MODE_NORMAL = 1
MODE_SEQUENTIAL = 2
MODE_ALTERNATE = 3
MODE_LEFT = 4
MODE_RIGHT = 5
MODE_HAZARD = 6
MODE_RUNNING = 7

leds = [Pin(pin, Pin.OUT, value=0) for pin in LED_PINS]
mode = MODE_OFF
interval_ms = DEFAULT_INTERVAL_MS
last_step = ticks_ms()
phase = 0
sequence_index = 0
poller = uselect.poll()
poller.register(sys.stdin, uselect.POLLIN)


def write_frame(indices):
    active = set(indices)
    for index, led in enumerate(leds):
        led.value(1 if index in active else 0)


def all_off():
    write_frame(())


def all_on():
    write_frame(range(len(leds)))


def normal_blink(step):
    all_on() if step else all_off()


def sequential_blink(step):
    write_frame(range(step + 1))


def alternate_blink(step):
    write_frame(range(0, 10, 2) if step else range(1, 10, 2))


def left_indicator(step):
    write_frame(LEFT_INDICES if step else ())


def right_indicator(step):
    write_frame(RIGHT_INDICES if step else ())


def hazard_warning(step):
    all_on() if step else all_off()


def running_light(step):
    write_frame((step,))


def set_mode(new_mode):
    global mode, phase, sequence_index, last_step
    mode = new_mode
    phase = 0
    sequence_index = 0
    last_step = ticks_ms()
    all_off()
    print("Mode:", mode_name(mode))


def mode_name(value):
    names = {
        MODE_OFF: "OFF", MODE_NORMAL: "NORMAL", MODE_SEQUENTIAL: "SEQUENTIAL",
        MODE_ALTERNATE: "ALTERNATE", MODE_LEFT: "LEFT", MODE_RIGHT: "RIGHT",
        MODE_HAZARD: "HAZARD", MODE_RUNNING: "RUNNING"
    }
    return names.get(value, "UNKNOWN")


def process_command(command):
    global interval_ms
    command = command.strip().upper()
    if not command:
        return
    if command.startswith("S="):
        try:
            requested = int(command[2:])
            interval_ms = max(MIN_INTERVAL_MS, min(MAX_INTERVAL_MS, requested))
            print("Interval:", interval_ms, "ms")
        except ValueError:
            print("Invalid speed. Use S=50..2000")
        return
    if command.isdigit() and MODE_OFF <= int(command) <= MODE_RUNNING:
        set_mode(int(command))
    elif command in ("HELP", "?"):
        print("Commands: 0 OFF, 1 NORMAL, 2 SEQUENTIAL, 3 ALTERNATE, "
              "4 LEFT, 5 RIGHT, 6 HAZARD, 7 RUNNING, S=ms")
    else:
        print("Unknown command. Send HELP.")


def update_pattern(now):
    global phase, sequence_index, last_step
    if mode == MODE_OFF:
        return
    if ticks_diff(now, last_step) < interval_ms:
        return
    last_step = now

    if mode == MODE_NORMAL:
        phase ^= 1
        normal_blink(phase)
    elif mode == MODE_SEQUENTIAL:
        sequential_blink(sequence_index)
        sequence_index = (sequence_index + 1) % 10
    elif mode == MODE_ALTERNATE:
        phase ^= 1
        alternate_blink(phase)
    elif mode == MODE_LEFT:
        phase ^= 1
        left_indicator(phase)
    elif mode == MODE_RIGHT:
        phase ^= 1
        right_indicator(phase)
    elif mode == MODE_HAZARD:
        phase ^= 1
        hazard_warning(phase)
    elif mode == MODE_RUNNING:
        running_light(sequence_index)
        sequence_index = (sequence_index + 1) % 10


def main():
    all_off()
    print("BlinkSafe Pico W ready. Send HELP for commands.")
    while True:
        if poller.poll(0):
            line = sys.stdin.readline()
            if line:
                process_command(line)
        update_pattern(ticks_ms())
        sleep_ms(2)


try:
    main()
except KeyboardInterrupt:
    all_off()
    print("BlinkSafe stopped; all LEDs OFF.")
