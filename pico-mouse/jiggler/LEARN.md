# Learn Python with the Mouse Jiggler

This walks through `code.py` one piece at a time. Keep `code.py` open next to
this file and follow along.

---

## 1. The big picture first

### What the Pico is doing

The Pico is an **actor in a mouse costume**. When you plug it in, it tells the
PC "Hi, I'm a mouse." The PC believes it, because the Pico speaks exactly the
same USB "language" a real mouse does. That's why you don't install anything
on the PC.

### Why jiggling stops sleep

Your PC has a **countdown timer**, like a hallway light with a motion sensor:

- Every time you move the mouse or press a key, the countdown **restarts**.
- If the countdown reaches zero (your 1 or 5 minutes), the PC goes to sleep.

The jiggler is a friend walking past the sensor every 30 seconds. The light
never turns off.

### "The more it jitters, the better"? No.

The motion sensor doesn't care **how much** you move, only **whether** you
moved before the countdown ran out. Walking past once every 30 seconds keeps
the light on just as well as dancing nonstop, and dancing nonstop would make
your cursor impossible to use.

The only rule that matters:

> **`JIGGLE_EVERY_SECONDS` must be smaller than your PC's sleep time.**

30 seconds is smaller than both 1 minute and 5 minutes, so it works either
way. A 1-pixel move is enough, because the PC counts any movement as "someone
is here".

---

## 2. How Python reads a file

Three rules cover almost everything:

1. **Top to bottom.** Python starts at line 1 and goes down, one line at a
   time, like reading a recipe.
2. **`#` means "ignore the rest of this line".** That's a comment, a note for
   humans.
3. **Indentation means "inside".** Lines pushed to the right by 4 spaces
   belong to the line above them that ends in `:`. It works like an outline:

   ```
   Shopping:
       milk
       eggs
   Homework:
       maths
   ```

   "milk" belongs to Shopping because it's pushed in under it. Python uses
   exactly the same idea instead of curly brackets `{ }` (which C uses).

---

## 3. Walking through `code.py`

### Part 1: `import` = fetching toolboxes

```python
import time
import board
import digitalio
import usb_hid
from adafruit_hid.mouse import Mouse
```

Python starts out knowing only basics: numbers, text, maths. Everything else
lives in **modules** (toolboxes). `import` fetches one.

| Toolbox | What's inside | Where it comes from |
|---|---|---|
| `time` | `time.sleep(seconds)` to wait | Built into Python |
| `board` | Names for the Pico's pins and parts (`board.LED`, `board.GP14`...) | Built into CircuitPython, different for every board |
| `digitalio` | Switch pins on/off, read buttons | Built into CircuitPython |
| `usb_hid` | The Pico's ability to act as a mouse/keyboard | Built into CircuitPython |
| `adafruit_hid` | A friendlier way to use `usb_hid` | The library **you** copied into `lib/` |

`import time` gives you the whole box; you then say `time.sleep(...)`, which
means "the `sleep` tool from the `time` box".

`from adafruit_hid.mouse import Mouse` takes **one** tool out of the box, so
you can write `Mouse` instead of `adafruit_hid.mouse.Mouse`.

---

### Part 2: variables = labelled boxes

```python
JIGGLE_EVERY_SECONDS = 30
JIGGLE_DISTANCE = 1
```

A **variable** is a box with a label on it. `=` means **"put this into the
box"**, not "is equal to" like in maths. Later, whenever Python sees
`JIGGLE_EVERY_SECONDS`, it opens the box and uses the `30` inside.

Why not just write `30` directly everywhere? Because if you want to change it,
you change **one** line at the top instead of hunting through the file.

The ALL-CAPITALS name is a Python habit meaning "this is a setting; it doesn't
change while the program runs." Python doesn't enforce it. It's a note to
other humans (and future you).

**Kinds of values** you'll meet in this file:

| Kind | Python name | Examples |
|---|---|---|
| Whole number | `int` | `30`, `1`, `-1`, `0` |
| Decimal number | `float` | `0.1`, `0.2` |
| Yes/No | `bool` | `True`, `False` (capital first letter!) |
| Text | `str` (string) | `"Jiggle number"`, always in quotes |

---

### Part 3a: objects and the dot

```python
led = digitalio.DigitalInOut(board.LED)
led.direction = digitalio.Direction.OUTPUT
```

Read it from the right:

1. `board.LED`: "the LED pin, from the board box".
2. `digitalio.DigitalInOut(...)`: build a pin controller for that pin. The
   brackets `( )` mean "do it now, using what's inside the brackets".
3. `led = ...`: put that controller into a box called `led`.

What we built is an **object**: a thing that holds its own settings and
abilities. A TV remote is a good comparison: it has settings (volume,
channel) and buttons (power, mute). The **dot** means "the thing that
belongs to": `led.direction` is "the led's direction", like "the remote's
volume".

