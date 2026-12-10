#!/usr/bin/env python3
"""Check principles.yaml against the rules in README.md ("Principles").

Run from the repo root: python3 check_principles.py (needs PyYAML). Exits 1 on
any error. The same script runs in CI on every push and pull request.

`about` is checked against the ids in terminology.yaml, read from beside this
script, or from the file named with --terminology.

`python3 check_principles.py <file>` checks another copy of the file. This
check is strict on purpose: it refuses fields and groups it does not know, so
that a typing error is caught here. A reader of the file should not be.
"""
import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
GROUPS = ["Countries and ownership", "Models and evaluation", "Platform and model development"]
STATUSES = {"current", "proposed"}
REQUIRED = {"id", "principle", "group", "status"}
OPTIONAL = {"details", "about", "jira"}
ID_RE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
JIRA_RE = re.compile(r"CLIM-\d+")
# A sentence end inside the principle: terminator, space, capital letter. "e.g. nightly" passes.
SENTENCE_BREAK_RE = re.compile(r"[.!?]\s+[A-Z]")
# The roadmap project is not public, so its issue keys do not belong in this file.
ROADMAP_RE = re.compile(r"\bROADMAP-\d+")


def is_text(value) -> bool:
    return isinstance(value, str) and value.strip() != ""


def check_principles(principles, term_ids: set) -> list:
    """The errors in a parsed principles file, as text. An empty list means it is valid."""
    if not isinstance(principles, list) or not principles:
        return ["must be a non-empty list of principles"]
    errors: list = []
    ids: set = set()
    for i, entry in enumerate(principles):
        if not isinstance(entry, dict):
            errors.append(f"principle #{i + 1}: is not a mapping")
            continue
        entry_id = entry.get("id")
        where = entry_id if isinstance(entry_id, str) and entry_id else f"principle #{i + 1}"
        keys = set(entry)
        for key in sorted(REQUIRED - keys):
            errors.append(f"{where}: missing `{key}`")
        for key in sorted(str(key) for key in keys - REQUIRED - OPTIONAL):
            errors.append(f"{where}: unknown field `{key}`")

        if entry_id is not None:
            if not (isinstance(entry_id, str) and ID_RE.fullmatch(entry_id)):
                errors.append(f"{where}: `id` must be kebab-case, got {entry_id!r}")
            elif entry_id in ids:
                errors.append(f"{where}: duplicate id")
            else:
                ids.add(entry_id)

        for key in ("principle", "details"):
            if key in entry and not is_text(entry[key]):
                errors.append(f"{where}: `{key}` must be non-empty text")
            elif key in entry and ROADMAP_RE.search(entry[key]):
                errors.append(f"{where}: `{key}` names a ROADMAP issue; the roadmap project is not public")
            elif key in entry and "<!--" in entry[key]:
                errors.append(f"{where}: `{key}` holds `<!--`, which a repo that copies the file may use to mark its copy")
        if is_text(entry.get("principle")) and SENTENCE_BREAK_RE.search(entry["principle"].strip()):
            errors.append(f"{where}: `principle` must be one sentence; the rest goes in `details`")
        if "group" in entry and not (isinstance(entry["group"], str) and entry["group"] in GROUPS):
            errors.append(f"{where}: `group` must be one of {GROUPS}, got {entry['group']!r}")
        if "status" in entry and not (isinstance(entry["status"], str) and entry["status"] in STATUSES):
            errors.append(f"{where}: `status` must be one of {sorted(STATUSES)}, got {entry['status']!r}")

        for key, what in (("about", "term ids"), ("jira", "CLIM issue keys")):
            if key not in entry:
                continue
            value = entry[key]
            if not isinstance(value, list) or not value or not all(is_text(x) for x in value):
                errors.append(f"{where}: `{key}` must be a non-empty list of {what}")
                continue
            if len(set(value)) != len(value):
                errors.append(f"{where}: `{key}` lists the same thing twice")
            for item in value:
                if key == "about" and item not in term_ids:
                    errors.append(f"{where}: `about` names `{item}`, which is not a term id in terminology.yaml")
                if key == "jira" and not JIRA_RE.fullmatch(item):
                    errors.append(f"{where}: `jira` takes CLIM issue keys such as CLIM-1298, got {item!r}")
    return errors


def load(path: Path):
    """The parsed file, or None after printing why it could not be read."""
    if not path.exists():
        print(f"error: {path}: file missing")
        return None
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        print(f"error: {path.name}: not valid YAML: {error}")
        return None
    if data is None:
        print(f"error: {path.name}: the file is empty")
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("file", nargs="?", type=Path, default=ROOT / "principles.yaml")
    parser.add_argument("--terminology", type=Path, default=ROOT / "terminology.yaml",
                        help="the terminology file whose ids `about` may name")
    args = parser.parse_args()
    principles, terms = load(args.file), load(args.terminology)
    if principles is None or terms is None:
        return 1
    term_ids = {t["id"] for t in terms if isinstance(t, dict) and is_text(t.get("id"))} if isinstance(terms, list) else set()
    errors = check_principles(principles, term_ids)
    for error in errors:
        print(f"error: {args.file.name}: {error}")
    count = len(principles) if isinstance(principles, list) else 0
    print(f"{count} principles checked, {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
