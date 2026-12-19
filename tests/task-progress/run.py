"""Run the plugin suite without reading or writing a developer's live profile."""
import os
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


def main():
    with tempfile.TemporaryDirectory() as home:
        os.environ.pop("CODEX_THREAD_ID", None)
        os.environ.update(HOME=home, CODEX_HOME=home, NO_PROXY="127.0.0.1", no_proxy="127.0.0.1")
        sys.path.insert(0, str(ROOT.parents[1] / "plugins/task-progress"))
        suite = unittest.TestSuite()
        for group in ("unit", "integration", "security"):
            tests = unittest.TestLoader().discover(str(ROOT / group))
            if not tests.countTestCases():
                raise RuntimeError(f"No tests discovered in {group}")
            suite.addTests(tests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
