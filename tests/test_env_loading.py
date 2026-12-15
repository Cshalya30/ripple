"""`.env` is loaded once at startup by core/env.py; real environment variables always win over the file."""
from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from support import client  # noqa: F401  (sets the test environment before the app is imported)

from backend.app.core.env import load_env_file


class EnvFileTests(unittest.TestCase):
    def _write(self, text: str) -> str:
        directory = tempfile.mkdtemp()
        path = Path(directory) / ".env"
        path.write_text(text, encoding="utf-8")
        self.addCleanup(lambda: (path.unlink(), Path(directory).rmdir()))
        return str(path)

    def test_a_real_environment_variable_beats_the_file(self):
        path = self._write("RIPPLE_TEST_A=from-file\nRIPPLE_TEST_B=from-file\n")
        with mock.patch.dict(os.environ, {"RIPPLE_TEST_A": "from-environment"}):
            os.environ.pop("RIPPLE_TEST_B", None)
            self.assertTrue(load_env_file(path))
            self.assertEqual(os.environ["RIPPLE_TEST_A"], "from-environment")
            self.assertEqual(os.environ["RIPPLE_TEST_B"], "from-file")
            os.environ.pop("RIPPLE_TEST_B", None)

    def test_a_missing_file_is_fine(self):
        self.assertFalse(load_env_file(Path(tempfile.gettempdir()) / "definitely-not-here" / ".env"))

    def test_ripple_env_file_points_elsewhere_or_turns_loading_off(self):
        path = self._write("RIPPLE_TEST_C=elsewhere\n")
        with mock.patch.dict(os.environ, {"RIPPLE_ENV_FILE": path}):
            os.environ.pop("RIPPLE_TEST_C", None)
            self.assertTrue(load_env_file())
            self.assertEqual(os.environ["RIPPLE_TEST_C"], "elsewhere")
            os.environ.pop("RIPPLE_TEST_C", None)
        with mock.patch.dict(os.environ, {"RIPPLE_ENV_FILE": ""}):
            self.assertFalse(load_env_file())

    def test_munim_reads_its_settings_from_the_environment_only(self):
        from backend.app.services import munim
        with mock.patch.dict(os.environ, {"RIPPLE_TEST_D": "x"}):
            self.assertEqual(munim._setting("RIPPLE_TEST_D"), "x")
        self.assertEqual(munim._setting("RIPPLE_TEST_UNSET", "fallback"), "fallback")
        self.assertFalse(hasattr(munim, "ENV_FILE"))


if __name__ == "__main__":
    unittest.main()
