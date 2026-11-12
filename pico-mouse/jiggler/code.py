# =============================================================================
# code.py - Mouse Jiggler for the Raspberry Pi Pico 2 W
# =============================================================================
#
# WHAT IT DOES
#   When you plug the Pico into your PC, the PC thinks a mouse was plugged in.
#   Every 30 seconds the "mouse" nudges the cursor 1 pixel right and then
#   1 pixel back left. The PC counts that as "someone is using me" and
#   restarts its sleep countdown, so it never falls asleep.
#
# HOW TO READ THIS FILE
#   Any line starting with # is a COMMENT. Python skips it completely.
#   Comments are notes for humans. Delete every comment and the program
#   would still run exactly the same.
#
#   Python reads this file from TOP to BOTTOM, one line at a time,
#   like you read a recipe.
#
# For a much longer explanation of every line, open LEARN.md.
# =============================================================================


# -----------------------------------------------------------------------------
# PART 1: IMPORTS - grabbing the tools we need
# -----------------------------------------------------------------------------
# "import" means "go get this toolbox so I can use what's inside it".
# Python starts out knowing only basic things. Toolboxes add more.

import time  # tools for waiting: time.sleep(5) means "pause for 5 seconds"
import board  # the names of the Pico's pins and parts, like board.LED
import digitalio  # tools to switch pins on/off (we use it for the light)
import usb_hid  # lets the Pico pretend to be a mouse/keyboard over USB

# "from X import Y" means "from the toolbox X, take out just the tool Y".
# adafruit_hid is the library you copied into the lib folder.
# Mouse is the tool that knows how to talk to the PC like a real mouse.
from adafruit_hid.mouse import Mouse


# -----------------------------------------------------------------------------
# PART 2: SETTINGS - numbers you are allowed to play with
# -----------------------------------------------------------------------------
# A VARIABLE is a labelled box that holds a value.
#   JIGGLE_EVERY_SECONDS = 30
#   ^ the label            ^ what goes in the box
# The "=" does NOT mean "equals" like in maths. It means "put into the box".
#
# Names in CAPITAL LETTERS are a Python habit meaning "a setting that never
# changes while the program runs". Python doesn't enforce it, it's a promise.

# How many seconds to wait between jiggles.
# This MUST be shorter than your PC's sleep timer. 30 is safe for a
# 1-minute or a 5-minute timer.
JIGGLE_EVERY_SECONDS = 30

# How many pixels to move each time. 1 is too small to notice.
# While testing, try 50 so you can actually SEE it move, then set it back.
JIGGLE_DISTANCE = 1


# -----------------------------------------------------------------------------
# PART 3: SETUP - things that happen once, at the start
# -----------------------------------------------------------------------------

# --- The little green light on the Pico ---
# DigitalInOut(...) builds an object that controls one pin.
# board.LED is the name of the pin the light is connected to.
led = digitalio.DigitalInOut(board.LED)

# A pin can LISTEN (input, like a button) or TALK (output, like a light).
# The light needs us to talk to it, so: OUTPUT.
# The dot "." means "the thing inside". led.direction = "the led's direction".
led.direction = digitalio.Direction.OUTPUT


# --- A FUNCTION: a recipe we write now and use later ---
# "def" means "define a function". Writing the recipe does NOT cook it.
# The code inside only runs when we "call" it by writing its name with ().
#
# Everything INDENTED (pushed right by 4 spaces) under the "def" line
# belongs to the function. Indentation is how Python knows what is "inside"
# something. Get it wrong and Python stops with an IndentationError.
def connect_mouse():
    # "while True:" means "repeat the indented code below forever"
    # (or until something makes us leave, like "return" does).
    while True:
        # "try:" means "attempt this. If it goes wrong, don't crash,
        #               jump to the 'except' part instead."
        try:
            # Ask the PC to accept us as a mouse.
            # If it works, "return" hands the mouse back to whoever called
            # this function, and that also ends the function (and the loop).
            return Mouse(usb_hid.devices)
        # OSError is the kind of error we get when the PC isn't ready yet
        # (still booting, or plugged in too early).
        except OSError:
            print("PC not ready yet, trying again in 1 second...")
            time.sleep(1)  # wait, then the while loop tries again


# --- Another function: one single jiggle ---
def jiggle(mouse):
    # "mouse" in the brackets is a PARAMETER: the function's ingredient.
    # Whoever calls jiggle(...) must hand it a mouse to wiggle.

    # x is left/right. A positive number moves right.
    # "x=..." is a KEYWORD ARGUMENT: we name which value we are giving.
    mouse.move(x=JIGGLE_DISTANCE)

    # Wait a tenth of a second so the PC sees two separate moves.
    time.sleep(0.1)

    # The minus sign makes it negative: move left by the same amount,
    # so the cursor ends up exactly where it started.
    mouse.move(x=-JIGGLE_DISTANCE)


# --- Now actually USE the first recipe ---
# Call connect_mouse() and put the mouse it returns into a box called "mouse".
mouse = connect_mouse()

# print(...) sends text to the PC's serial console (Thonny's Shell panel).
# It does NOT show up on screen anywhere else. It's for you, for debugging.
print("Jiggler ready! Jiggling every", JIGGLE_EVERY_SECONDS, "seconds.")

# A counter that starts at zero. We add 1 each jiggle.
jiggle_count = 0


# -----------------------------------------------------------------------------
# PART 4: THE MAIN LOOP - runs forever until you unplug the Pico
# -----------------------------------------------------------------------------
while True:
    # Light ON: "I'm about to jiggle".
    # True and False are Python's yes/no values (always a capital first letter).
    led.value = True

    try:
        jiggle(mouse)  # call our recipe and hand it our mouse

        # Take what's in the box, add 1, put the result back in the box.
        jiggle_count = jiggle_count + 1
        print("Jiggle number", jiggle_count)

    except OSError:
        # If the PC is asleep or the cable wobbled, sending fails.
        # Instead of crashing, we print a note and simply try again next time.
        print("PC didn't answer this time. Trying again later.")

    # Keep the light on a tiny bit longer so your eye can catch the blink.
    time.sleep(0.2)

    # Light OFF: "done, now waiting".
    led.value = False

    # Do nothing until it's time for the next jiggle.
    time.sleep(JIGGLE_EVERY_SECONDS)

    # Here we reach the bottom of the loop, so Python jumps back up
    # to "while True:" and does it all again.
