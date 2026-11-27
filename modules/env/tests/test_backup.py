#!/usr/bin/env python3
"""Unit tests for env/overlay/bin/agy-backup."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

BACKUP_BIN = Path(__file__).resolve().parents[3] / "env" / "overlay" / "bin" / "agy-backup"


def load_backup_module():
    loader = importlib.machinery.SourceFileLoader("agy_backup_mod", str(BACKUP_BIN))
    spec = importlib.util.spec_from_loader("agy_backup_mod", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


class TestAgyBackup(unittest.TestCase):
    def test_save_and_restore_roundtrip(self) -> None:
        mod = load_backup_module()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src_home = tmp_path / "src_home"
            dst_home = tmp_path / "dst_home"
            backup_dir = tmp_path / "backups"
            src_home.mkdir()
            dst_home.mkdir()

            (src_home / ".gemini" / "config").mkdir(parents=True)
            (src_home / ".gemini" / "config" / "AGENTS.md").write_text("# Rules\n", encoding="utf-8")
            (src_home / ".config" / "openrouter").mkdir(parents=True)
            (src_home / ".config" / "openrouter" / "key.txt").write_text("sk-or-test\n", encoding="utf-8")
            (src_home / ".git-credentials").write_text("https://user:tok@github.com\n", encoding="utf-8")

            rc_save = mod.cmd_save(backup_dir, src_home)
            self.assertEqual(rc_save, 0)
            latest = backup_dir / "latest.tar.gz"
            self.assertTrue(latest.is_file())

            rc_restore = mod.cmd_restore(latest, dst_home)
            self.assertEqual(rc_restore, 0)
            self.assertEqual((dst_home / ".gemini" / "config" / "AGENTS.md").read_text(encoding="utf-8"), "# Rules\n")
            self.assertEqual((dst_home / ".config" / "openrouter" / "key.txt").read_text(encoding="utf-8"), "sk-or-test\n")
            mode = os.stat(dst_home / ".git-credentials").st_mode & 0o777
            self.assertEqual(mode, 0o600)


if __name__ == "__main__":
    unittest.main()
