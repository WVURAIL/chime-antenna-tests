# CHIME antenna tests

S11 measurements of CHIME antennas, made at West Virginia University from 2021 to 2024, with the procedure and the scripts that take them.
S11 shows how much of a signal an antenna reflects at each frequency.

## Results

There are 558 measurements, and each covers 10 MHz to 2 GHz. Of these, 547 are of 253 numbered antennas, each with both ports measured. The other 11 are tests with covered antennas and in the lab.

| Folder | What it holds |
| --- | --- |
| [Results/Touchstone_Files](Results/Touchstone_Files/) | The measurements: one `.s1p` file for each port, such as `ANT1342H_P1.s1p` for port 1 of antenna 1342H |
| [Results/S11_Plots](Results/S11_Plots/) | Plots of S11 in dB, for some of them |
| [Results/Smith_Charts](Results/Smith_Charts/) | Smith charts, for some of them |
| [Results/Test_Artifacts](Results/Test_Artifacts/), [Results/Corrupt_Artifacts](Results/Corrupt_Artifacts/) | Files that are not antenna measurements: a practice run, and two files that were already damaged |

[MANIFEST.csv](MANIFEST.csv) lists every file with its antenna, port, checksum and history.
Many of the older plots say dBm on the axis. The values are in dB.

To read a measurement in Python:

```python
import skrf
antenna = skrf.Network("Results/Touchstone_Files/ANT1342H_P1.s1p")
antenna.plot_s_db()
```

## Scripts

| Script | What it does |
| --- | --- |
| [scripts/Measure_S11.py](scripts/Measure_S11.py) | Measures S11 of both ports of an antenna and saves the files and plots in `Results` |
| [scripts/Measure_S.py](scripts/Measure_S.py) | Measures all four S-parameters of an amplifier |
| [scripts/graph_Multi_Networks.py](scripts/graph_Multi_Networks.py) | Plots any number of measurements together |
| [tools](tools/) | Redraw plots from the measurements, list every file, and check the archive |

`python <script> --help` lists the options. For other bench scripts, see [rf-bench-scripts](https://github.com/WVURAIL/rf-bench-scripts).

Install Python 3.12 or newer, the packages, and a VISA library for the analyzer, such as [Keysight IO Libraries](https://www.keysight.com/us/en/lib/software-detail/computer-software/io-libraries-suite-downloads-2175637.html):

```sh
python -m pip install -r requirements.txt
```

## Measure an antenna

This procedure is by Kholoud Khairy, 2022.

### 1. Calibrate the analyzer

You can do this indoors, before you take the equipment outside. You need:

- a Keysight FieldFox N9923A network analyzer
- two coaxial cables of equal length (3 ft, silver and clear), for ports 1 and 2
- a double-sided coaxial connector
- a 50 ohm dummy load

Set the start frequency to 100 MHz and the stop frequency to 1 GHz.
Press **CAL**, choose the **QUICK** calibration for S11 only, and follow the steps on the screen. Connect the dummy load when it asks for a load.

### 2. Set up outside

Keep the reflector level with the sky, away from sources of interference.
At WVU, the usual place is the grassy area between the AERB and the PRT.
Attach the antenna with the 1/2 screws.

### 3. Run the script

From this folder:

```sh
python scripts/Measure_S11.py
```

Follow the instructions on the screen. The serial number is on the antenna's label.
Always connect the dummy load to the port that you are not measuring.

The script measures 10 MHz to 2 GHz. To stay in the calibrated range, add `--start-hz 100e6 --stop-hz 1e9`.

### 4. Share the results

Add the new files to this repository, and share all of them in Microsoft Teams. First, update the list of files and check the archive:

```sh
python tools/build_manifest.py
python tools/validate_archive.py
```
