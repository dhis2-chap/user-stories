#!/usr/bin/env python3
"""Check docs-questions.yaml against the rules in README.md ("Docs questions").

Run from the repo root: python3 check_questions.py (needs PyYAML). Exits 1 on
any error. The same script runs in CI on every push and pull request.

`story` is checked against the ids in the story files beside this script.

`python3 check_questions.py <file>` checks another copy of the file. This check
is strict on purpose: it refuses fields it does not know, so that a typing
error is caught here. A reader of the file should not be.
"""
import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
STORY_FILES = ["modeling.yaml", "modeling-app.yaml", "climate-data.yaml", "cross-domain.yaml"]
STATUSES = {"current", "proposed"}
REQUIRED = {"id", "question", "facts", "checked_against", "status"}
OPTIONAL = {"story", "notes"}
SOURCE_REQUIRED = {"repo", "version"}
SOURCE_OPTIONAL = {"where"}
MAX_FACTS = 6
ID_RE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
REPO_RE = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
# A branch name moves, so it does not say what the facts were checked against.
BRANCH_NAMES = {"main", "master", "head", "latest", "dev", "develop"}


def is_text(value) -> bool:
    return isinstance(value, str) and value.strip() != ""


def is_text_list(value) -> bool:
    return isinstance(value, list) and bool(value) and all(is_text(x) for x in value)


def check_source(source, where: str, errors: list) -> None:
    if not isinstance(source, dict):
        errors.append(f"{where}: a `checked_against` entry is not a mapping")
        return
    keys = set(source)
    for key in sorted(SOURCE_REQUIRED - keys):
        errors.append(f"{where}: a `checked_against` entry is missing `{key}`")
    for key in sorted(str(key) for key in keys - SOURCE_REQUIRED - SOURCE_OPTIONAL):
        errors.append(f"{where}: unknown field `{key}` in `checked_against`")
    repo = source.get("repo")
    if repo is not None and not (isinstance(repo, str) and REPO_RE.fullmatch(repo)):
        errors.append(f"{where}: `repo` must be org/name, got {repo!r}")
    version = source.get("version")
    if version is not None:
        if not is_text(str(version)):
            errors.append(f"{where}: `version` must be a release or a commit")
        elif str(version).lower() in BRANCH_NAMES:
            errors.append(f"{where}: `version` must be a release or a commit, not the branch {version!r}")
    if "where" in source and not is_text_list(source["where"]):
        errors.append(f"{where}: `where` must be a non-empty list of files or commands")


def check_questions(questions, story_ids: set) -> list:
    """The errors in a parsed question file, as text. An empty list means it is valid."""
    if not isinstance(questions, list) or not questions:
        return ["must be a non-empty list of questions"]
    errors: list = []
    ids: set = set()
    for i, entry in enumerate(questions):
        if not isinstance(entry, dict):
            errors.append(f"question #{i + 1}: is not a mapping")
            continue
        entry_id = entry.get("id")
        where = entry_id if isinstance(entry_id, str) and entry_id else f"question #{i + 1}"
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

        if "question" in entry:
            question = entry["question"]
            if not is_text(question):
                errors.append(f"{where}: `question` must be non-empty text")
            elif not question.strip().endswith("?"):
                errors.append(f"{where}: `question` must be one question, ending with `?`")
            elif question.strip().count("?") > 1:
                errors.append(f"{where}: `question` must be one question; split it into two")
        if "notes" in entry and not is_text(entry["notes"]):
            errors.append(f"{where}: `notes` must be non-empty text")
        if "story" in entry and entry["story"] not in story_ids:
            errors.append(f"{where}: `story` names `{entry['story']}`, which is not a story id")
        if "status" in entry and not (isinstance(entry["status"], str) and entry["status"] in STATUSES):
            errors.append(f"{where}: `status` must be one of {sorted(STATUSES)}, got {entry['status']!r}")

        if "facts" in entry:
            facts = entry["facts"]
            if not is_text_list(facts):
                errors.append(f"{where}: `facts` must be a non-empty list of statements")
            elif len(facts) > MAX_FACTS:
                errors.append(f"{where}: {len(facts)} facts; keep to {MAX_FACTS} or split the question")
        if "checked_against" in entry:
            sources = entry["checked_against"]
            if not isinstance(sources, list) or not sources:
                errors.append(f"{where}: `checked_against` must be a non-empty list")
            else:
                for source in sources:
                    check_source(source, where, errors)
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


def story_ids() -> set:
    ids: set = set()
    for name in STORY_FILES:
        stories = load(ROOT / name)
        if isinstance(stories, list):
            ids |= {s["id"] for s in stories if isinstance(s, dict) and is_text(s.get("id"))}
    return ids


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("file", nargs="?", type=Path, default=ROOT / "docs-questions.yaml")
    args = parser.parse_args()
    questions = load(args.file)
    if questions is None:
        return 1
    errors = check_questions(questions, story_ids())
    for error in errors:
        print(f"error: {args.file.name}: {error}")
    entries = [q for q in questions if isinstance(q, dict)] if isinstance(questions, list) else []
    current = sum(1 for q in entries if q.get("status") == "current")
    print(f"{len(entries)} questions checked ({current} current), {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
