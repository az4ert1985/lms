import subprocess
import sys


def run_command(command: list[str]) -> None:
    result = subprocess.run(command, check=False)

    if result.returncode != 0:
        sys.exit(result.returncode)


def main() -> None:
    python = sys.executable

    print("\n=== Running Unit Tests ===", flush=True)
    run_command(
        [
            python,
            "-m",
            "pytest",
            "tests/unit",
            "-v",
            "--cov-report=",
        ]
    )

    print("\n=== Running Integration Tests ===", flush=True)
    run_command(
        [
            python,
            "-m",
            "pytest",
            "tests/integration",
            "-v",
            "--cov-append",
            "--cov-report=",
        ]
    )

    print("\n=== Combined Test Coverage ===", flush=True)
    run_command(
        [
            python,
            "-m",
            "coverage",
            "report",
            "-m",
            "--fail-under=80",
        ]
    )


if __name__ == "__main__":
    main()
