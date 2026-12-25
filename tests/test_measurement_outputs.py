"""Run the scripts with a pretend analyzer. No equipment is needed.

    python -m unittest discover -s tests
"""

import contextlib
import io
from pathlib import Path
import runpy
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pyvisa
import skrf as rf


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class PretendAnalyzer:
    """Answers with a different S11 for each measurement, and at each of the five points."""

    def __init__(self):
        self.writes, self.values, self.read = [], [], []

    def write(self, command):
        self.writes.append(command)
        if ":DEFine " in command:
            self.values.append((0.5 + 0.1j * len(self.values)) * np.arange(1, 6))
        if ":FORMat " in command:
            self.format = command.split()[-1]

    def query(self, command):
        if command != "CALCulate:DATA:FDaTa?":
            return "1\n"
        self.read.append(self.format)
        value = self.values[-1]
        numbers = {"MLOGarithmic": 20 * np.log10(abs(value)), "REAL": value.real,
                   "IMAG": value.imag}[self.format]
        return ",".join(f"{number:.6E}" for number in numbers) + "\n"

    def close(self):
        pass


class ScriptTests(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.addCleanup(plt.close, "all")
        self.folder = Path(holder.name)

    def run_script(self, name, *args):
        """Run a script as its own program."""
        with mock.patch.object(sys, "argv", [name, *map(str, args)]), \
                contextlib.redirect_stdout(io.StringIO()):
            runpy.run_path(str(SCRIPTS / name), run_name="__main__")

    def measure(self, answers, *args, show=False):
        """Run measure_s11.py, and return the analyzer and what was opened."""
        analyzer, opened, answers = PretendAnalyzer(), [], iter(answers)
        self.analyzer, options = analyzer, args if show else ("--no-show", *args)

        def manager(*library):
            opened.append(library)
            return SimpleNamespace(list_resources=lambda: ("USB0::pretend",), close=lambda: None,
                                   open_resource=lambda name: opened.append(name) or analyzer)

        with mock.patch.object(pyvisa, "ResourceManager", manager), mock.patch("time.sleep"), \
                mock.patch("builtins.input", lambda prompt="": next(answers)):
            self.run_script("measure_s11.py", "--output-root", self.folder, *options)
        self.assertEqual(list(answers), [])
        return analyzer, opened

    def saved(self):
        return {path.relative_to(self.folder).as_posix()
                for path in self.folder.rglob("*") if path.is_file()}

    def test_both_ports_of_two_antennas(self):
        analyzer, opened = self.measure(["y", "ANT1", "", "", "1", "ANT2", "", "", "0"],
                                        "--visa-library", "visa64.dll")
        self.assertEqual(opened, [("visa64.dll",), "USB0::pretend"])
        self.assertLessEqual({"SENSe:FREQuency:STARt 10000000.0", "SENSe:FREQuency:STOp 2000000000.0",
                              "SOURce:POWer:ALC:MODE HIGH"}, set(analyzer.writes))
        ports = ["ANT1_P1", "ANT1_P2", "ANT2_P1", "ANT2_P2"]
        self.assertEqual(self.saved(), {f"results/touchstone-files/{port}.s1p" for port in ports}
                         | {f"results/s11-plots/S11_{port}.png" for port in ports})
        for port, value in zip(ports, analyzer.values, strict=True):
            network = rf.Network(str(self.folder / "results" / "touchstone-files" / f"{port}.s1p"))
            np.testing.assert_allclose(network.s[:, 0, 0], value)
            np.testing.assert_allclose(network.f[[0, -1]], [10e6, 2e9])

    def test_options_set_the_instrument_and_the_frequencies(self):
        analyzer, opened = self.measure(["y", "ANT1", "", "", "0"], "--resource", "TCPIP0::other",
                                        "--start-hz", 4e8, "--stop-hz", 8e8)
        self.assertEqual(opened, [(), "TCPIP0::other"])
        network = rf.Network(str(self.folder / "results" / "touchstone-files" / "ANT1_P1.s1p"))
        np.testing.assert_allclose(network.f[[0, -1]], [4e8, 8e8])

    def test_the_plot_window_opens_after_all_traces_are_read(self):
        read, traces = [], ["MLOGarithmic", "REAL", "IMAG"]
        with mock.patch.object(plt, "show", lambda: read.append(list(self.analyzer.read))):
            self.measure(["y", "ANT1", "", "", "0"], show=True)
        self.assertEqual(read, [traces, traces * 2])

    def test_the_keysight_library_on_linux_is_used(self):
        library, exists = str(Path("/opt/keysight/iolibs/libktvisa32.so")), Path.exists
        with mock.patch.object(Path, "exists", lambda path, **k: str(path) == library or exists(path, **k)):
            _, opened = self.measure(["y", "ANT1", "", "", "0"])
        self.assertEqual(opened[0], (library,))

    def test_nothing_is_opened_without_a_yes(self):
        _, opened = self.measure(["n"])
        self.assertEqual(opened, [])
        self.assertEqual(self.saved(), set())

    def test_the_s11_plot_is_in_db(self):
        with mock.patch.object(plt, "close"):
            self.measure(["y", "ANT1", "", "", "0"])
        axis = plt.figure(1).axes[0]
        self.assertEqual(axis.get_ylabel(), "S11 magnitude (dB)")
        np.testing.assert_allclose(axis.get_lines()[0].get_ydata(), 20 * np.log10(0.5 * np.arange(1, 6)), rtol=1e-6)

    def test_smith_charts_are_drawn_only_when_asked(self):
        frequency = rf.Frequency(10, 2000, 5, unit="MHz")
        rf.Network(frequency=frequency, s=np.full(5, 0.5), z0=50).write_touchstone(
            "ANT1_P1", dir=str(self.folder))
        for options, expected in (((), {"ANT1_P1.s1p", "S11_ANT1_P1.png"}),
                                  (("--smith-dir", self.folder / "smith"),
                                   {"ANT1_P1.s1p", "S11_ANT1_P1.png", "smith/ANT1_P1.jpg"})):
            with self.subTest(options=options):
                self.run_script("draw_plots.py", self.folder / "ANT1_P1.s1p",
                                "--s11-dir", self.folder, *options)
                self.assertEqual(self.saved(), expected)


if __name__ == "__main__":
    unittest.main()
