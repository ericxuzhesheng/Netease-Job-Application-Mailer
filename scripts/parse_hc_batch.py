#!/usr/bin/env python3
"""First-pass parser for messy job application HC/JD batches.

This script intentionally extracts only low-risk structure. Codex should still
review and correct the result before drafting or sending applications.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


EMAIL_RE = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}")
DRIVE_PATH_RE = re.compile(r"[A-Za-z]:\\[^\n\r<>|?*]+?\.(?:pdf|docx?|PDF|DOCX?)")
FILENAME_RE = re.compile(r"(?<![:\\/\w.-])[\w.-]+?\.(?:pdf|docx?|PDF|DOCX?)")

SPLIT_RE = re.compile(
    r"(?=\n\s*(?:公司|企业|岗位|职位|招聘|实习|校招|社招|HC|JD|Job|Position|Role|Company)[:：\s])",
    re.IGNORECASE,
)


def clean_block(text: str) -> str:
    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    return "\n".join(lines)


def split_blocks(text: str) -> list[str]:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    chunks = [clean_block(chunk) for chunk in SPLIT_RE.split(normalized)]
    chunks = [chunk for chunk in chunks if len(chunk) >= 20]
    if not chunks:
        chunks = [clean_block(normalized)] if clean_block(normalized) else []
    return chunks


def summarize_block(block: str, idx: int) -> dict:
    emails = sorted(set(EMAIL_RE.findall(block)))
    attachments = sorted(set(DRIVE_PATH_RE.findall(block) + FILENAME_RE.findall(block)))
    preview = re.sub(r"\s+", " ", block)[:500]
    return {
        "id": idx,
        "emails": emails,
        "attachments": attachments,
        "preview": preview,
        "text": block,
    }


def parse_text(text: str) -> dict:
    blocks = split_blocks(text)
    return {
        "emails": sorted(set(EMAIL_RE.findall(text))),
        "attachments": sorted(set(DRIVE_PATH_RE.findall(text) + FILENAME_RE.findall(text))),
        "block_count": len(blocks),
        "blocks": [summarize_block(block, idx + 1) for idx, block in enumerate(blocks)],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract rough HC/JD batch structure from messy text.")
    parser.add_argument("input", help="UTF-8 text file containing resume and HC/JD raw text")
    parser.add_argument("--output", "-o", help="Optional JSON output path")
    args = parser.parse_args()

    text = Path(args.input).read_text(encoding="utf-8")
    result = parse_text(text)
    payload = json.dumps(result, ensure_ascii=False, indent=2)

    if args.output:
        Path(args.output).write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
