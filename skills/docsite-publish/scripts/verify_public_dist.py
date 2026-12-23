#!/usr/bin/env python3
"""Opt-in static publication gate; Python 3.10+, standard library only."""

import argparse
import html
import json
import re
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

TEXT_EXTS = {".html", ".htm", ".js", ".mjs", ".css", ".json", ".svg",
             ".xml", ".txt", ".webmanifest", ".md", ".csv", ".yaml", ".yml"}
PATTERNS = {
    "local file URL": re.compile(r"file:\s*/{2,}", re.I),
    "local drive path": re.compile(r"(?<![\w/])[a-z]:[\\/](?:Users|Documents|Projects|Workspace|Repos)[\\/]", re.I),
    "local home path": re.compile(r"(?<![\w])/(?:Users|home)/[^/\s\"']+/", re.I),
    "private key": re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----"),
    "GitHub token": re.compile(r"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{50,})"),
}


def relative_path(value):
    if not isinstance(value, str) or not value or "\\" in value or ":" in value:
        raise ValueError("policy paths must be nonempty relative POSIX paths")
    path = PurePosixPath(value)
    if value == "." or path.is_absolute() or ".." in path.parts or path.as_posix() != value:
        raise ValueError("policy paths must be normalized relative POSIX paths")
    return value


def load_policy(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or set(data) != {"pages", "files", "assets"}:
        raise ValueError("policy must contain exactly pages, files, assets")
    if not all(isinstance(data[k], list) for k in ("pages", "files")) or not isinstance(data["assets"], dict):
        raise ValueError("pages/files must be arrays; assets must be an object")
    pages = {relative_path(x) for x in data["pages"]}
    files = {relative_path(x) for x in data["files"]}
    if not pages or not all(x.endswith(".html") for x in pages) or any(x.lower().endswith((".html", ".htm")) for x in files):
        raise ValueError("list all expected HTML in pages, not files")
    assets = {}
    for prefix, extensions in data["assets"].items():
        prefix = relative_path(prefix)
        if not isinstance(extensions, list) or not all(
            isinstance(ext, str) and re.fullmatch(r"\.[a-z0-9]+", ext) and ext not in {".html", ".htm", ".map"}
            for ext in extensions
        ):
            raise ValueError("asset extensions must be explicit lowercase suffixes, excluding HTML and source maps")
        assets[prefix + "/"] = set(extensions)
    return pages, files, assets


def text_variants(text):
    decoded = html.unescape(unquote(text))
    # JS/JSON can encode separators and characters without changing their meaning.
    decoded = re.sub(r"\\u([0-9a-fA-F]{4})|\\x([0-9a-fA-F]{2})",
                     lambda m: chr(int(m.group(1) or m.group(2), 16)), decoded)
    decoded = decoded.replace(r"\/", "/").replace("\\\\", "\\")
    return text, decoded


def verify(dist, policy, deny_file=None):
    pages, exact, assets = load_policy(policy)
    if not dist.is_dir() or dist.is_symlink():
        raise ValueError("dist must be an existing non-symlink directory")
    needles = []
    if deny_file is not None:
        if deny_file.resolve().is_relative_to(dist.resolve()):
            raise ValueError("deny file must be outside dist")
        needles = [line.strip().casefold() for line in deny_file.read_text(encoding="utf-8").splitlines()
                   if line.strip() and not line.lstrip().startswith("#")]
    if policy.resolve().is_relative_to(dist.resolve()):
        raise ValueError("policy must be outside dist")
    errors, actual_pages, binary_count, count = [], set(), 0, 0
    for path in sorted(dist.rglob("*")):
        rel = path.relative_to(dist).as_posix()
        variants = text_variants(rel)
        if any(needle in v.casefold() for v in variants for needle in needles):
            errors.append(("deny-list match in path", rel))
        if any(regex.search(v) for v in variants for regex in PATTERNS.values()):
            errors.append(("privacy pattern in path", rel))
        if path.is_symlink():
            errors.append(("symlink is not publishable", rel))
            continue
        if path.is_dir():
            continue
        if not path.is_file():
            errors.append(("not a regular file", rel))
            continue
        count += 1
        suffix = path.suffix.lower()
        if suffix in {".html", ".htm"}:
            actual_pages.add(rel)
        if suffix == ".map" or (any(p.startswith(".") for p in PurePosixPath(rel).parts)
                                and not (rel == ".nojekyll" and rel in exact)):
            errors.append(("forbidden source map or hidden path", rel))
            continue
        if rel not in pages and rel not in exact and not any(
            rel.startswith(prefix) and suffix in exts for prefix, exts in assets.items()
        ):
            errors.append(("unexpected output", rel))
            continue
        # Text formats must be valid UTF-8; binary formats require separate review.
        if suffix not in TEXT_EXTS and path.name != ".nojekyll":
            binary_count += 1
            continue
        try:
            variants = text_variants(path.read_text(encoding="utf-8"))
        except UnicodeError:
            errors.append(("invalid UTF-8 text", rel))
            continue
        for label, regex in PATTERNS.items():
            if any(regex.search(v) for v in variants):
                errors.append((f"privacy pattern ({label})", rel))
        if any(needle in candidate.casefold() for candidate in variants for needle in needles):
            errors.append(("deny-list match in text", rel))
    for missing in sorted(pages - actual_pages):
        errors.append(("missing page", missing))
    for unexpected in sorted(actual_pages - pages):
        errors.append(("unexpected HTML", unexpected))
    return errors, count, len(actual_pages), binary_count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dist", type=Path)
    parser.add_argument("--policy", type=Path, required=True)
    parser.add_argument("--deny-file", type=Path, help="local UTF-8 literals, one per line; never commit private values")
    parser.add_argument("--show-paths", action="store_true", help="local debugging only; file names may be private")
    args = parser.parse_args()
    try:
        errors, count, pages, binary = verify(args.dist, args.policy, args.deny_file)
    except (OSError, ValueError, TypeError) as exc:
        message = str(exc) if args.show_paths else type(exc).__name__
        print(f"public audit failed: {message}", file=sys.stderr)
        return 1
    for label, rel in errors:
        # CI logs may be visible. Never print matched contents; paths are local opt-in.
        print(f"{label}: {rel}" if args.show_paths else label, file=sys.stderr)
    print(f"public audit: {count} files, {pages} HTML, {binary} binary files require prior review, {len(errors)} findings")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
