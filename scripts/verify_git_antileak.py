"""Git anti-leakage guard: verify zero heldout files are tracked.

Why: .gitignore prevents *new* accidental adds, but files already tracked before
the ignore rule was added would persist.  This script runs `git ls-files` to
confirm no data/heldout/ files and no results/*heldout* prediction files are in
the index — the last line of defence before a release tag or merge to main.
"""
import subprocess
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent


def check_git_antileak() -> tuple[bool, list[str]]:
    """Return (passed, violations).  Each violation is a tracked path."""
    try:
        result = subprocess.run(
            ["git", "ls-files"], cwd=str(_ROOT),
            capture_output=True, text=True, timeout=30,
        )
    except (subprocess.TimeoutExpired, FileNotFoundError) as e:
        return False, [f"git ls-files failed: {e}"]

    tracked = result.stdout.splitlines()
    violations = []
    for path in tracked:
        # data/heldout/ — raw heldout questions must never be tracked
        if path.startswith("data/heldout/"):
            violations.append(path)
        # results/*heldout* — raw heldout prediction outputs
        if path.startswith("results/") and "heldout" in path.lower():
            violations.append(path)

    return len(violations) == 0, violations


def main(argv=None):
    passed, violations = check_git_antileak()
    if passed:
        print("GIT-ANTILEAK PASS: zero heldout files tracked")
        return 0
    else:
        print(f"GIT-ANTILEAK FAIL: {len(violations)} heldout file(s) tracked:")
        for v in violations:
            print(f"  {v}")
        return 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
