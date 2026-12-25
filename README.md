# CHIME antenna tests

S11 measurements of CHIME antennas, made at West Virginia University from 2021 to 2024, with the procedure and the scripts that take them.
S11 shows how much of a signal an antenna reflects at each frequency.

## Results

There are 553 measurements, and each covers 10 MHz to 2 GHz. Of these, 545 are of 252 numbered antennas, each with both ports measured. The other eight are tests with covered antennas: `Covered_1` to `Covered_4`, also with both ports. In 2021 they were compared with `ANT1351H` (not covered) and `ANT1351H_Covered`.
Names with `Retest`, `(2)` or `H2`, and names without the `H` after the number, are measurements of their own.

| Folder | What it holds |
| --- | --- |
| [results/touchstone-files](results/touchstone-files/) | The measurements: one `.s1p` file for each port, such as `ANT1342H_P1.s1p` for port 1 of antenna 1342H |
| [results/s11-plots](results/s11-plots/) | Plots of S11 in dB, for some of them |

Before you use the measurements:

- Ten files show almost total reflection at every frequency, as if no antenna was connected: `ANT1446H_P1`, `ANT1459H_P1`, `ANT1470H_P1`, `ANT1533H2_P1`, and both ports of `ANT1477H`, `ANT1504H` and `ANT1534H`. All of these antennas except 1446H and 1459H also have a normal measurement under a similar name.
- `ANT1576H_P1` is almost the same as `ANT1575H_P2`, so it may be the same port measured twice.
- In May 2024, new measurements replaced the ones of 1342H, 1470H, 1476H, 1477H and 1525H. The earlier ones are [in the history of this repository](https://github.com/WVURAIL/chime-antenna-tests/tree/94a4d410e7954f446a88e26a6158ffd488022042/Results/Touchstone_Files).
- The file for port 2 of ANT1481H was already damaged when it was uploaded in December 2022, so only its S11 plot is here. `ANT1481_P2` is another measurement.
- The 13 plots `S11_L1_...` and `S11_L2_...` compare covered and uncovered antennas. Their measurements were never uploaded, so only the plots are here.
- Many of the older plots say dBm on the axis. The values are in dB.

To read a measurement in Python:

```python
import skrf
antenna = skrf.Network("results/touchstone-files/ANT1342H_P1.s1p")
antenna.plot_s_db()
```

## Scripts

| Script | What it does |
| --- | --- |
| [scripts/measure_s11.py](scripts/measure_s11.py) | Measures S11 of both ports of an antenna and saves the measurements and S11 plots in `results` |
| [scripts/compare_measurements.py](scripts/compare_measurements.py) | Plots any number of measurements together |
| [scripts/draw_plots.py](scripts/draw_plots.py) | Draws the S11 plot of a measurement again. With `--smith-dir`, it also draws a Smith chart |
| [scripts/check_results.py](scripts/check_results.py) | Finds damaged, incomplete and duplicate files in `results` |

`python <script> --help` lists the options of the first three. To measure an amplifier, or for other scripts for bench instruments, see [rf-bench-scripts](https://github.com/WVURAIL/rf-bench-scripts).

Install Python 3.12 or newer, the packages, and a VISA library for the analyzer, such as [Keysight IO Libraries](https://www.keysight.com/us/en/lib/software-detail/computer-software/io-libraries-suite-downloads-2175637.html):

```sh
python -m pip install -r requirements.txt
```

For example, to draw both plots of one measurement in a new folder called `charts`:

```sh
python scripts/draw_plots.py results/touchstone-files/ANT1342H_P1.s1p --s11-dir charts --smith-dir charts
```

Pranav Sanghavi and Joseph Shepard wrote the first version of `measure_s11.py` in 2021. Kholoud Khairy and Kevin Bandura also worked on it.

## Measure an antenna

This procedure is by Kholoud Khairy, 2022.

### 1. Calibrate the analyzer

You can do this indoors, before you take the equipment outside. You need:

- a Keysight FieldFox N9923A network analyzer
- two coaxial cables of equal length (3 ft, silver and clear), for ports 1 and 2
- a double-sided coaxial connector
- a 50 ohm dummy load

Set the start frequency to 100 MHz and the stop frequency to 1 GHz.
Press **CAL**, then **Mechanical Cal ECal**, choose the **QUICK** calibration for S11 only, and follow the steps on the screen. Connect the dummy load when it asks for a load.

### 2. Set up outside

Keep the reflector level with the sky, away from sources of interference.
At WVU, the usual place is the grassy area between the AERB and the PRT.
Attach the antenna with the 1/2 screws.

### 3. Run the script

From this folder:

```sh
python scripts/measure_s11.py
```

Follow the instructions on the screen. The serial number is on the antenna's label.
Always connect the dummy load to the port that you are not measuring.
A plot opens after each port. Close it to go on.

The script measures 10 MHz to 2 GHz, like all the measurements here. The calibration above covers 100 MHz to 1 GHz of it.

### 4. Share the results

First, check the new files:

```sh
python scripts/check_results.py
```

Then add them to this repository, and share all of them in Microsoft Teams.
