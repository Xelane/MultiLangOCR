"""Add a release's notes to the top of CHANGELOG.md.

    gh api repos/OWNER/REPO/releases/generate-notes -f tag_name=v2.0.1 --jq .body \
        | python tools/update_changelog.py v2.0.1 2026-12-21

The Release workflow runs this after publishing. Notes come in on stdin; their
"## " headings become "### " so they sit under the version heading. Running it
twice for the same tag changes nothing.
"""

import sys
from pathlib import Path

HEADER = "# Changelog\n\nAll notable changes to MultiLangOCR. The Release workflow adds an entry for each release.\n"


def add_entry(changelog, tag, date, notes):
    if f"\n## {tag} " in changelog:
        return changelog
    if not changelog.strip():
        changelog = HEADER
    body = "\n".join("#" + line if line.startswith("## ") else line for line in notes.strip().splitlines())
    entry = f"## {tag} - {date}\n\n{body}\n\n"
    head, sep, rest = changelog.partition("\n## ")
    if sep:
        return head.rstrip("\n") + "\n\n" + entry + "## " + rest
    return changelog.rstrip("\n") + "\n\n" + entry.rstrip("\n") + "\n"


def main():
    tag, date = sys.argv[1], sys.argv[2]
    path = Path(__file__).resolve().parent.parent / "CHANGELOG.md"
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    new = add_entry(old, tag, date, sys.stdin.read())
    if new != old:
        path.write_text(new, encoding="utf-8")
        print(f"CHANGELOG.md: added {tag}")
    else:
        print(f"CHANGELOG.md: {tag} already listed")


if __name__ == "__main__":
    main()
