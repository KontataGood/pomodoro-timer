"""Measure launch-to-event-loop readiness in isolated fresh processes."""
import argparse
import json
import os
from pathlib import Path
from statistics import median
import subprocess
import sys
import tempfile
from time import perf_counter, sleep


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, help="Optional packaged executable")
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--offscreen", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.repeats <= 20:
        parser.error("Choose 1 to 20 repeats")
    root = Path(__file__).resolve().parents[1]
    command = [str(args.exe.resolve())] if args.exe else [sys.executable, str(root / "main.py")]
    if args.exe and not args.exe.is_file():
        parser.error("Executable does not exist")
    samples, internal = [], []
    for index in range(args.repeats):
        with tempfile.TemporaryDirectory() as directory:
            probe = Path(directory) / "ready.json"
            env = dict(os.environ, POMODORO_STARTUP_PROBE=str(probe))
            if args.offscreen:
                env["QT_QPA_PLATFORM"] = "offscreen"
            else:
                env.pop("QT_QPA_PLATFORM", None)
            start = perf_counter()
            child = subprocess.Popen(command, cwd=root, env=env)
            try:
                while True:
                    if probe.exists():
                        try:
                            result = json.loads(probe.read_text(encoding="utf-8"))
                            break
                        except (OSError, ValueError):
                            pass
                    if child.poll() is not None:
                        if probe.exists():
                            result = json.loads(probe.read_text(encoding="utf-8"))
                            break
                        raise RuntimeError(f"Child exited before readiness: {child.returncode}")
                    if perf_counter() - start > 120:
                        raise TimeoutError("Startup probe timed out")
                    sleep(0.005)
                elapsed = (perf_counter() - start) * 1000
                child.wait(timeout=30)
                if child.returncode:
                    raise RuntimeError(f"Child exited with code {child.returncode}")
                samples.append(elapsed)
                internal.append(result["python_to_event_loop_ms"])
                print(f"Run {index + 1}: process={elapsed:.3f} ms, "
                      f"python={internal[-1]:.3f} ms, "
                      f"multimedia={result['multimedia_loaded']}, pages={result['pages']}")
            finally:
                if child.poll() is None:
                    child.kill()
                    child.wait()
    print(f"Startup median: {median(samples):.3f} ms "
          f"(min={min(samples):.3f}, max={max(samples):.3f})")
    print(f"Python entry to event loop median: {median(internal):.3f} ms")
    print("Readiness is the first event-loop callback after show(), not physical screen presentation.")


if __name__ == "__main__":
    main()
