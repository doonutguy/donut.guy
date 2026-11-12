# Wiring guide

**Unplug the Pico from USB before changing any wires.**

## The one rule that protects your Pico

Power the joystick from **3V3(OUT), physical pin 36**. Never from VBUS (pin 40)
or VSYS (pin 39).

The joystick's power pin is often labelled `+5V`. Ignore the label. The Pico's
measuring pins can only handle up to 3.3 volts, and feeding them 5 volts can
damage them. The joystick works perfectly on 3.3 volts.

## Where the pins are

The Pico 2 W has exactly the same pin layout as the original Pico.
Hold the Pico with the USB plug at the top. Pin 1 is top-left, the numbers go
down the left side, then back up the right side.

```
                 USB
              +-------+
   GP0   1  --|       |-- 40  VBUS      (5V - do NOT use)
   GP1   2  --|       |-- 39  VSYS      (do NOT use)
   GND   3  --|       |-- 38  GND       <- joystick GND
   GP2   4  --|       |-- 37  3V3_EN
   GP3   5  --|       |-- 36  3V3(OUT)  <- joystick power
   GP4   6  --|       |-- 35  ADC_VREF
   GP5   7  --|       |-- 34  GP28
   GND   8  --|       |-- 33  AGND
   GP6   9  --|       |-- 32  GP27      <- joystick VRy
   GP7  10  --|       |-- 31  GP26      <- joystick VRx
   GP8  11  --|       |-- 30  RUN
   GP9  12  --|       |-- 29  GP22      <- scroll button (joystick SW)
   GND  13  --|       |-- 28  GND
   GP10 14  --|       |-- 27  GP21
   GP11 15  --|       |-- 26  GP20
   GP12 16  --|       |-- 25  GP19
   GP13 17  --|       |-- 24  GP18
   GND  18  --|       |-- 23  GND
   GP14 19  --|       |-- 22  GP17
   GP15 20  --|       |-- 21  GP16
              +-------+
     ^ left button = GP14 (pin 19), right button = GP15 (pin 20),
       both share GND (pin 18)
```

## Joystick (5 wires)

| Joystick pin | Pico pin | Why |
|---|---|---|
| `GND` | GND, pin 38 | Ground |
| `+5V` / `VCC` | **3V3(OUT), pin 36** | Power (3.3V, see the rule above) |
| `VRx` | GP26, pin 31 | Left/right position |
| `VRy` | GP27, pin 32 | Up/down position |
| `SW` | GP22, pin 29 | The "click" when you press the stick down: used as the scroll button |

## Buttons (2 wires each)

A button has two sides. One side goes to a GP pin, the other side goes to GND.
That is all: **no resistors needed**, the Pico has them built in and the code
switches them on.

(Pico 2 W note: its chip, the RP2350, has a known bug with its built-in
"pull-**down**" resistors. This project only uses the built-in "pull-**up**"
resistors, which work fine. If you copy button code from the internet later,
prefer the button-to-GND + `Pull.UP` style used here.)

| Button | One side | Other side |
|---|---|---|
| Left click | GP14, pin 19 | GND, pin 18 |
| Right click | GP15, pin 20 | GND, pin 18 (share it via the breadboard's `-` rail) |

**Four-legged buttons:** the legs are joined in pairs inside, so picking two
legs at random might pick two that are always connected (the PC would see the
button as held down forever). Use two legs that are **diagonally opposite**
and it always works.

## Optional: a separate scroll button

Pressing the stick down while also pushing it up/down works, but it is a bit
fiddly. If you would rather hold a normal button, wire a third button between
**GP22 (pin 29)** and **GND (pin 28)** and leave the joystick's `SW` pin
unconnected. No code or config change needed.

## Using different pins

Change the pin names in `config.json`. Two limits:

- Joystick `VRx`/`VRy` must be on GP26, GP27 or GP28. Those are the only pins
  that can measure "how much" voltage; the rest only know "on" or "off".
- Buttons can go on any free GP pin.

## Check before plugging in

- [ ] Joystick power goes to pin 36 (3V3), not pin 39 or 40
- [ ] Every button has one side on GND
- [ ] No bare wire ends touching each other
