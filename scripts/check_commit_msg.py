import re
import sys
from pathlib import Path

CONVENTIONAL_COMMIT_PATTERN = re.compile(
    r"^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)"
    r"(\([a-zA-Z0-9._/-]+\))?"
    r"(!)?: .{1,100}$"
)


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: check_commit_msg.py <commit-message-file>")
        return 1

    message_file = Path(sys.argv[1])
    message = message_file.read_text(encoding="utf-8").splitlines()

    subject = next(
        (line.strip() for line in message if line.strip() and not line.startswith("#")),
        "",
    )

    if not CONVENTIONAL_COMMIT_PATTERN.fullmatch(subject):
        print("Invalid commit message!")
        print("Expected format:")
        print("<type>(<scope>): <description>")
        print()
        print("Examples:")
        print("feat(api): add health endpoint")
        print("fix(auth): correct token validation")
        print("test(api): add integration tests")

        return 1

    print("Commit message is valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
