import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["toolbar"] = "None"

# Abstand mit Lineal gemessen (cm)
dist_real = np.array(
    [
        0.0,
        0.5,
        1.0,
        1.5,
        2.0,
        2.5,
        3.0,
        3.5,
        4.0,
        4.5,
        5.0,
        5.5,
        6.0,
        6.5,
        7.0,
        7.5,
        8.0,
        8.5,
        9.0,
        9.5,
        10.0,
        10.5,
        11.0,
        11.5,
        12.0,
        13.0,
        13.5,
        14.0,
        14.5,
        15.0,
        15.5,
        16.0,
        16.5,
        17.0,
        17.5,
        18,
    ]
)

# Abstand vom Arduino/Sensor (cm)
dist_arduino = np.array(
    [
        0.0,
        0.3,
        1.0,
        1.5,
        2.0,
        2.5,
        3.0,
        3.5,
        4.0,
        4.5,
        5.0,
        5.5,
        6.0,
        6.6,
        7.1,
        7.6,
        8.1,
        8.7,
        9.0,
        9.4,
        10.0,
        10.6,
        11.0,
        11.3,
        11.9,
        12.3,
        13.0,
        13.3,
        13.7,
        14.3,
        14.7,
        15.4,
        15.7,
        16.1,
        16.7,
        17.6,
    ]
)

# Die Formeln und Berechnungnen fuer R^2 und die RegressionsKurve wurden von KI gegeben
slope, intercept = np.polyfit(dist_arduino, dist_real, 1)
real_fit = slope * dist_arduino + intercept
r_squared = 1 - np.sum((dist_real - real_fit) ** 2) / np.sum(
    (dist_real - dist_real.mean()) ** 2
)

# Abstand vom Arduino nach Kalibrierung (cm): dK = slope * dS + intercept
dist_calibrated = slope * dist_arduino + intercept

minimum = min(dist_real.min(), dist_arduino.min(), dist_calibrated.min())
maximum = max(dist_real.max(), dist_arduino.max(), dist_calibrated.max())

regression_y = slope * np.array([minimum, maximum]) + intercept
plt.plot(
    [minimum, maximum],
    regression_y,
    "--",
    color="gray",
    label=f"Regressionsgerade: dR = {slope:.4f}dS {intercept:+.4f}",
)

# ideale Gerade: kalibrierte Werte sollten genau hier liegen
plt.plot(
    [minimum, maximum],
    [minimum, maximum],
    ":",
    color="darkgray",
    label="Ideal: kalibriert = Lineal",
)

plt.scatter(dist_arduino, dist_real, s=10, color="royalblue", label="Messwerte")
if dist_calibrated.size:
    plt.scatter(
        dist_calibrated, dist_real, s=10, color="red", label="Messwerte-Kalibriert"
    )
plt.title("Arduino-Messung und Referenzabstand")
plt.xlabel("Arduino-Abstand dS (cm)")
plt.ylabel("Lineal-Abstand dR (cm)")
plt.xlim(0, maximum * 1.1)
plt.ylim(0, maximum * 1.1)
plt.gca().set_aspect("equal", adjustable="box")
plt.grid(True)
plt.text(0.04, 0.96, f"$R^2 = {r_squared:.4f}$", transform=plt.gca().transAxes)
plt.legend()
plt.tight_layout()  # idk if I'll leave this in
plt.show()
