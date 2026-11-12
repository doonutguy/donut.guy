# Pico Mouse

A Raspberry Pi Pico 2 W that plugs into your PC and acts as a real USB
mouse. First module of **Singularity**.

> **New to Python? Start with [`jiggler/`](jiggler/)** — a tiny version with no
> wiring that just keeps your PC awake, plus a line-by-line lesson
> ([jiggler/LEARN.md](jiggler/LEARN.md)). Come back here when it makes sense.

- Joystick moves the cursor (with a dead zone, so it never drifts)
- Two buttons: left click and right click (hold to drag)
- Hold the scroll button and push the joystick up/down to scroll
- Speed and feel are tuned in `config.json`, no code changes needed
- Every few seconds it sends `{"device": "pico-mouse", "status": "online"}`
  over USB serial, ready for Singularity to pick up later

The PC needs **no driver and no software**. To the PC, this is just a mouse.

## Parts

| Part | Notes |
|---|---|
| Raspberry Pi Pico 2 W | Wi-Fi isn't used yet. A plain Pico or Pico 2 also works with that board's CircuitPython file |
| Analog joystick module | The common "KY-023" style with 5 pins |
| 2 push buttons | Any small tactile buttons |
| Breadboard + jumper wires | |
| Micro-USB **data** cable | Charge-only cables will not work. USB-C to Micro-USB is fine if your PC only has USB-C |

## Files

| File | What it does |
|---|---|
| `code.py` | The joystick mouse program. CircuitPython runs it automatically at power-up. |
| [`jiggler/`](jiggler/) | Step 0: keep-awake jiggler with a Python lesson. Has its own `code.py`. |
| `config.json` | Your settings (pins, speed, dead zone...). |
| `boot.py` | Optional. Opens a second serial port just for the status message. |
| [`WIRING.md`](WIRING.md) | Which wire goes where. |
| [`FLASHING.md`](FLASHING.md) | How to install everything on the Pico. |

## Quick start

1. Wire it up: [WIRING.md](WIRING.md)
2. Install CircuitPython and copy the files: [FLASHING.md](FLASHING.md)
3. Plug in **without touching the joystick**. When the Pico's light turns on,
   it is ready.

> **Why "don't touch the joystick"?** During the first half second the Pico
> measures where the joystick rests and calls that "the middle". If you are
> pushing it at that moment, it learns the wrong middle and the cursor drifts.
> Fix: let go and replug.

## Settings (`config.json`)

Open `config.json` on the `CIRCUITPY` drive, change a number, save. The Pico
restarts by itself with the new settings (again: hands off the joystick).

| Setting | Default | What it means |
|---|---|---|
| `sensitivity` | `900` | Cursor speed at full tilt, in pixels per second. Bigger = faster. Try 400 (slow) to 2000 (fast). |
| `scroll_speed` | `12` | Scroll speed at full tilt, in wheel "clicks" per second. |
| `dead_zone` | `0.12` | How much of the joystick's travel near the middle is ignored (0.12 = 12%). Cursor drifting on its own? Raise it a little (0.15, 0.2). |
| `invert_x` | `false` | Set to `true` if left and right are swapped. |
| `invert_y` | `false` | Set to `true` if up and down are swapped. |
| `debounce_ms` | `20` | How long a button must stay pressed before it counts. One click registering as two? Raise it (30, 50). |
| `status_interval_s` | `5` | Seconds between status messages. |
| `joystick_x_pin`, `joystick_y_pin` | `GP26`, `GP27` | Joystick pins. Must be `GP26`, `GP27` or `GP28` (the only pins that can measure voltage). Up/down and left/right mixed up? Swap these two. |
| `left_button_pin`, `right_button_pin`, `scroll_button_pin` | `GP14`, `GP15`, `GP22` | Button pins. Any free `GP` pin works. |

JSON is picky: no comma after the last setting, `true`/`false` in lowercase,
names in "double quotes". If the file has a typo, the mouse still works using
the default settings and prints a message telling you so (see
[Seeing messages](#seeing-messages-from-the-pico)).

## Test each step before the next

All five features are in `code.py` already, but you can still **wire and test
one at a time**. A button that is not wired yet simply reads "not pressed".

| Step | Wire this | Test |
|---|---|---|
| 1. Movement | Joystick (VRx, VRy, power, GND) | Cursor follows the stick. Let go: cursor stays perfectly still for a minute. |
| 2. Clicks | Left and right buttons | Each press is exactly one click. Hold left + move = drag. |
| 3. Sensitivity | nothing new | Change `sensitivity` to `300`, save, feel it slow down. Change it back. |
| 4. Scroll | Joystick SW pin (or a third button) | Open a long web page. Hold the scroll button, push the stick up/down: page scrolls, cursor stays still. |
| 5. Status | nothing new | Read the serial port (below). A JSON line appears every 5 seconds. |

## Seeing messages from the Pico

The Pico talks to the PC over "serial", which is like a text chat over the USB
cable. With `boot.py` installed there are two chats:

- **Console port**: startup messages and errors. Open it with
  [Thonny](https://thonny.org) (Tools > Options > Interpreter > *CircuitPython
  (generic)*), then look at the Shell panel.
- **Data port**: only the status line, for Singularity.

To peek at the status line, run this on your PC (not on the Pico):

```python
# pip install pyserial
import serial

port = serial.Serial("COM5", timeout=10)  # Linux/Mac: something like "/dev/ttyACM1"
while True:
    print(port.readline().decode().strip())
```

The Pico shows up as two ports; the data port is usually the higher-numbered
one. If nothing prints within 10 seconds, try the other number.

## The Singularity "plug"

This module's side of the deal:

- It lives in its own folder (`pico-mouse/`).
- It reports status as one line of JSON: `{"device": "pico-mouse", "status": "online"}`.
- It works completely on its own. If nothing is listening, it just stays a mouse.

The Pico has no Wi-Fi, so it cannot talk to MQTT itself. Later, a small PC
script (the "bridge", a separate file, not written yet) will read the data
port and publish each line to the MQTT topic `singularity/devices/pico-mouse`.

Note for that bridge: the status line is JSON, so read it with a JSON parser
(`json.loads`), not by comparing text. The spaces and the order of the two
names may differ from the example above, and that is fine for JSON.

## Troubleshooting

| Problem | Likely cause and fix |
|---|---|
| Cursor drifts on its own | Joystick was touched during startup: replug, hands off. Still drifting: raise `dead_zone`. |
| Cursor shoots into a corner | Joystick is powered from 5V or a wire is loose. Check [WIRING.md](WIRING.md). |
| Wrong direction | Use `invert_x` / `invert_y`, or swap the two joystick pins in the config. |
| One press gives two clicks | Raise `debounce_ms`. |
| Light never turns on | An error stopped the program. Open the console port in Thonny and read the message. |
| No `CIRCUITPY` drive | Charge-only USB cable, or CircuitPython is not installed. See [FLASHING.md](FLASHING.md). |
| `ImportError: no module named 'adafruit_hid'` | The library folder is missing from `CIRCUITPY/lib`. See [FLASHING.md](FLASHING.md). |