A pin can either **listen** (input, like reading a button) or **talk**
(output, like powering a light). A light needs us to talk to it, so we set
`OUTPUT`.

Later, `led.value = True` turns it on and `led.value = False` turns it off.

---

### Part 3b: functions = recipes

```python
def connect_mouse():
    while True:
        try:
            return Mouse(usb_hid.devices)
        except OSError:
            print("PC not ready yet, trying again in 1 second...")
            time.sleep(1)
```

`def` means **"define"**: write down a recipe and give it a name. Writing a
recipe in a cookbook doesn't cook anything; the food only happens when
someone says "make the pancakes". In Python, you "make" it by writing the name
with brackets: `connect_mouse()`. That's called **calling** the function.

Why bother with functions? Two reasons:

- **Names explain intent.** `mouse = connect_mouse()` reads almost like English.
- **Reuse.** Write the steps once, use them as many times as you like.

**Inside this recipe:**

- `while True:` is a **loop**: repeat the indented lines forever. `True` is
  always true, so it never stops by itself.
- `try:` / `except OSError:` is a **safety net**. Python *tries* the indented
  lines under `try`. If something goes wrong with an error of type `OSError`
  (the PC isn't ready to talk yet), instead of crashing it jumps into
  `except` and runs those lines. It's like trying a door handle: if it's
  locked, you don't give up forever, you wait a second and try again.
- `return` means **"hand this back and leave the recipe right now"**. As soon
  as `Mouse(...)` works, we hand the mouse back. Leaving the function also
  leaves the `while` loop, which is how this "forever" loop actually ends.

```python
def jiggle(mouse):
    mouse.move(x=JIGGLE_DISTANCE)
    time.sleep(0.1)
    mouse.move(x=-JIGGLE_DISTANCE)
```

- `mouse` in the brackets is a **parameter**: an ingredient the recipe needs.
  Whoever calls `jiggle(...)` must hand it a mouse.
- `mouse.move(x=1)` means "the mouse's move ability: move 1 step to the
  right". `x` is left/right, `y` is up/down. Positive x = right.
- `x=...` is a **keyword argument**: you name which value you're giving. You
  could also say `mouse.move(y=5)` to go down, or `mouse.move(x=3, y=-2)`.
- `-JIGGLE_DISTANCE` puts a minus in front: move **left** by the same amount,
  so the cursor ends exactly where it started.
- The `0.1` second wait in between makes sure the PC sees two separate moves.

---

### Part 3c: actually using the recipes

```python
mouse = connect_mouse()
print("Jiggler ready! Jiggling every", JIGGLE_EVERY_SECONDS, "seconds.")
jiggle_count = 0
```

- Line 1: run the `connect_mouse` recipe and put what it **returns** (a
  working mouse) into a box called `mouse`.
- `print(...)` writes text to the console. Commas glue pieces together with a
  space between them, so this prints
  `Jiggler ready! Jiggling every 30 seconds.`
- `jiggle_count = 0` creates a counter starting at zero.

---

### Part 4: the main loop

```python
while True:
    led.value = True
    try:
        jiggle(mouse)
        jiggle_count = jiggle_count + 1
        print("Jiggle number", jiggle_count)
    except OSError:
        print("PC didn't answer this time. Trying again later.")
    time.sleep(0.2)
    led.value = False
    time.sleep(JIGGLE_EVERY_SECONDS)
```

This is the heartbeat of the program. Almost every microcontroller program
ends with a loop like this, because a mouse should never "finish". It just
keeps going until you unplug it.

One trip around the loop:

1. Light on.
2. Try to jiggle. If the PC doesn't answer (asleep, cable wobble), print a
   note instead of crashing.
3. `jiggle_count = jiggle_count + 1`: take what's in the box (say `4`), add
   1, put `5` back in the same box. This looks wrong in maths but makes
   perfect sense as "update the box".
4. Wait 0.2 s so your eye can catch the blink, then light off.
5. Wait 30 seconds.
6. Hit the bottom, jump back to `while True:`, and repeat.

---

## 4. The whole story, as a timeline

What happens from the moment you plug in:

| Time | What happens | Which part of the code |
|---|---|---|
| 0.0 s | Pico powers on, CircuitPython starts, runs `code.py` | (CircuitPython) |
| ~0 s | Toolboxes fetched | Part 1 `import` |
| ~0 s | Settings put into boxes | Part 2 |
| ~0 s | Light controller set up | Part 3a |
| ~1 s | Asks the PC "can I be a mouse?", retries until yes | `connect_mouse()` |
| ~1 s | First jiggle + blink | main loop, trip 1 |
| ~31 s | Second jiggle + blink | main loop, trip 2 |
| ... | ...forever, every ~30 s | |

---

## 5. Seeing the `print` messages

`print()` doesn't show up on the PC's screen. It goes down the USB cable as
**serial** text, like a hidden chat channel between the Pico and the PC. To
read it:

1. Install [Thonny](https://thonny.org).
2. Tools > Options > Interpreter > choose **CircuitPython (generic)**, and pick
   the Pico's port.
3. Look at the **Shell** panel at the bottom.

In that Shell:

- **Ctrl+C** stops the program. You'll see a `>>>` prompt where you can type
  Python one line at a time (try `1 + 1`, or `print("hi")`). This is the
  **REPL** and it's the fastest way to experiment.
- **Ctrl+D** restarts `code.py`.

---

## 6. Python words cheat sheet

| Word / symbol | Means | Example from the code |
|---|---|---|
| `#` | Comment, ignored by Python | `# wait a bit` |
| `import` | Fetch a toolbox | `import time` |
| `from ... import ...` | Fetch one tool from a toolbox | `from adafruit_hid.mouse import Mouse` |
| `=` | Put a value into a box (variable) | `jiggle_count = 0` |
| `.` | "The thing that belongs to" | `led.value`, `time.sleep` |
| `( )` | Do it now (call), with these ingredients | `time.sleep(1)` |
| `def` | Define a function (write a recipe) | `def jiggle(mouse):` |
| `return` | Hand back a result and leave the function | `return Mouse(...)` |
| `while True:` | Repeat forever | main loop |
| `try:` / `except:` | Attempt; if a specific error happens, do this instead | `except OSError:` |
| `True` / `False` | Yes / No | `led.value = True` |
| `:` | "An indented block comes next" | end of `def`, `while`, `try` lines |
| 4 spaces | "This line is inside the block above" | everything in the loop |
| `print()` | Write text to the serial console | `print("Jiggle number", jiggle_count)` |

---

## 7. Experiments (do them in order)

Change one thing, save, watch what happens. The Pico restarts by itself every
time you save. If it breaks, read the error in Thonny's Shell. **Breaking
things on purpose is how you learn what each line does.**

1. **See it.** Set `JIGGLE_DISTANCE = 50`. Now you can see the cursor hop.
2. **Faster.** Set `JIGGLE_EVERY_SECONDS = 3`. Watch the blink speed up.
3. **Up and down.** In `jiggle`, change `x=` to `y=` in both lines.
4. **Draw a square.** Replace the inside of `jiggle` with four moves:
   ```python
   mouse.move(x=50)
   time.sleep(0.2)
   mouse.move(y=50)
   time.sleep(0.2)
   mouse.move(x=-50)
   time.sleep(0.2)
   mouse.move(y=-50)
   ```
5. **Double blink.** In the main loop, turn the light on and off twice, with a
   `time.sleep(0.2)` between each change.
6. **Stop after 10 jiggles.** Add this at the end of the `try` block (same
   indentation as `print`):
   ```python
   if jiggle_count >= 10:
       print("Done!")
       break
   ```
   `if` means "only do the indented lines when this is true". `>=` means
   "greater than or equal to". `break` means "jump out of the loop now".
   (To start again: Ctrl+D in Thonny, or unplug and replug.)
7. **Random direction (harder).** At the top add `import random`. In `jiggle`,
   use `step = random.choice([-1, 1])` and then move `x=step` and `x=-step`.
   `[-1, 1]` is a **list**: one box holding several values in order.

When you're done, put both settings back (`30` and `1`).

---

## 8. Common errors and what they mean

When something goes wrong, Thonny's Shell shows an error. **Read the last
line first**: it says what went wrong, and the line above it says which line
number of `code.py`.

| Error | Plain meaning | Usual fix |
|---|---|---|
| `IndentationError` | The spaces at the start of a line don't line up | Make every line in a block start with the same number of spaces (multiples of 4) |
| `SyntaxError` | Python can't read the sentence | A missing `:` at the end of `def`/`while`/`try`/`if`, or a missing `)` or `"` |
| `NameError: name 'x' is not defined` | You used a box that was never filled | A typo (`Jiggle_count` ≠ `jiggle_count`: capitals matter!), or using it before the line that creates it |
| `ImportError: no module named 'adafruit_hid'` | The library isn't in `CIRCUITPY/lib` | Redo step 2 of [../FLASHING.md](../FLASHING.md) |
| `AttributeError: ... has no attribute 'LED'` | Your CircuitPython file is for a different board | Re-install CircuitPython using the **Pico 2 W** file |
| No error, but the light never blinks | `code.py` isn't running | Check the file is called exactly `code.py` and sits at the top of `CIRCUITPY`, not inside a folder |

---

## 9. What's next

Once all of this makes sense, the joystick mouse in the folder above
(`../code.py`) uses the same ideas plus a few new ones: **reading** pins
(buttons, joystick), `if` / `else` decisions, a **class** (a recipe for making
objects, like the `Button`), and reading settings from a file. Start with
that file's `Button` class. It's the next idea up from this one.
