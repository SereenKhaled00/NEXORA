import subprocess
import sys

from importlib.metadata import (
    version,
    PackageNotFoundError
)

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent

EXPECTED_PYTHON = (3, 12, 4)

REQUIREMENTS_FILE = PROJECT_ROOT / "requirements-dev.txt"


def check_environment():
    checks = []

    actual_python = ".".join(
        str(value) for value in sys.version_info[:3]
    )

    python_ok = (
        sys.version_info[:3] == EXPECTED_PYTHON
    )

    print(f"Python version: {actual_python}")
    print(
        "Python version check:",
        "PASS" if python_ok else "FAIL"
    )

    checks.append(python_ok)

    expected_venvs = {
        (PROJECT_ROOT / ".venv").resolve(),
        (PROJECT_ROOT.parent / ".venv").resolve()
    }

    venv_ok = (
        sys.prefix != sys.base_prefix
        and Path(sys.prefix).resolve() in expected_venvs
    )

    print(
        "Project virtual environment:",
        "PASS" if venv_ok else "FAIL"
    )

    checks.append(venv_ok)

    print("\nDependency version checks:")

    if not REQUIREMENTS_FILE.is_file():
        print("requirements-dev.txt: MISSING")
        return False

    for line in REQUIREMENTS_FILE.read_text(
        encoding="utf-8-sig"
    ).splitlines():

        line = line.strip()

        if not line or line.startswith("#"):
            continue

        if "==" not in line:
            print(f"{line}: INVALID REQUIREMENT")
            checks.append(False)
            continue

        name, expected = line.split("==", 1)

        try:
            installed = version(name)

            matches = installed == expected

            print(
                f"{name}: expected={expected}, "
                f"installed={installed}, "
                f"{'PASS' if matches else 'FAIL'}"
            )

        except PackageNotFoundError:
            matches = False
            print(f"{name}: MISSING")

        checks.append(matches)

    print("\nDependency compatibility:")

    result = subprocess.run(
        [sys.executable, "-m", "pip", "check"],
        check=False
    )

    checks.append(result.returncode == 0)

    passed = all(checks)

    print(
        "\nEnvironment Validation:",
        "PASS" if passed else "FAIL"
    )

    return passed


if __name__ == "__main__":
    raise SystemExit(
        0 if check_environment() else 1
    )