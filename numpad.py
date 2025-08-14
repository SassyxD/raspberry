# Raspberry Pi + 4x4 Keypad + RGB LED (7 colors)
# Press a key: LED shows assigned color while pressed, turns off when released
# Supports both Common Cathode (default) and Common Anode RGB LEDs

import RPi.GPIO as GPIO
import time

# ====== Hardware configuration ======
COMMON_ANODE = False       # Set True if using Common Anode RGB LED
LED_R = 5                  # Red pin (through 220-330Ω resistor)
LED_G = 6                  # Green pin (through 220-330Ω resistor)
LED_B = 13                 # Blue pin (through 220-330Ω resistor)

# Keypad GPIO pins (BCM numbering)
ROWS = [23, 24, 25, 8]     # R1..R4
COLS = [12, 16, 20, 21]    # C1..C4

KEYPAD = [
    [1, 2, 3, 'A'],
    [4, 5, 6, 'B'],
    [7, 8, 9, 'C'],
    ['*', 0, '#', 'D']
]

# ====== LED control functions ======
def led_raw(r_on, g_on, b_on):
    """Turn each LED color on/off based on RGB LED type"""
    if COMMON_ANODE:
        # For Common Anode: LOW = ON, HIGH = OFF
        GPIO.output(LED_R, GPIO.LOW if r_on else GPIO.HIGH)
        GPIO.output(LED_G, GPIO.LOW if g_on else GPIO.HIGH)
        GPIO.output(LED_B, GPIO.LOW if b_on else GPIO.HIGH)
    else:
        # For Common Cathode: HIGH = ON, LOW = OFF
        GPIO.output(LED_R, GPIO.HIGH if r_on else GPIO.LOW)
        GPIO.output(LED_G, GPIO.HIGH if g_on else GPIO.LOW)
        GPIO.output(LED_B, GPIO.HIGH if b_on else GPIO.LOW)

def led_off():
    """Turn off all LED colors"""
    led_raw(0, 0, 0)

def show_color_for_key(key):
    """Map keypad key to LED color"""
    if key == 1:       # Red
        led_raw(1, 0, 0)
    elif key == 2:     # Green
        led_raw(0, 1, 0)
    elif key == 3:     # Blue
        led_raw(0, 0, 1)
    elif key == 4:     # Yellow (R+G)
        led_raw(1, 1, 0)
    elif key == 5:     # Magenta (R+B)
        led_raw(1, 0, 1)
    elif key == 6:     # Cyan (G+B)
        led_raw(0, 1, 1)
    elif key == 'A':   # White (R+G+B)
        led_raw(1, 1, 1)
    else:
        led_off()

# ====== Keypad scanning function ======
def scan_and_show():
    """Scan keypad and show LED color while key is pressed"""
    for c_idx, c_pin in enumerate(COLS):
        GPIO.output(c_pin, GPIO.LOW)  # Activate column
        for r_idx, r_pin in enumerate(ROWS):
            if GPIO.input(r_pin) == GPIO.LOW:  # Key pressed
                key = KEYPAD[r_idx][c_idx]
                show_color_for_key(key)
                # Wait until key is released
                while GPIO.input(r_pin) == GPIO.LOW:
                    time.sleep(0.05)
                led_off()
        GPIO.output(c_pin, GPIO.HIGH)  # Deactivate column

# ====== Main program ======
GPIO.setmode(GPIO.BCM)

# Setup row pins as inputs with pull-up resistors
for row_pin in ROWS:
    GPIO.setup(row_pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)

# Setup column pins as outputs
for col_pin in COLS:
    GPIO.setup(col_pin, GPIO.OUT)
    GPIO.output(col_pin, GPIO.HIGH)

# Setup RGB LED pins as outputs
GPIO.setup(LED_R, GPIO.OUT)
GPIO.setup(LED_G, GPIO.OUT)
GPIO.setup(LED_B, GPIO.OUT)
led_off()

try:
    while True:
        scan_and_show()
        time.sleep(0.05)

except KeyboardInterrupt:
    led_off()
    GPIO.cleanup()
