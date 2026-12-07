# Handoff: Pico Mouse project (from another Claude session)

This is a summary of an earlier Claude Code session so you know what has
already been built. It's information, not instructions.

## About the user

- Beginner learning Python (C later). Wants simple explanations with
  analogies ("explain like I'm 10"), honest/direct answers, heavily
  commented code.
- Building **Singularity**: their hub app (Python FastAPI core + MQTT +
  phone/PC dashboard). Every module has its own folder, the same status
  format, and registers with the core. Pico Mouse is the first module.

## Hardware (confirmed)

- **Raspberry Pi Pico 2 W** (RP2350 chip, has Wi-Fi + Bluetooth).
  The original brief said a plain Pico RP2040; the user later confirmed it's
  the Pico 2 W, and everything was switched to it.
- Port is **Micro-USB**. Advised: don't solder on a USB-C port (no speed gain;
  the board lacks the CC resistors USB-C needs). Use a USB-C (or USB-A) to
  Micro-USB **data** cable; charge-only cables won't work.
- Software: **CircuitPython + adafruit_hid** (Pico shows up as a real USB
  mouse, no PC driver). CircuitPython download:
  https://circuitpython.org/board/raspberry_pi_pico2_w/ — the BOOTSEL drive is
  named `RP2350`.

## What was built (folder `pico-mouse/`, repo doonutguy/donut.guy)

Branch `claude/pico-mouse-usb-8qf6l1`, 2 commits. **Not pushed to GitHub**:
the push was refused (Claude GitHub App lacks write access). The user was
sent all the files as downloads instead.

### Step 0, current focus: `pico-mouse/jiggler/`
The user's immediate goal: plug the Pico in, it acts as a mouse and nudges the
cursor so the PC never sleeps (their sleep timer is 1 or 5 min), while
learning Python.
- `jiggler/code.py`: moves the cursor 1 px right and back every 30 s, blinks
  the LED, retries until the PC accepts the mouse, never crashes on a USB
  error. Settings at the top: `JIGGLE_EVERY_SECONDS = 30`,
  `JIGGLE_DISTANCE = 1` (set to 50 to see it move). Commented on almost every
  line.
- `jiggler/LEARN.md`: line-by-line Python lesson (imports, variables, objects
  and the dot, functions, while loops, try/except, Python word cheat sheet,
  7 experiments, common errors, using Thonny's Shell/REPL).
- `jiggler/README.md`: install and test steps.
- Corrected misconception: jiggling *more* doesn't help; it only has to move
  before the sleep timer runs out. It can't wake an already-sleeping PC.

### Full joystick mouse (next step after the jiggler)
- `code.py`: joystick moves the cursor (start-up centre calibration, dead
  zone, squared speed curve, sub-pixel accumulation), debounced left/right
  click (press/release, so dragging works), scroll mode (hold scroll button +
  stick up/down), status JSON `{"device": "pico-mouse", "status": "online"}`
  every N seconds over USB serial. Bad or missing config falls back to
  defaults.
- `config.json`: pins and tuning. Defaults: joystick X/Y GP26/GP27, left
  GP14, right GP15, scroll GP22 (the joystick's SW press), sensitivity 900
  px/s, scroll_speed 12, dead_zone 0.12, debounce_ms 20, status_interval_s 5.
- `boot.py` (optional): enables a second USB serial "data" port just for the
  status JSON. Without it, status goes to the console port.
- `WIRING.md`: joystick power from **3V3 (pin 36), never 5V**; buttons
  between pin and GND using internal pull-ups (avoids the RP2350 pull-down
  erratum).
- `FLASHING.md`, `README.md`: install, settings table, test-each-step
  checklist, troubleshooting.

Testing so far: only simulated on a PC with fake hardware (all checks
passed). **Not yet run on the real Pico.**

## Ideas discussed for later (nothing built)

1. **Phone → Pico 2 W over Wi-Fi → USB clicks on the PC.** The Pico subscribes
   to MQTT (e.g. `singularity/devices/pico-mouse/cmd`) and turns JSON commands
   into clicks/keys. Must have a password/token, stay local-network only, and
   use an allow-list of actions (it's effectively remote control of the PC).
2. **Singularity bridge**: a PC script reads the Pico's serial status JSON and
   publishes to `singularity/devices/pico-mouse`. The mouse must work without
   it. Parse with `json.loads`, don't compare strings.
3. **Real-mouse "translator"** (recommended ambitious route): plug a normal
   wired mouse into the Pico via PIO-USB host (CircuitPython `usb_host`, a
   USB-A socket on 2 GPIOs + 5V + GND), and the Pico passes input to the PC
   with added features (macros, remaps, DPI switching, gestures, built-in
   jiggler). Unverified: whether `usb_host` and the Pico 2 W's Wi-Fi coexist
   (both use PIO). Caveat: input-modifying devices can be flagged by
   competitive-game anti-cheat.
4. Custom mouse with a PMW3360 sensor over SPI (proven by Ploopy, RP2040 +
   QMK): a hard, mostly mechanical stretch goal, probably in C. Gutting an
   existing mouse was advised against.

Suggested order: jiggler → joystick mouse → translator mouse → custom sensor
mouse.
