# IR Abstandsmessung

Measure distance with an IR light, an IR sensor and an Arduino Nano.

This is lab exercise 06 from AUT (5th year).

## The idea in short

1. The IR LED shines at an object.
2. Some of the light bounces back into the sensor.
3. The Nano measures how much light came back.
4. A Python script turns that number into cm and draws it live.

## How it works

**Close object = more light comes back = bigger number.**
**Far object = less light comes back = smaller number.**

The number does not change in a straight line with the distance. It also
depends on the sensor, the object and the light in the room. So there is
no simple formula. Instead we **calibrate**:

- Hold the object at a distance you know (for example 5 cm).
- Save the number the sensor shows.
- Do this for a few distances.

Later, for distances in between, the script guesses the cm from the two
closest saved points.

### Why the Nano takes an average

Lamps flicker very fast (100 times per second). You can't see it, but the
sensor can. So the Nano does not send just one reading. It reads the
sensor about 178 times in 20 ms and sends the average. That way the
flicker goes away.

## Files

| File | What it does |
| --- | --- |
| `src/main.cpp` | Program for the Nano. Turns the IR LED on and sends the average reading every 30 ms. |
| `plot_cm.py` | Calibrates the sensor and shows the distance as a live graph. |
| `regression.py` | Compares the real distance (ruler) with the measured distance. |
| `platformio.ini` | Settings so PlatformIO can upload to the Nano. |
| `requirements.txt` | Python packages you need. |
| `lab_report.tex` | Lab report (Protokoll) for exercise 06, in German. |
| `user_manual.tex` | User manual: how to set up and use the measurement, in German. |
| `user_manual.pdf` | The finished user manual, ready to read. |

## Wiring

- IR LED → pin **D2**
- IR sensor output → pin **A1**
- Nano → USB to the computer

## Getting started

### Step 1: Put the program on the Nano

Open the folder in PlatformIO and press **Upload**. Or type this in the
terminal:

```sh
pio run -t upload
```

Then **close the serial monitor**. Only one program can use the Nano at a
time.

### Step 2: Install Python packages

This makes a separate Python folder (`.venv`) just for this project.

**Linux / Mac:**

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell):**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Error "running scripts is disabled"? Run this once, then activate again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
.venv\Scripts\Activate.ps1
```

Using the old Command Prompt (cmd)? Activate with
`.venv\Scripts\activate.bat` instead.

You don't need to pick a port. The script finds the Nano by itself.

### Step 3: Calibrate

```sh
python plot_cm.py calibrate
```

1. Hold the object at a distance you know.
2. Type the distance in cm and press Enter (`4,5` works too).
3. The script takes 30 readings and keeps the middle one.
4. Do this again for more distances.
5. Press Enter on an empty line to stop.

You need **at least 2 points**. They get saved in `calibration.json`.

Getting a warning? It means the numbers don't get smaller as the distance
gets bigger. Most of the time some points were too close to the sensor.
Leave them out and calibrate again.

`calibration.json` is not in the repo on purpose. It only works for your
sensor and your room, so everyone makes their own.

### Step 4: Measure

```sh
python plot_cm.py
```

A window opens and shows the last 10 seconds.

- The title shows the raw number and the distance in cm.
- The light blue area is the range you calibrated.
- Outside of it you see "out of range".

## Regression

```sh
python regression.py
```

The measured values are written right into the script: the ruler distance
and what the Arduino showed. The script draws them, puts a line through
them and shows R². The closer R² is to 1, the better the measurement
matches the real distance.

## Documents (LaTeX)

The lab report and the user manual are written in LaTeX. To turn them
into PDFs, type:

```sh
latexmk -pdf lab_report.tex
latexmk -pdf user_manual.tex
```

LaTeX makes a lot of extra files while it works (`.aux`, `.log`, `.toc`,
...). They are in `.gitignore`, so git ignores them. To delete them, type:

```sh
latexmk -c
```

Red text in square brackets in the report is a placeholder. It still needs
to be filled in.
