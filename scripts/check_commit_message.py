import re
import sys
from pathlib import Path

COMMIT_PATTERN = re.compile(
    r"^(feat|fix|docs|style|refactor|test|chore|ci|build)"
    r"(\([a-z0-9][a-z0-9._/-]*\))?!?: .+$"
)

MAX_SUBJECT_LENGTH = 72


def main() -> int:
    if len(sys.argv) < 2:
        print("Error: commit message file was not provided.")
        return 1

    message_file = Path(sys.argv[1])
    message = message_file.read_text(encoding="utf-8")

    lines = [
        line
        for line in message.splitlines()
        if line.strip() and not line.startswith("#")
    ]

    if not lines:
        print("Error: commit message is empty.")
        return 1

    subject = lines[0]

    if not COMMIT_PATTERN.fullmatch(subject):
        print("Invalid commit message format.")
        print("Expected: <type>(<scope>): <subject>")
        print("Example: feat(auth): add user registration")
        return 1

    if len(subject) > MAX_SUBJECT_LENGTH:
        print(
            f"Commit subject is too long: "
            f"{len(subject)} characters. Maximum: {MAX_SUBJECT_LENGTH}."
        )
        return 1

    print("Commit message format is valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
