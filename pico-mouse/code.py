# code.py - Pico Mouse (first module of Singularity)
#
# Turns a Raspberry Pi Pico 2 W into a USB mouse:
#   joystick        -> moves the cursor
#   two buttons     -> left click / right click
#   scroll button   -> hold it and push the joystick up/down to scroll
#
# CircuitPython runs this file automatically every time the Pico powers up.
# You should not need to edit this file to tune the mouse: change config.json.

import json
import time

import analogio  # reads "how much" voltage is on a pin (the joystick)
import board  # the names of the pins on this board (GP26, GP14, ...)
import digitalio  # reads "on or off" pins (the buttons)
import usb_hid  # lets the Pico pretend to be a keyboard/mouse
from adafruit_hid.mouse import Mouse

# usb_cdc is the "extra serial cable" that boot.py switches on.
# If it is missing we still work - we just print the status instead.
try:
    import usb_cdc
except ImportError:
    usb_cdc = None


# ---------------------------------------------------------------------------
# Constants (things that never change while the program runs)
# ---------------------------------------------------------------------------

DEVICE_NAME = "pico-mouse"

# How long to nap between loops. 0.01 s = about 100 loops per second.
LOOP_DELAY_S = 0.01

# The joystick reading is a number from 0 (0 volts) to 65535 (3.3 volts).
ADC_MAX = 65535

# Used for any setting that is missing from config.json.
DEFAULTS = {
    "joystick_x_pin": "GP26",
    "joystick_y_pin": "GP27",
    "left_button_pin": "GP14",
    "right_button_pin": "GP15",
    "scroll_button_pin": "GP22",
    "sensitivity": 900,
    "scroll_speed": 12,
    "dead_zone": 0.12,
    "invert_x": False,
    "invert_y": False,
    "debounce_ms": 20,
    "status_interval_s": 5,
}


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------


def now_ms():
    """Milliseconds since the Pico was switched on, as a whole number.

    We use whole numbers on purpose: decimal numbers on a Pico get blurry
    after it has been on for a day or two, whole numbers never do.
    """
    return time.monotonic_ns() // 1_000_000


def load_config():
    """Read config.json. Anything missing or broken falls back to DEFAULTS."""
    config = dict(DEFAULTS)  # start with a copy of the defaults

    try:
        with open("config.json") as file:
            user_settings = json.load(file)
    except OSError:
        print("config.json not found - using default settings")
        return config
    except ValueError:
        print("config.json has a typo (not valid JSON) - using default settings")
        return config

    if not isinstance(user_settings, dict):
        print("config.json must start with { and end with } - using default settings")
        return config

    for key, value in user_settings.items():
        if key in DEFAULTS:
            config[key] = value
        elif not key.startswith("_"):  # keys starting with _ are notes to yourself
            print("config.json: unknown setting ignored:", key)

    return config


def number_setting(config, key, lowest, highest):
    """Get a number from the config and keep it inside a sensible range."""
    value = config[key]
    # (True/False secretly count as numbers in Python, so reject them first.)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        print("config.json:", key, "must be a number - using", DEFAULTS[key])
        value = DEFAULTS[key]
    return min(max(value, lowest), highest)


def get_pin(name):
    """Turn a pin name from the config ("GP26") into the real pin."""
    try:
        return getattr(board, name)
    except (AttributeError, TypeError):
        raise ValueError('config.json: "' + str(name) + '" is not a pin on this board')


def find_center(joystick_axis, samples=50):
    """Measure where the joystick rests when nobody is touching it.

    Cheap joysticks do not rest exactly in the middle, so we take 50 quick
    readings and use the average as "the middle".
    """
    total = 0
    for _ in range(samples):
        total += joystick_axis.value
        time.sleep(0.005)
    center = total // samples
    # Keep it away from the very ends so we never divide by zero later.
    return min(max(center, 1), ADC_MAX - 1)


def read_tilt(joystick_axis, center, dead_zone, invert):
    """Read one joystick direction as a number from -1.0 to +1.0.

    0.0 means "resting", +1.0 means "pushed all the way one way",
    -1.0 means "pushed all the way the other way".
    """
    raw = joystick_axis.value

    # Step 1: how far from the middle are we, as a fraction of the way there?
    if raw >= center:
        tilt = (raw - center) / (ADC_MAX - center)
    else:
        tilt = (raw - center) / center
    tilt = max(-1.0, min(1.0, tilt))

    # Step 2: the dead zone. Tiny wobbles near the middle count as zero,
    # which is what stops the cursor drifting on its own.
    size = abs(tilt)
    if size < dead_zone:
        return 0.0

    # Step 3: stretch what is left so movement starts gently from zero
    # at the edge of the dead zone instead of jumping.
    size = (size - dead_zone) / (1 - dead_zone)

    # Step 4: square it. A small push becomes very slow (easy to aim),
    # a full push is still full speed. 0.5 * 0.5 = 0.25, but 1 * 1 = 1.
    size = size * size

    # Step 5: put the direction (plus or minus) back.
    if tilt < 0:
        size = -size
    if invert:
        size = -size
    return size


