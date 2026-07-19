from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from rtl_regress.config import load_config


class ConfigTests(unittest.TestCase):
    def test_loads_defaults_when_config_is_missing(self):
        with TemporaryDirectory() as tmp:
            config = load_config(Path(tmp) / "missing.toml")

        self.assertEqual(config.project.name, "rtl-regression")
        self.assertEqual(config.paths.output, Path("build/regression"))

    def test_loads_project_name(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "rtl_regress.toml"
            path.write_text('[project]\nname = "demo"\n', encoding="utf-8")

            config = load_config(path)

        self.assertEqual(config.project.name, "demo")


if __name__ == "__main__":
    unittest.main()

