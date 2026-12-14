"""ASVS scanner: reports never copy a secret, exclusions are relative to the scanned root.
Also: PowerShell scripts with non-ASCII text carry a BOM (Windows PowerShell 5.1 reads them as ANSI otherwise)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2]
SCANNER = SKILLS / "sdlc-asvs-auditor" / "scripts" / "asvs_scanner.py"
SECRET = "Zx9SuperSecretValue1234"


def scan(root, *options):
    return subprocess.run([sys.executable, str(SCANNER), "--level", "1", "--root", str(root), *options],
                          capture_output=True, text=True, encoding="utf-8")


def test_found_secret_is_not_copied_into_reports(tmp_path):
    (tmp_path / "a.py").write_text(f'password = "{SECRET}"\napi_key = "{SECRET}"; eval(x)\n', encoding="utf-8")
    for options in ((), ("--json",)):
        r = scan(tmp_path, *options)
        assert r.returncode == 1 and SECRET not in r.stdout + r.stderr, r.stdout
    assert [f["line"] for f in json.loads(r.stdout)["findings"] if f["pattern_id"] == "ASVS-1.1"] == [1]


def test_parent_folder_named_build_does_not_disable_the_scan(tmp_path):
    project = tmp_path / "build" / "project"
    (project / "node_modules").mkdir(parents=True)
    (project / "a.py").write_text("eval(x)\n", encoding="utf-8")
    (project / "node_modules" / "b.js").write_text("eval(x)\n", encoding="utf-8")
    r = scan(project, "--json")
    assert r.returncode == 1 and json.loads(r.stdout)["files_scanned"] == 1, r.stdout


def test_non_ascii_powershell_scripts_have_a_bom():
    scripts = list(SKILLS.glob("sdlc*/scripts/*.ps1"))
    assert scripts
    missing = [p.name for p in scripts if not p.read_bytes().isascii() and not p.read_bytes().startswith(b"\xef\xbb\xbf")]
    assert not missing