class Button:
    """A push button wired between a pin and GND, with debouncing.

    When you press a real button, the metal inside bounces for a few
    milliseconds, which looks like lots of super-fast presses. Debouncing
    means: only believe the button once it has stayed the same for a moment.
    """

    def __init__(self, pin, debounce_ms):
        self.io = digitalio.DigitalInOut(pin)
        self.io.direction = digitalio.Direction.INPUT
        # Pull-up: the pin rests at "on" by itself. Pressing the button
        # connects it to GND, which makes it read "off". No resistor needed.
        self.io.pull = digitalio.Pull.UP
        self.debounce_ms = debounce_ms
        self.pressed = False  # the state we trust
        self._last_reading = False  # the newest (maybe bouncy) reading
        self._last_change_ms = now_ms()  # when the reading last flipped

    def update(self, now):
        """Check the button. Returns True only when `pressed` just changed."""
        reading = not self.io.value  # backwards because of the pull-up

        if reading != self._last_reading:
            # It flipped: restart the stopwatch and wait to see if it stays.
            self._last_reading = reading
            self._last_change_ms = now
        elif reading != self.pressed and now - self._last_change_ms >= self.debounce_ms:
            # It has stayed flipped long enough: believe it.
            self.pressed = reading
            return True
        return False


def send_status(port):
    """Tell the PC we are alive, as one line of JSON."""
    line = json.dumps({"device": DEVICE_NAME, "status": "online"}) + "\n"
    if port is None:
        # No extra serial cable (boot.py not installed): use the normal one.
        print(line, end="")
    elif port.connected:
        # Only write when a program on the PC is actually listening.
        port.write(line.encode("utf-8"))


# ---------------------------------------------------------------------------
# Setup (runs once)
# ---------------------------------------------------------------------------

config = load_config()

sensitivity = number_setting(config, "sensitivity", 50, 5000)  # pixels per second
scroll_speed = number_setting(config, "scroll_speed", 1, 100)  # notches per second
dead_zone = number_setting(config, "dead_zone", 0.0, 0.9)
debounce_ms = number_setting(config, "debounce_ms", 0, 500)
status_interval_ms = int(number_setting(config, "status_interval_s", 1, 3600) * 1000)
invert_x = config["invert_x"] is True
invert_y = config["invert_y"] is True

joystick_x = analogio.AnalogIn(get_pin(config["joystick_x_pin"]))
joystick_y = analogio.AnalogIn(get_pin(config["joystick_y_pin"]))

left_button = Button(get_pin(config["left_button_pin"]), debounce_ms)
right_button = Button(get_pin(config["right_button_pin"]), debounce_ms)
scroll_button = Button(get_pin(config["scroll_button_pin"]), debounce_ms)

# The little light on the Pico: off while starting, on when ready.
led = digitalio.DigitalInOut(board.LED)
led.direction = digitalio.Direction.OUTPUT
led.value = False

# The extra serial port for status messages (None if boot.py is not installed).
status_port = usb_cdc.data if usb_cdc is not None else None
if status_port is not None:
    status_port.write_timeout = 0  # never wait around if the PC is not reading

# Wait until the PC is ready to accept us as a mouse.
mouse = None
while mouse is None:
    try:
        mouse = Mouse(usb_hid.devices)
    except OSError:
        time.sleep(1)  # PC asleep or still starting up: try again

# Learn where the joystick rests. Do not touch it during this half second!
center_x = find_center(joystick_x)
center_y = find_center(joystick_y)

led.value = True
print("Pico Mouse ready. Joystick center:", center_x, center_y)

# "Piggy banks" for leftover movement. The mouse can only move whole pixels,
# so if we want to move 0.4 of a pixel we save it up until it adds up to 1.
leftover_x = 0.0
leftover_y = 0.0
leftover_scroll = 0.0

last_loop_ms = now_ms()
next_status_ms = last_loop_ms


# ---------------------------------------------------------------------------
# Main loop (runs forever, about 100 times per second)
# ---------------------------------------------------------------------------

while True:
    now = now_ms()
    seconds_passed = (now - last_loop_ms) / 1000
    last_loop_ms = now

    # Read every input first...
    left_changed = left_button.update(now)
    right_changed = right_button.update(now)
    scroll_button.update(now)
    tilt_x = read_tilt(joystick_x, center_x, dead_zone, invert_x)
    tilt_y = read_tilt(joystick_y, center_y, dead_zone, invert_y)

    # ...then tell the PC what happened.
    try:
        # Clicks. Press and release are sent separately so that holding
        # the button lets you drag things, just like a normal mouse.
        if left_changed:
            if left_button.pressed:
                mouse.press(Mouse.LEFT_BUTTON)
            else:
                mouse.release(Mouse.LEFT_BUTTON)
        if right_changed:
            if right_button.pressed:
                mouse.press(Mouse.RIGHT_BUTTON)
            else:
                mouse.release(Mouse.RIGHT_BUTTON)

        if scroll_button.pressed:
            # Scroll mode: joystick up/down turns the wheel, cursor stays put.
            # Minus sign because pushing the stick "up" gives a smaller y,
            # but "wheel up" is a positive number.
            leftover_scroll += -tilt_y * scroll_speed * seconds_passed
            notches = int(leftover_scroll)
            leftover_scroll -= notches
            leftover_x = 0.0
            leftover_y = 0.0
            if notches != 0:
                mouse.move(wheel=notches)
        else:
            # Normal mode: speed x time = distance to move this loop.
            leftover_x += tilt_x * sensitivity * seconds_passed
            leftover_y += tilt_y * sensitivity * seconds_passed
            move_x = int(leftover_x)
            move_y = int(leftover_y)
            leftover_x -= move_x
            leftover_y -= move_y
            leftover_scroll = 0.0
            if move_x != 0 or move_y != 0:
                mouse.move(x=move_x, y=move_y)
    except OSError:
        # The PC was not listening for a moment (asleep, cable wiggle).
        # Skip this loop and carry on - never crash the mouse.
        pass

    # Status message for Singularity. The mouse works fine if nobody reads it.
    if now >= next_status_ms:
        send_status(status_port)
        next_status_ms = now + status_interval_ms

    time.sleep(LOOP_DELAY_S)
