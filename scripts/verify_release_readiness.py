"""Unified pre-flight verification gate for release readiness.

Why: before tagging a release or merging to main, five independent checks must
all pass.  Running them ad-hoc in separate terminals is error-prone — this
script chains them in one deterministic pass with a concise pass/fail summary.

Stages (all must pass):
  1. Unit tests (tests/test_baselines.py)
  2. Heldout freeze manifest verification (SHA-256 + record count)
  3. BibTeX/citation sync (no missing or duplicate keys)
  4. Paper-number audit (eval numbers match disk artifacts, no heldout leakage)
  5. Git anti-leakage (zero heldout data or raw predictions tracked)

Exit 0 only if all five stages pass.  --strict pass-through to audit stage.
"""
import subprocess
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent

# Stage definitions: (label, command-as-list, allow_failure)
# allow_failure=False → stage failure is fatal for the gate.


def _run(label: str, cmd: list[str], strict: bool = False) -> tuple[bool, str]:
    """Run one verification stage. Returns (passed, summary_line)."""
    try:
        result = subprocess.run(
            cmd, cwd=str(_ROOT),
            capture_output=True, text=True, timeout=300,
        )
        passed = result.returncode == 0
        # Capture last non-empty line as summary
        output = (result.stdout or "") + (result.stderr or "")
        lines = [l.strip() for l in output.splitlines() if l.strip()]
        summary = lines[-1] if lines else ("PASS" if passed else "FAIL")
        return passed, f"{label}: {'PASS' if passed else 'FAIL'} — {summary}"
    except subprocess.TimeoutExpired:
        return False, f"{label}: FAIL — timeout (300s)"
    except FileNotFoundError as e:
        return False, f"{label}: FAIL — {e}"


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Pre-flight release verification gate")
    ap.add_argument("--strict", action="store_true",
                    help="Pass --strict through to audit_paper_numbers.py")
    args = ap.parse_args(argv)

    py = sys.executable
    stages = [
        ("1/5 Unit tests",
         [py, "-m", "pytest", "tests/test_baselines.py", "-v", "--tb=short", "-q"]),
        ("2/5 Heldout manifest",
         [py, "-I", "utils/baselines/heldout_freeze.py",
          "data/heldout/blld_heldout.jsonl",
          "--verify-manifest", "docs/HELDOUT_FREEZE_MANIFEST.json"]),
        ("3/5 Bib sync",
         [py, "-I", "scripts/verify_bib_sync.py"]),
        ("4/5 Paper audit",
         [py, "-I", "scripts/audit_paper_numbers.py"]
         + (["--strict"] if args.strict else [])),
        ("5/5 Git anti-leakage",
         [py, "-I", "scripts/verify_git_antileak.py"]),
    ]

    print("=" * 60)
    print("RELEASE READINESS PRE-FLIGHT GATE")
    print("=" * 60)

    results = []
    for label, cmd in stages:
        passed, summary = _run(label, cmd)
        results.append((label, passed, summary))
        status = "✓" if passed else "✗"
        print(f"  [{status}] {summary}")

    print("=" * 60)
    total = len(results)
    passed_count = sum(1 for _, p, _ in results if p)
    print(f"RESULT: {passed_count}/{total} stages passed")

    if passed_count == total:
        print("ALL CHECKS PASSED — release ready")
        return 0
    else:
        failed = [label for label, p, _ in results if not p]
        print(f"FAILED stages: {', '.join(failed)}")
        return 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
