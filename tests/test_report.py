from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

from rtl_regress.report import write_reports
from rtl_regress.result import RegressionResult


class ReportTests(unittest.TestCase):
    def test_writes_json_and_markdown_reports(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            result = RegressionResult(
                name="demo_tb",
                status="PASS",
                compile_returncode=0,
                sim_returncode=0,
                elapsed_seconds=0.1,
                artifact_dir=out / "demo_tb",
                compile_log=out / "demo_tb" / "compile.log",
                simulation_log=out / "demo_tb" / "simulation.log",
                vcd_files=[out / "demo_tb" / "demo_tb.vcd"],
            )

            json_path, md_path = write_reports([result], out)

            payload = json.loads(json_path.read_text(encoding="utf-8"))
            markdown = md_path.read_text(encoding="utf-8")

        self.assertEqual(payload[0]["name"], "demo_tb")
        self.assertIn("| demo_tb | PASS |", markdown)


if __name__ == "__main__":
    unittest.main()

