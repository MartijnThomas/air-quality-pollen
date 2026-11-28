"""Fill repository-owned metadata locally, without publishing anything."""

import argparse
import json
import re
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True, help="GitHub owner/repository")
    parser.add_argument("--codeowner", required=True, help="GitHub username, with or without @")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", args.repository):
        parser.error("Expected owner/repository")
    owner = args.codeowner.removeprefix("@")
    if not re.fullmatch(r"[A-Za-z0-9-]+", owner):
        parser.error("Expected a GitHub username")
    root = Path(__file__).resolve().parents[1]
    manifest_path = root / "custom_components/ilm_eindhoven/manifest.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["codeowners"] = [f"@{owner}"]
    manifest["documentation"] = f"https://github.com/{args.repository}"
    manifest["issue_tracker"] = f"https://github.com/{args.repository}/issues"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    (root / ".github/CODEOWNERS").write_text(f"* @{owner}\n")
    print("Metadata updated locally. No repository, release or listing has been published.")


if __name__ == "__main__":
    main()
