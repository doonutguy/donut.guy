# Flashing steps

"Flashing" means installing the Pico's operating system. You do it once.
After that, changing your code is just saving a file onto a USB drive.

## 1. Install CircuitPython (once)

1. Go to <https://circuitpython.org/board/raspberry_pi_pico2_w/> and download
   the latest **stable** `.uf2` file.
   Make sure the page says **Raspberry Pi Pico 2 W**. Not "Pico", not "Pico W",
   not "Pico 2". The wrong file will not start.
2. Hold down the white **BOOTSEL** button on the Pico. While holding it, plug
   the USB cable into your PC. Then let go.
3. A drive called **`RP2350`** appears, like a USB stick. (Older Picos call it
   `RPI-RP2`. Same thing.)
4. Drag the `.uf2` file onto that drive.
5. The drive disappears and a new one called **`CIRCUITPY`** appears. Done.

No `RP2350` drive? Nine times out of ten the cable is charge-only. Use a
Micro-USB cable labelled "data" or "sync".

## 2. Install the mouse library (once)

`code.py` needs a helper library called `adafruit_hid`.

1. Go to <https://circuitpython.org/libraries> and download the bundle whose
   number matches your CircuitPython version (the version is written in
   `boot_out.txt` on the `CIRCUITPY` drive).
2. Unzip it.
3. Inside the unzipped `lib` folder, find the folder **`adafruit_hid`**.
4. Copy that whole folder into the **`lib`** folder on `CIRCUITPY`.

## 3. Copy the Pico Mouse files

Copy these three files from this folder onto the top level of `CIRCUITPY`
(replace the `code.py` that is already there):

- `boot.py`
- `code.py`
- `config.json`

The drive should now look like this:

```
CIRCUITPY/
├── boot.py
├── code.py
├── config.json
└── lib/
    └── adafruit_hid/
```

## 4. Restart properly

Unplug the Pico and plug it back in. `boot.py` only runs at power-up, so this
replug is needed the first time.

**Do not touch the joystick while plugging in.** When the light on the Pico
turns on, the mouse is ready.

## Changing things later

- **Settings:** edit `config.json` on the drive and save. The Pico restarts by
  itself.
- **Code:** edit `code.py` on the drive and save. Same thing.
- **`boot.py`:** save, then unplug and replug.

Keep the copies in this folder as your master copies, and copy them to the
Pico. If the Pico's drive ever gets wiped, you lose nothing.

## If something goes wrong

| Problem | Fix |
|---|---|
| `CIRCUITPY` is read-only or acting strange | On Windows, always "Eject" the drive before unplugging. |
| `CIRCUITPY` drive is broken or files are garbled | Start fresh: in Thonny's Shell press Ctrl+C, then type `import storage` Enter, `storage.erase_filesystem()` Enter. This **erases everything on `CIRCUITPY`** (CircuitPython itself stays). Then redo steps 2 and 3. |
| Pico seems stuck, nothing helps | Hold BOOTSEL, plug in, and drag the CircuitPython `.uf2` onto `RP2350` again (step 1). |
| The light never turns on | The program hit an error. Open Thonny, choose the *CircuitPython (generic)* interpreter, and read the message in the Shell. |
