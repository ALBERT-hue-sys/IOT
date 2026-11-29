=============================================================
#  Smart-Campus Energy Status - Running Lights Display
#  Course : BSE 314 / BSE 412 - Internet of Things (CAT 2)
#  Board  : Raspberry Pi Pico (RP2040)  - NOT an ESP32
#  Lang   : MicroPython (v1.22)
#  Tool   : Wokwi simulator (wokwi.com)
#
#  9 LEDs in 3 colour groups, each LED driven from its own GPIO
#  through a 330-ohm current-limiting resistor to GND.
#
#    Group   Meaning                    GPIO pins
#    GREEN   Solar / renewable supply   GP2, GP3, GP4
#    YELLOW  Grid supply / normal load  GP5, GP6, GP7
#    RED     Peak demand / alert        GP8, GP9, GP10
# =============================================================

from machine import Pin
import time

# ---------------- Pin mapping ----------------
GREEN_PINS = (2, 3, 4)
YELLOW_PINS = (5, 6, 7)
RED_PINS = (8, 9, 10)

# Create output pins, all starting OFF (value=0)
GREEN = [Pin(p, Pin.OUT, value=0) for p in GREEN_PINS]
YELLOW = [Pin(p, Pin.OUT, value=0) for p in YELLOW_PINS]
RED = [Pin(p, Pin.OUT, value=0) for p in RED_PINS]

ALL_LEDS = GREEN + YELLOW + RED      # position 0 (left) ... 8 (right)
GROUPS = (GREEN, YELLOW, RED)

# ---------------- Timing (milliseconds) ----------------
CHASE_DELAY = 150       # forward and reverse chase: time per step
PINGPONG_DELAY = 80     # ping-pong sweep: faster for a smooth "scanner" look
GROUP_DELAY = 400       # colour-group chase: time each group stays lit
FILL_DELAY = 120        # bar fill / drain: time per LED
PATTERN_GAP = 300       # all-off pause between patterns
REPEATS = 2             # how many times each pattern repeats before the next


# ---------------- Helper functions ----------------
def all_off():
    """Switch every LED off."""
    for led in ALL_LEDS:
        led.off()


def show_only(index):
    """Light exactly one LED (by position) and switch the rest off."""
    for i, led in enumerate(ALL_LEDS):
        led.value(1 if i == index else 0)


# ---------------- Running patterns ----------------
def forward_chase(delay=CHASE_DELAY):
    """Pattern 1: one LED runs left -> right (green -> yellow -> red)."""
    for i in range(len(ALL_LEDS)):
        show_only(i)
        time.sleep_ms(delay)


def reverse_chase(delay=CHASE_DELAY):
    """Pattern 2: one LED runs right -> left (red -> yellow -> green)."""
    for i in range(len(ALL_LEDS) - 1, -1, -1):
        show_only(i)
        time.sleep_ms(delay)


def ping_pong(delay=PINGPONG_DELAY):
    """Pattern 3: LED sweeps 0..8 and back 7..1 (end LEDs are not doubled)."""
    n = len(ALL_LEDS)
    path = list(range(n)) + list(range(n - 2, 0, -1))
    for i in path:
        show_only(i)
        time.sleep_ms(delay)


def group_chase(delay=GROUP_DELAY):
    """Pattern 4: whole colour groups light one after another."""
    for group in GROUPS:
        all_off()
        for led in group:
            led.on()
        time.sleep_ms(delay)


def fill_and_drain(delay=FILL_DELAY):
    """Pattern 5: bar-graph fills left -> right, then empties right -> left."""
    for led in ALL_LEDS:
        led.on()
        time.sleep_ms(delay)
    for led in reversed(ALL_LEDS):
        led.off()
        time.sleep_ms(delay)


PATTERNS = (
    ("Forward chase", forward_chase),
    ("Reverse chase", reverse_chase),
    ("Ping-pong sweep", ping_pong),
    ("Colour-group chase", group_chase),
    ("Fill and drain", fill_and_drain),
)


# ---------------- Main program ----------------
def main():
    all_off()
    print("Smart-Campus running lights started (Ctrl+C to stop)")
    cycle = 0
    while True:                         # loop continuously
        cycle += 1
        print("--- Cycle", cycle, "---")
        for name, pattern in PATTERNS:
            print("Pattern:", name)
            for _ in range(REPEATS):
                pattern()
            all_off()
            time.sleep_ms(PATTERN_GAP)


try:
    main()
except KeyboardInterrupt:
    all_off()                           # leave the board in a safe state
    print("Stopped - all LEDs off")