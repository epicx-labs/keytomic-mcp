#!/usr/bin/env python3
"""Build the ZIP that we upload to the OpenAI plugin directory.

The ZIP has the same layout as the accepted 1.1.1 package:
plugin.json, mcp.json, LICENSE, assets/ and skills/ at the root.

The skills folder is shared with the Claude and Cursor plugins. Its sign-in
sentence names Claude Code and Cursor, so this script replaces it with the
ChatGPT and Codex sentence. It also asks for the scopes of the task, not all
the scopes, as in 1.1.1. The build fails when a skill still names another
client.

The review block (test cases, demo video link) is private, so it is not in
this repo. The script reads it from a file outside the repo and puts it into
the manifest in the ZIP.

Run from the repo root: python3 scripts/build_openai_zip.py [--review PATH]
Default review file: ~/.config/keytomic-openai/review.json
Output: dist/keytomic-<version>.zip
"""

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OPENAI = ROOT / "openai"
SKILLS = ROOT / "skills"

OTHER_CLIENTS = (
    "In Claude Code, the user runs `/mcp`, selects **keytomic**, and signs in again. "
    "In Cursor, the user opens **Customize**, finds **keytomic** under the MCP servers, "
    "logs out, and signs in again. "
    "In other clients, the user signs in to the **keytomic** MCP server again."
)
OPENAI_CLIENTS = "In ChatGPT or Codex, use the Keytomic connection controls to sign in again."
# The repo skills say "approve all the scopes" or "approve all scopes".
ALL_SCOPES = re.compile(r"approve all (?:the )?scopes")
TASK_SCOPES = "approve the scopes needed for the requested task"
# Word boundaries, so that a field such as `nextCursor` does not match.
FORBIDDEN = re.compile(r"\bClaude Code\b|\bCursor\b|`/mcp`")

# A fixed time keeps the ZIP the same for the same files.
FIXED_TIME = (2026, 1, 1, 0, 0, 0)

DEFAULT_REVIEW = Path.home() / ".config" / "keytomic-openai" / "review.json"


def fail(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def skill_text(path: Path) -> tuple[str, bool]:
    """The skill text for ChatGPT and Codex, and whether the sign-in sentence changed."""
    text = path.read_text(encoding="utf-8")
    count = text.count(OTHER_CLIENTS)
    if count > 1:
        fail(f"{path.relative_to(ROOT)} has the sign-in sentence {count} times")
    text = text.replace(OTHER_CLIENTS, OPENAI_CLIENTS)
    text = ALL_SCOPES.sub(TASK_SCOPES, text)
    found = FORBIDDEN.search(text)
    if found:
        fail(f"{path.relative_to(ROOT)} still names {found.group()}: update OTHER_CLIENTS in this script")
    return text, count == 1


def add(archive: zipfile.ZipFile, name: str, data: bytes) -> None:
    info = zipfile.ZipInfo(name, FIXED_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    archive.writestr(info, data)


def with_review(manifest: dict, review_path: Path) -> dict:
    """The manifest with the private review block between interface and publication."""
    if not review_path.is_file():
        fail(f"no review file at {review_path}: see openai/README.md")
    review = json.loads(review_path.read_text(encoding="utf-8"))
    for key in ("test_cases", "demo_recording_url"):
        if key not in review:
            fail(f"the review file has no {key}")
    openai = manifest["extensions"]["com.openai"]
    if "review" in openai:
        fail("openai/plugin.json must not hold the review block: it is public")
    manifest["extensions"]["com.openai"] = {
        "interface": openai["interface"],
        "review": review,
        **{key: value for key, value in openai.items() if key != "interface"},
    }
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the OpenAI plugin ZIP.")
    parser.add_argument("--review", type=Path, default=DEFAULT_REVIEW, help="the private review block (JSON)")
    args = parser.parse_args()

    manifest = json.loads((OPENAI / "plugin.json").read_text(encoding="utf-8"))
    manifest = with_review(manifest, args.review.expanduser())
    version = manifest["version"]
    interface = manifest["extensions"]["com.openai"]["interface"]
    for field in ("displayName", "shortDescription"):
        if len(interface[field]) > 30:
            fail(f"interface.{field} is longer than 30 characters")
    for field in ("logo", "composerIcon"):
        if not (OPENAI / interface[field]).is_file():
            fail(f"interface.{field} {interface[field]} is not in openai/")

    skills = sorted(SKILLS.glob("*/SKILL.md"))
    if not skills:
        fail("no skills found")

    out = ROOT / "dist" / f"keytomic-{version}.zip"
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, "w") as archive:
        add(archive, "plugin.json", (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
        add(archive, "mcp.json", (OPENAI / "mcp.json").read_bytes())
        add(archive, "LICENSE", (ROOT / "LICENSE").read_bytes())
        # Only the files that the manifest names, so that no stray file goes in.
        for asset in sorted({interface["logo"], interface["composerIcon"]}):
            name = Path(asset).as_posix().removeprefix("./")
            add(archive, name, (OPENAI / name).read_bytes())
        changed = 0
        for path in skills:
            text, sign_in_changed = skill_text(path)
            changed += sign_in_changed
            add(archive, f"skills/{path.parent.name}/SKILL.md", text.encode("utf-8"))

    print(f"{out.relative_to(ROOT)}: version {version}, {len(skills)} skills, sign-in sentence changed in {changed}")


if __name__ == "__main__":
    main()
