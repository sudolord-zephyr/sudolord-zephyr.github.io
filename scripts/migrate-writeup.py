# -*- coding: utf-8 -*-
"""Migrate the SparkCTF 2026 Obsidian writeup into a Hugo page bundle.

Usage:
    python -I scripts/migrate-writeup.py \
        --source D:/Obsidian/CTF/spark/wp.md \
        --images-root D:/Obsidian \
        --dest content/post/sparkctf2026-writeup

Transforms:
- Adds Hugo front matter.
- Converts Obsidian embeds `![[Pasted image ....png]]` to standard Markdown
  images pointing at ASCII file names (`image-001.png` ...).
- Copies and renames all referenced images into the page bundle.
- Fixes the misplaced code fence around the "题目数据流如下" diagram.
- Writes image-manifest.json for traceability.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from datetime import datetime

FRONT_MATTER = """---
title: "SparkCTF 2026 Writeup"
description: "SparkCTF 2026 个人题解：只记录我做出来的题目。"
date: 2026-11-08 22:48:00 +0800
slug: sparkctf2026-writeup
categories:
    - CTF
tags:
    - SparkCTF2026
    - Writeup
image: cover.png
math: true
draft: false
---

> 这是一份 SparkCTF 2026 的 writeup，只记录我做出来的题目。
> 内容按方向整理，包含题目分析、解题思路与完整 exp。

"""

IMAGE_EMBED = re.compile(r"!\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")


def build_image_index(images_root: str) -> dict[str, list[str]]:
    """Map basename -> list of absolute paths (recursively)."""
    index: dict[str, list[str]] = {}
    for dirpath, dirnames, filenames in os.walk(images_root):
        dirnames[:] = [d for d in dirnames if d not in (".obsidian", ".trash", ".git")]
        for name in filenames:
            if name.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg")):
                index.setdefault(name, []).append(os.path.join(dirpath, name))
    return index


def fix_known_fence_issue(text: str) -> tuple[str, bool]:
    """Add the missing opening fence before the data-flow diagram.

    Original excerpt:
        题目数据流如下：

        ```
        m (flag) ...
    The first ``` actually closes the previous Python block, leaving the
    diagram un-fenced (and the following prose swallowed). Insert one more
    opening fence before the diagram.
    """
    needle = "\n题目数据流如下：\n\n```\nm (flag)"
    if needle in text:
        return text.replace(needle, "\n题目数据流如下：\n\n```\n```\nm (flag)", 1), True
    return text, False


def convert_single_dollar_display(text: str) -> str:
    """Convert standalone ``$...$`` lines into display math ``$$...$$``."""
    return re.sub(r"(?m)^\$([^$\n]+)\$\s*$", lambda m: "$$" + m.group(1) + "$$", text)


def fix_html_fence_boundary(text: str) -> str:
    """Ensure a blank line after raw HTML blocks.

    CommonMark HTML blocks end only at a blank line. The original writeup has
    `</svg>` immediately followed by ```python, which makes Hugo treat the
    fence as raw HTML text and cascades the rest of the article into code.
    """
    return re.sub(r"</svg>\n(?!\n)", "</svg>\n\n", text)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True)
    parser.add_argument("--images-root", required=True)
    parser.add_argument("--dest", required=True)
    args = parser.parse_args()

    with open(args.source, encoding="utf-8") as fh:
        source = fh.read()

    source = source.replace("\r\n", "\n")
    source = fix_html_fence_boundary(source)
    source = convert_single_dollar_display(source)
    source, fence_fixed = fix_known_fence_issue(source)

    refs = IMAGE_EMBED.findall(source)
    unique_refs: list[str] = []
    seen: set[str] = set()
    for ref, _alias in refs:
        ref = ref.strip()
        if ref not in seen:
            seen.add(ref)
            unique_refs.append(ref)

    index = build_image_index(args.images_root)

    mapping: dict[str, str] = {}
    manifest: list[dict[str, str]] = []
    missing: list[str] = []
    used_names: set[str] = set()

    os.makedirs(args.dest, exist_ok=True)

    for i, ref in enumerate(unique_refs, 1):
        basename = os.path.basename(ref.replace("\\", "/"))
        candidates = index.get(basename, [])
        if not candidates:
            missing.append(ref)
            continue
        if len(candidates) > 1:
            # Prefer a file whose path contains CTF/spark, else the first one.
            preferred = [p for p in candidates if "ctf" in p.lower() and "spark" in p.lower()]
            src = preferred[0] if preferred else candidates[0]
        else:
            src = candidates[0]

        ext = os.path.splitext(basename)[1].lower() or ".png"
        new_name = f"image-{i:03d}{ext}"
        if new_name in used_names:
            raise RuntimeError(f"duplicate generated name: {new_name}")
        used_names.add(new_name)

        shutil.copy2(src, os.path.join(args.dest, new_name))
        mapping[ref] = new_name
        manifest.append({"order": i, "original": ref, "file": new_name, "source": src})

    if missing:
        print("MISSING IMAGES:", file=sys.stderr)
        for item in missing:
            print("  -", item, file=sys.stderr)
        return 2

    def replace_embed(match: re.Match[str]) -> str:
        ref = match.group(1).strip()
        alias = (match.group(2) or "").strip()
        filename = mapping[ref]
        alt = alias or os.path.splitext(os.path.basename(ref))[0]
        return f"![{alt}]({filename})"

    body = IMAGE_EMBED.sub(replace_embed, source)

    # Put adjacent images on separate lines so they don't overflow horizontally.
    body = re.sub(r"\)(\s*)!\[", r")\n\n![", body)

    output = FRONT_MATTER + body.lstrip("\n")
    out_path = os.path.join(args.dest, "index.md")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(output)

    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    manifest_path = os.path.join(repo_root, ".tmp", "image-manifest.json")
    os.makedirs(os.path.dirname(manifest_path), exist_ok=True)
    with open(manifest_path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)

    print(f"source refs: {len(refs)} (unique {len(unique_refs)})")
    print(f"copied images: {len(manifest)} -> {args.dest}")
    print(f"fence fix applied: {fence_fixed}")
    print(f"output: {out_path} ({os.path.getsize(out_path)} bytes)")
    print(f"manifest: {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
