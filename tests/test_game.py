"""Galactic Trader: recompiler checks and scripted runs of the real game, without a window."""
import unittest

from centris.testing import Harness, M68kRecompilerChecks, read_window_dump

H = Harness(__file__)


class RecompilerTest(M68kRecompilerChecks, unittest.TestCase):
    """The recompiler's reading of the original 68000 code."""

    H = H


class GameTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        H.build()

    def play(self, name, lines, data_dir=None):
        """Run the script lines in a fresh data folder and check that the game ends normally."""
        data = data_dir or H.fresh_dir(name + "_data")
        r = H.run_script(name + ".script", [*lines, "quit"], data_dir=data, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr[-3000:])
        return data

    def windows(self, path):
        return [w["title"] for w in read_window_dump(path, kind="mac") if w["visible"] == "1"]

    def test_trading_rounds(self):
        """Buy, fly to a second planet, sell, fly to a third and buy again."""
        dumps = [H.out(f"round{i}.txt") for i in range(4)]
        self.play("rounds", [
            "wait 300", "cmd n", "wait 900",
            "cmd b", "wait 60", f"dumpwindows {dumps[0]}", "type 2", "wait 30", "key return", "wait 200",
            "click 72 178", "wait 200", "cmd e", "wait 900", f"dumpwindows {dumps[1]}",
            "menu 5 2", "wait 100", f"dumpwindows {dumps[2]}", "type 2", "wait 30", "key return", "wait 200",
            "click 72 214", "wait 100", "cmd e", "wait 900",
            "cmd b", "wait 60", "type 1", "key return", "wait 200", f"dumpwindows {dumps[3]}",
        ])
        self.assertIn("Commodity Prices on Galactica", self.windows(dumps[0]))
        self.assertIn("Buy Commodities", self.windows(dumps[0]))
        self.assertIn("Commodity Prices on Zoe", self.windows(dumps[1]))
        # selling is only offered with cargo aboard, so this also shows that the purchase counted
        self.assertIn("Sell Commodities", self.windows(dumps[2]))
        self.assertIn("Commodity Prices on Moonsweep", self.windows(dumps[3]))
        self.assertNotIn("Buy Commodities", self.windows(dumps[3]))


if __name__ == "__main__":
    unittest.main()
