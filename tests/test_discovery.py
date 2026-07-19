from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from rtl_regress.config import load_config
from rtl_regress.discovery import discover_rtl_sources, discover_testbenches


class DiscoveryTests(unittest.TestCase):
    def test_discovers_sources_and_testbenches(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "rtl").mkdir()
            (root / "tb").mkdir()
            (root / "rtl" / "alu.v").write_text("module alu; endmodule\n", encoding="utf-8")
            (root / "tb" / "alu_tb.v").write_text("module alu_tb; endmodule\n", encoding="utf-8")
            (root / "tb" / "helper.v").write_text("module helper; endmodule\n", encoding="utf-8")
            config = load_config(root / "missing.toml")

            sources = discover_rtl_sources(config)
            testbenches = discover_testbenches(config)

        self.assertEqual([path.name for path in sources], ["alu.v"])
        self.assertEqual([testbench.name for testbench in testbenches], ["alu_tb"])


if __name__ == "__main__":
    unittest.main()

