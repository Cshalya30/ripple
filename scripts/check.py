"""Run every check at once: python -m scripts.check

Nothing is skipped. The parts do not depend on each other, so they run side by side: the two slowest test classes in one lane, all other
backend tests in another, and the frontend tests and build in a third. Each prints only its result; the full output is in data/checks/.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLOW = ["tests/test_regressions.py::N_DatesCannotPoisonTheForecast", "tests/test_api_input_fuzz.py"]


def main() -> int:
    out = ROOT / "data" / "checks"
    out.mkdir(parents=True, exist_ok=True)
    pytest = [sys.executable, "-m", "pytest", "-q", "--durations=8"]
    npx = shutil.which("npx") or "npx"
    web = ROOT / "frontend"
    lanes = {
        "backend, slow classes": (pytest + ["-n", "3", "--dist", "load", *SLOW], ROOT),
        "backend, the rest": (pytest + ["-n", "4", "--dist", "loadscope", "tests", f"--deselect={SLOW[0]}", f"--ignore={SLOW[1]}"], ROOT),
        "frontend tests": ([npx, "vitest", "run"], web),
        "frontend types": ([npx, "tsc", "-b"], web),
        "brand files": ([sys.executable, "brand/build.py", "--check"], ROOT),
    }
    started = time.time()
    running = {}
    for name, (command, cwd) in lanes.items():
        log = open(out / (name.replace(", ", "-").replace(" ", "-") + ".log"), "w", encoding="utf-8")
        running[name] = (subprocess.Popen(command, cwd=cwd, stdout=log, stderr=subprocess.STDOUT), log)
    failed = False
    for name, (process, log) in running.items():
        code = process.wait()
        log.close()
        lines = [line for line in Path(log.name).read_text(encoding="utf-8", errors="replace").splitlines() if line.strip()]
        tail = next((line for line in reversed(lines) if "passed" in line or "failed" in line or "error" in line), "ok" if code == 0 else "failed")
        print(f"{'PASS' if code == 0 else 'FAIL'}  {name}: {tail.strip()}")
        if code:
            failed = True
            print("\n".join(line for line in lines if line.startswith(("FAILED", "ERROR", "E  ")) or "error TS" in line or "×" in line)[:4000])
    print(f"{time.time() - started:.0f} s")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
