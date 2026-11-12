# Mouse Jiggler (step 0 of Pico Mouse)

The smallest possible version of the Pico Mouse. No wires, no buttons, no
joystick. Plug the Pico 2 W into your PC and it:

1. shows up as a mouse,
2. nudges the cursor 1 pixel right and back every 30 seconds,
3. blinks its green light each time,

so the PC never thinks you've walked away and never goes to sleep.

**Want to understand the code?** Read [LEARN.md](LEARN.md). It goes through
`code.py` piece by piece.

## Install

You need CircuitPython and the `adafruit_hid` library on the Pico first. Do
steps 1 and 2 of [../FLASHING.md](../FLASHING.md).

Then:

1. Copy **this folder's** `code.py` onto the `CIRCUITPY` drive, replacing the
   one there. (Not the `code.py` one folder up. That's the joystick mouse.)
2. If `boot.py` or `config.json` from the joystick mouse are on the drive,
   you can leave them; the jiggler ignores them.
3. Save. The Pico restarts by itself and starts jiggling within a few seconds.

## Test it

| Test | What should happen |
|---|---|
| Watch the Pico | Green light blinks once right away, then once every 30 seconds |
| Set `JIGGLE_DISTANCE = 50` in `code.py` and save | You can now **see** the cursor hop right and back. Set it back to `1` after |
| Leave the PC alone longer than its sleep time | It stays awake |
| Unplug the Pico, leave the PC alone | It goes to sleep as usual, so you know it was the Pico keeping it awake |
| Open Thonny's Shell (see [LEARN.md](LEARN.md#seeing-the-print-messages)) | `Jiggle number 1`, `Jiggle number 2`, ... |

## Good to know

- **It can't wake a PC that's already asleep.** It only stops it from falling
  asleep. A sleeping PC stops listening to USB devices.
- **To let the PC sleep again, unplug the Pico.**
- **Check your timer:** Windows Settings > System > Power (& battery) > "Screen
  and sleep". The jiggle time (30 s) must be shorter than the shortest timer
  there.
- **Jiggling more doesn't help.** See LEARN.md for why.
