#!/usr/bin/env python3
"""Sync Markdown docs from fumadocs branch (content/docs) to master branch (docs)."""

import json
import re
import shutil
import sys
from pathlib import Path


def parse_frontmatter(text: str) -> tuple[str | None, str]:
    text = text.lstrip("\ufeff").replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---\n*", text, flags=re.DOTALL)
    if not m:
        return None, text
    fm, body = m.group(1), text[m.end():]
    title = None
    tm = re.search(r'^title:\s*(.+)$', fm, flags=re.MULTILINE)
    if tm:
        raw_title = tm.group(1).strip()
        if (raw_title.startswith('"') and raw_title.endswith('"')) or (
            raw_title.startswith("'") and raw_title.endswith("'")
        ):
            try:
                title = json.loads(raw_title) if raw_title.startswith('"') else raw_title[1:-1]
            except json.JSONDecodeError:
                title = raw_title[1:-1]
        else:
            title = raw_title
    return title, body


def convert_markdown(text: str, rel_path: Path) -> str:
    title, body = parse_frontmatter(text)
    body = body.lstrip("\n").rstrip()
    img_prefix = "](images/" if rel_path.as_posix() == "index.md" else "](../images/"
    body = body.replace("](/images/", img_prefix)
    first_non_empty = next((ln.strip() for ln in body.splitlines() if ln.strip()), "")
    if rel_path.as_posix() == "index.md":
        if not first_non_empty.startswith("#"):
            body = "DevOps实践总结\n\n" + body
    elif title and not first_non_empty.startswith("#"):
        body = f"# {title}\n\n{body}" if body else f"# {title}"
    return body + "\n"


def get_page_title(md_path: Path, fallback: str) -> str:
    if not md_path.exists():
        return fallback
    title, _ = parse_frontmatter(md_path.read_text(encoding="utf-8"))
    return title or fallback


def build_readme_toc(content_root: Path) -> str:
    root_meta = json.loads((content_root / "meta.json").read_text(encoding="utf-8"))
    lines = ["## 文档目录", ""]
    for entry in root_meta.get("pages", []):
        if entry == "index":
            lines.append("- [DevOps 实践总览](docs/index.md)")
            lines.append("")
            continue
        sec_dir = content_root / entry
        sec_meta_path = sec_dir / "meta.json"
        if not sec_dir.is_dir() or not sec_meta_path.exists():
            continue
        sec_meta = json.loads(sec_meta_path.read_text(encoding="utf-8"))
        sec_title = sec_meta.get("title", entry)
        lines.append(f"### {sec_title}（`docs/{entry}/`）")
        for slug in sec_meta.get("pages", []):
            md_file = sec_dir / f"{slug}.md"
            if not md_file.exists():
                md_file = sec_dir / f"{slug}.mdx"
            page_title = get_page_title(md_file, slug)
            lines.append(f"- [{page_title}](docs/{entry}/{slug}.md)")
        lines.append("")
    return "\n".join(lines).rstrip()


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: sync-master.py <src_fumadocs_dir> <target_master_dir>")

    src_dir = Path(sys.argv[1])
    dst_dir = Path(sys.argv[2])
    content_root = src_dir / "content/docs"
    dst_docs = dst_dir / "docs"
    dst_docs.mkdir(parents=True, exist_ok=True)

    synced_files: set[Path] = set()
    for src_file in sorted(content_root.rglob("*.md*")):
        if src_file.suffix not in {".md", ".mdx"}:
            continue
        rel = src_file.relative_to(content_root)
        target_rel = rel.with_suffix(".md")
        target_file = dst_docs / target_rel
        target_file.parent.mkdir(parents=True, exist_ok=True)
        target_file.write_text(convert_markdown(src_file.read_text(encoding="utf-8"), target_rel), encoding="utf-8")
        synced_files.add(target_rel)

    # Remove deleted docs
    for existing in list(dst_docs.rglob("*.md")):
        rel = existing.relative_to(dst_docs)
        if rel not in synced_files:
            existing.unlink()

    # Prune empty directories
    for d in sorted([p for p in dst_docs.rglob("*") if p.is_dir()], reverse=True):
        if not any(d.iterdir()):
            d.rmdir()

    # Sync images if added in public/images
    src_images = src_dir / "public/images"
    if src_images.is_dir():
        dst_images = dst_dir / "docs/images"
        dst_images.mkdir(parents=True, exist_ok=True)
        for img in src_images.iterdir():
            if img.is_file() and img.name != ".DS_Store":
                shutil.copy2(img, dst_images / img.name)

    # Update README.md TOC section on master
    readme_path = dst_dir / "README.md"
    if readme_path.exists():
        readme = readme_path.read_text(encoding="utf-8")
        new_toc = build_readme_toc(content_root)
        updated = re.sub(
            r"## 文档目录\n.*?\n---",
            new_toc + "\n\n---",
            readme,
            count=1,
            flags=re.DOTALL,
        )
        readme_path.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
