# IR Abstandsmessung

Measuring distance with an IR LED, an IR sensor and an Arduino Nano.

This is lab exercise 06 from AUT (5th year). The IR LED shines at an object, some of the light bounces back into the sensor, and the Nano reads how much came back. A small Python script turns that number into centimeters and draws it live.

## How it works

The closer the object, the more IR light gets reflected, so the raw value goes **up** when you get closer and **down** when you move away.

That curve is far from linear and it depends a lot on the sensor, the object's surface and the light in the room. So instead of a fancy formula, I just calibrate: put the object at a known distance, write down the raw value, repeat. Values in between get interpolated (lookup table).

Room light messes with the sensor too: lamps flicker at 100 Hz because of the 50 Hz mains. So the Nano doesn't send a single reading. It reads A1 as fast as it can for 20 ms (one mains period, about 178 reads) and sends the average, so the flicker cancels out.

One catch: really close to the sensor (about the first 1–1.5 cm) the value stops changing or even "folds back". Those points are useless for measuring.

## What's in here

- `src/main.cpp`: the Nano program. Turns the IR LED on (pin D2) and every 30 ms sends the average of A1 over the last 20 ms over serial (115200 baud).
- `plot_cm.py`: calibrates the sensor and shows the distance as a live plot.
- `regression.py`: compares the ruler distance with the Arduino distance and draws a regression line with R².
- `platformio.ini`: PlatformIO setup for the Nano (ATmega328P, new bootloader).
- `requirements.txt`: Python packages (matplotlib, numpy, pyserial).

## Wiring

- IR LED on **D2**
- IR sensor output on **A1**
- Nano via USB to the computer

## Getting started

### 1. Upload the Nano program

Open the folder in PlatformIO and hit upload, or in the terminal:

```sh
pio run -t upload
```

Close the serial monitor afterwards, only one program can use the port at a time.

### 2. Install the Python stuff

#### Linux / Mac

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

#### Windows

In PowerShell (the default terminal in VS Code and Windows Terminal):

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell says running scripts is disabled on this system, allow it once for your user and activate again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
.venv\Scripts\Activate.ps1
```

Using the old Command Prompt (cmd) instead? Then activate with `.venv\Scripts\activate.bat`.

After that, `python plot_cm.py` and all the other commands below work the same as on Linux and Mac.

The script finds the Nano's port by itself, so there's nothing to configure.

### 3. Calibrate

```sh
python plot_cm.py calibrate
```

Hold the object at a known distance, type that distance in cm and press Enter. The script takes 30 readings and keeps the median. Repeat for as many distances as you like (`4,5` works too). Press Enter on an empty line to finish.

You need at least 2 points. Everything gets saved to `calibration.json`. If the raw values don't keep getting smaller with distance, you get a warning, usually that means some points were too close to the sensor. Drop them and calibrate again.

`calibration.json` isn't in the repo on purpose, it only fits your sensor and your room. Make your own.

### 4. Measure

```sh
python plot_cm.py
```

A window opens and shows the last 10 seconds. The title shows the raw value and the distance. The light blue band is the calibrated range, anything outside of it shows up as "out of range".

## Regression

```sh
python regression.py
```

The measured values are written straight into the script (ruler distance vs. what the Arduino showed). It plots them, fits a line through them and shows R², so you can see how close the measurement gets to the real distance.
