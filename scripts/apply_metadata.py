#!/usr/bin/env python3
"""Switch Quarto manuscript YAML frontmatter between double-blind and camera-ready metadata."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _yaml_lite import load_yaml_file  # noqa: E402


def apply_metadata(manuscript_path: Path, metadata_path: Path, mode: str) -> None:
    meta_cfg = load_yaml_file(metadata_path)
    key = "camera_ready" if mode == "camera-ready" else "blind"
    info = meta_cfg["modes"][key]

    text = manuscript_path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError(f"No YAML frontmatter found in {manuscript_path}")
    end = text.find("\n---", 4)
    if end == -1:
        raise ValueError(f"Unclosed YAML frontmatter in {manuscript_path}")

    frontmatter = text[4:end]
    rest = text[end:]

    author_lines = [
        "author:",
        f'  - name: "{info["author_name"]}"',
        f'    affiliation: "{info["affiliation"]}"',
    ]
    if info.get("orcid"):
        author_lines.append(f'    orcid: "{info["orcid"]}"')
    if info.get("email"):
        author_lines.append(f'    email: "{info["email"]}"')
    author_block = "\n".join(author_lines)

    if re.search(r"^author:\n(?:[ \t]+.*\n?)*", frontmatter, flags=re.MULTILINE):
        frontmatter = re.sub(
            r"^author:\n(?:[ \t]+.*\n?)*",
            author_block + "\n",
            frontmatter,
            count=1,
            flags=re.MULTILINE,
        )
    else:
        frontmatter = frontmatter.rstrip("\n") + "\n" + author_block + "\n"

    updated = "---\n" + frontmatter + rest
    manuscript_path.write_text(updated, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Apply blind or camera-ready author metadata to manuscript.")
    parser.add_argument("--manuscript", default="manuscript/manuscript.qmd")
    parser.add_argument("--metadata", default="config/manuscript_metadata.yaml")
    parser.add_argument("--mode", choices=["blind", "camera-ready"], required=True)
    args = parser.parse_args()

    apply_metadata(Path(args.manuscript), Path(args.metadata), args.mode)
    print(f"[PASS] Applied {args.mode} metadata to {args.manuscript}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
