import json, time, serial, sys
import numpy as np
from pathlib import Path
from serial.tools import list_ports

CALIBRATION_FILE = Path(__file__).with_name("calibration.json")
WINDOW_S = 10  # seconds shown in the live plot


def open_port(baud: int = 115200) -> serial.Serial:
    """Read what port the Nano is connected to."""
    ports = list_ports.comports()  # works on mac, linux and windows
    if not ports:
        raise SystemExit("Kein serielles Gerät gefunden, ist das Board angesteckt?")
    usb = [p for p in ports if p.vid is not None]  # only real USB devices
    if not usb:
        raise SystemExit("Kein serielles USB-Gerät gefunden, ist der Nano angesteckt?")
    device = usb[0].device

    print(f"Verwende {device}")
    arduino = serial.Serial(device, baud, timeout=1)
    time.sleep(2)  # arduino resets when the port opens
    arduino.reset_input_buffer()
    return arduino  # ret port where the nano is


def read_analog_value(arduino: serial.Serial) -> float:
    """Read the analog value the Arduino reads."""
    while True:
        try:
            return float(arduino.readline().decode(errors="ignore").strip())
        except ValueError:
            # basically js ignore the error
            continue


def load_calibration() -> tuple[np.ndarray, np.ndarray]:
    """Load the Calibration - only done ONCE on startup."""
    if not CALIBRATION_FILE.exists():
        raise SystemExit("Noch keine calibration.json - zuerst ausführen:  python3 plot_cm.py calibrate")
    # now we got the dicts from the calibration file
    points = json.loads(CALIBRATION_FILE.read_text())
    # sort ts from lowest to highest
    points = sorted(points, key=lambda p: p["raw"])
    raw = np.array([p["raw"] for p in points])
    cm = np.array([p["cm"] for p in points])
    return raw, cm


def analog_to_cm(analog_value: float, raw: np.ndarray, cm: np.ndarray) -> float:
    """Via lookup-table get values from the calibrated range.
    If the values aren't exactly calibrated, such as a in-between value, it's assumed.
    """
    if analog_value < raw[0] or analog_value > raw[-1]:
        return np.nan
    return float(np.interp(analog_value, raw, cm))


def calibrate():
    """Function used to calibrate/re-calibrate the sensor.
    This is needed because this experiment is highly sensor- and environment-dependent.
    """
    arduino = open_port()
    points = []
    while True:
        text = input("Abstand [cm]: ").strip()
        if text == "":
            break
        # So that also ',' is allowed instead of '.' --> 4,5 = 4.5
        text = text.replace(",", ".")
        try:
            distance = float(text)
        except ValueError:
            print(" keine Zahl")
            continue

        arduino.reset_input_buffer()  # throw away old values
        values = [read_analog_value(arduino) for _ in range(30)]
        raw = float(np.median(values))
        print(f"  raw = {raw:.0f}")
        points.append({"cm": distance, "raw": raw})

    if len(points) < 2:
        raise SystemExit("Mindestens 2 Punkte nötig, nichts gespeichert.")
    points = sorted(points, key=lambda p: p["cm"])
    # further away -> less reflected light -> raw must get smaller every step
    raws = [p["raw"] for p in points]
    if any(far >= near for near, far in zip(raws, raws[1:])):
        print("WARNUNG: Die Rohwerte sinken nicht streng mit zunehmendem Abstand.")
        print("Punkte zu nah am Sensor liefern wahrscheinlich wieder kleinere Werte - diese weglassen und neu kalibrieren.")
    CALIBRATION_FILE.write_text(json.dumps(points, indent=2))
    print(f"{len(points)} Punkte gespeichert")


def live():
    """Print the distance live using matplotlib."""

    from collections import deque
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation
    from matplotlib.ticker import MultipleLocator

    raw, cm = load_calibration()
    arduino = open_port()
    t0 = time.time()
    t_since_t0, centimeters = deque(), deque()
    plt.rcParams["toolbar"] = "None" # hide that ugly-ahh toolbar
    window, plt_area = plt.subplots()
    # same as: line = plt_area.plot(...)[0]
    (line,) = plt_area.plot(
        [], [], lw=2, color="#2a6fdb"
    )  # draw just one line, change it when needed
    # the extras for the plot area, label x,y - axis
    plt_area.set_xlabel("time [s]")
    plt_area.set_ylabel("distance [cm]")
    plt_area.set_ylim(0, cm.max() * 1.15)
    plt_area.yaxis.set_major_locator(MultipleLocator(1))  # a y-tick every 1 cm
    plt_area.axhspan(
        cm.min(), cm.max(), color="#2a6fdb", alpha=0.06, label="calibrated range"
    )
    plt_area.grid(alpha=0.3)
    plt_area.legend(loc="upper right")
    title = plt_area.set_title("")  # filled with the live value in update()

    buf = b""  # bytes that already arrived but aren't a full line yet

    def update(frame):
        """This function updates the line, re-draws it multiple times."""
        nonlocal buf  # we assign buf new below, so python needs this

        # take EVERYTHING that is waiting right now, never wait for more
        buf = buf + arduino.read(arduino.in_waiting)
        lines = buf.split(b"\n")
        # the last piece can be half a line (e.g. b"53") -> keep it for next frame
        buf = lines.pop()

        now = time.time() - t0
        value = None
        distance = np.nan
        for text in lines:
            try:
                value = float(text.decode(errors="ignore").strip())
            except ValueError:
                continue  # broken line, skip it
            distance = analog_to_cm(value, raw, cm)
            t_since_t0.append(now)
            centimeters.append(distance)

        if value is None:
            return line, title  # nothing new this frame

        while t_since_t0 and t_since_t0[0] < now - WINDOW_S:
            t_since_t0.popleft()
            centimeters.popleft()  # remove the most-left element
        line.set_data(t_since_t0, centimeters)  # update line to new value
        plt_area.set_xlim(
            max(0, now - WINDOW_S), max(WINDOW_S, now)
        )  # update the plot_area to show the right time
        if np.isnan(distance):
            title.set_text(f"raw {value:4.0f}  ->  out of range")
        else:
            title.set_text(f"raw {value:4.0f}  ->  {distance:5.1f} cm")
        return line, title

    anim = FuncAnimation(window, update, interval=30, cache_frame_data=False)
    plt.tight_layout()  # so it gets auto-adjusted to look "cleaner"
    plt.show()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "calibrate":
        calibrate()
    else:
        live()
