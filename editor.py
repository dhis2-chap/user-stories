#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml"]
# ///
"""A local editor for the story files.

Run from the repo root: uv run editor.py (or python3 editor.py with PyYAML
installed). It serves editor.html on localhost and writes straight to the YAML
files; commit and push in the terminal as usual.

Only the story that is saved is rewritten. Everything else in the file,
comments included, is left byte for byte as it was. A save is refused when
check_stories.py would report an error for the story.

python3 editor.py --selftest checks that every story file can be taken apart
and put together unchanged, and that every story survives being rewritten.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import textwrap
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import yaml

import check_stories
from check_stories import IMPORTANCES, MAX_PRIMARY, NEEDS, ROOT, STATUSES, STORY_FILES

WIDTH = 80
FIELD_ORDER = [
    "id", "reader", "goal", "why", "context", "status", "need", "importance",
    "starts_at", "done_when", "jira", "notes",
]
TEXT_FIELDS = ["reader", "goal", "why", "context", "notes"]
DEFAULTS = {"need": "plausible", "importance": "secondary"}
ID_COMMENT_RE = re.compile(r"^- id:\s*\S+\s+(#.*)$")


# --- Reading: a file is a header, then one block of lines per story ---------


class Block:
    """One story as it stands in the file: its lines, and what follows it."""

    def __init__(self, body: str, tail: str):
        self.body = body  # the story's own lines
        self.tail = tail  # blank lines and comments between it and the next story
        self.story = yaml.safe_load(body)[0]


def split_file(text: str):
    """Split a story file into its header and its story blocks."""
    lines = text.splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if line.startswith("- ")]
    if not starts:
        return text, []
    header = "".join(lines[: starts[0]])
    blocks = []
    for n, start in enumerate(starts):
        end = starts[n + 1] if n + 1 < len(starts) else len(lines)
        cut = end
        while cut > start + 1 and (lines[cut - 1].strip() == "" or lines[cut - 1].startswith("#")):
            cut -= 1
        blocks.append(Block("".join(lines[start:cut]), "".join(lines[cut:end])))
    return header, blocks


def join_file(header: str, blocks) -> str:
    text = header + "".join(block.body + block.tail for block in blocks)
    return text.rstrip("\n") + "\n"


def read_file(name: str):
    return split_file((ROOT / name).read_text())


def write_file(name: str, header: str, blocks) -> None:
    path = ROOT / name
    tmp = path.with_suffix(".yaml.tmp")
    tmp.write_text(join_file(header, blocks))
    os.replace(tmp, path)


# --- Writing: one story as YAML, in the style the files already use ---------


def inline(text: str) -> str:
    """The text as a one-line YAML scalar, quoted only when it has to be."""
    dumped = yaml.safe_dump(text, width=float("inf"), allow_unicode=True)
    return dumped.removesuffix("\n").removesuffix("\n...")


def scalar(text: str, prefix: str, indent: int) -> str:
    """`prefix` followed by the text: on one line when it fits, else folded."""
    text = text.strip()
    pad = " " * indent
    if "\n" in text:
        body = "\n".join(pad + line if line else "" for line in text.split("\n"))
        out = f"{prefix}|-\n{body}\n"
    elif len(prefix) + len(inline(text)) <= WIDTH:
        out = f"{prefix}{inline(text)}\n"
    else:
        wrapped = textwrap.wrap(text, WIDTH - indent, break_long_words=False, break_on_hyphens=False)
        out = f"{prefix}>-\n" + "".join(f"{pad}{line}\n" for line in wrapped)
    # Folding can change odd text (double spaces, a word longer than a line): quote it then.
    key = "k: " if prefix.endswith(": ") else "- "
    probe = yaml.safe_load(key + out[len(prefix):])
    value = probe["k"] if isinstance(probe, dict) else probe[0]
    if value != text:
        out = f"{prefix}{json.dumps(text, ensure_ascii=False)}\n"
    return out


def key_order(story: dict, old_keys=()) -> list:
    """Fields the story had keep their order; new ones go where FIELD_ORDER puts them."""
    rank = {key: i for i, key in enumerate(FIELD_ORDER)}
    order = [key for key in old_keys if key in story and key != "id"]
    for key in sorted((k for k in story if k not in order and k != "id"), key=lambda k: rank.get(k, 99)):
        later = [i for i, k in enumerate(order) if rank.get(k, 99) > rank.get(key, 99)]
        order.insert(later[0] if later else len(order), key)
    return ["id"] + order


def render(story: dict, id_comment: str = "", old_keys=()) -> str:
    """One story as YAML text, starting with `- id:`."""
    out = []
    for key in key_order(story, old_keys):
        value = story[key]
        lead = "- " if key == "id" else "  "
        if key == "id":
            out.append(f"- id: {inline(value)}{'  ' + id_comment if id_comment else ''}\n")
        elif key == "starts_at":
            out.append("  starts_at:\n")
            for entry in value:
                # An entry is `url`, or `repo` with an optional `path`.
                for n, field in enumerate(k for k in ("url", "repo", "path") if k in entry):
                    out.append(scalar(entry[field], f"    {'- ' if n == 0 else '  '}{field}: ", 8))
        elif key == "done_when":
            out.append("  done_when:\n")
            out.extend(scalar(item, "    - ", 6) for item in value)
        elif key == "jira":
            out.append(f"  jira: [{', '.join(value)}]\n")
        elif isinstance(value, str):
            out.append(scalar(value, f"{lead}{key}: ", 4))
        else:
            dumped = yaml.safe_dump({key: value}, width=WIDTH, allow_unicode=True)
            out.append(textwrap.indent(dumped, "  "))
    text = "".join(out)
    if yaml.safe_load(text) != [story]:
        raise ValueError(f"could not write story {story.get('id')!r} as YAML")
    return text


def clean(raw: dict) -> dict:
    """The story the browser sent, with empty fields and default values left out."""
    story = {}
    for key, value in raw.items():
        if isinstance(value, str):
            value = value.strip()
        if key in ("starts_at", "done_when", "jira") and isinstance(value, list):
            if key == "starts_at":
                value = [
                    {k: v.strip() for k, v in entry.items() if isinstance(v, str) and v.strip()}
                    for entry in value
                    if isinstance(entry, dict) and any(str(v).strip() for v in entry.values())
                ]
            else:
                value = [item.strip() for item in value if isinstance(item, str) and item.strip()]
        if value in ("", None, []) or DEFAULTS.get(key) == value:
            continue
        story[key] = value
    return story


# --- The state the page shows, and the changes it can ask for ---------------


def load_all() -> dict:
    return {name: read_file(name) for name in STORY_FILES if (ROOT / name).exists()}


def git(*args: str) -> str:
    try:
        done = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return ""
    return done.stdout if done.returncode == 0 else ""


def used_before(story_id: str) -> bool:
    """True when a story that is gone from the last commit had this id."""
    pattern = f"^- id: {re.escape(story_id)}( |$)"
    in_history = git("log", "--all", "--format=%h", "-n", "1", "-G", pattern, "--", *STORY_FILES).strip()
    in_head = git("grep", "-E", pattern, "HEAD", "--", *STORY_FILES).strip()
    return bool(in_history) and not in_head


def state() -> dict:
    files = load_all()
    stories, seen, primary = [], {}, []
    for name, (_, blocks) in files.items():
        for block in blocks:
            story = block.story
            errors: list = []
            where = "story"
            check_stories.check_story(story, where, errors)
            story_id = story.get("id") if isinstance(story, dict) else None
            if story_id in seen:
                errors.append(f"{where}: duplicate id, also in {seen[story_id]}")
            seen[story_id] = name
            if isinstance(story, dict) and story.get("importance") == "primary":
                primary.append(story_id)
            stories.append({
                "file": name,
                "story": story,
                "errors": [e.removeprefix(f"{where}: ") for e in errors],
            })
    readers_path = ROOT / "readers.yaml"
    readers = yaml.safe_load(readers_path.read_text()) if readers_path.exists() else []
    changed = [line[3:] for line in git("status", "--porcelain").splitlines() if line[3:] in STORY_FILES]
    return {
        "files": list(files),
        "stories": stories,
        "readers": readers or [],
        "primary": primary,
        "max_primary": MAX_PRIMARY,
        "choices": {
            "status": sorted(STATUSES),
            "need": sorted(NEEDS),
            "importance": sorted(IMPORTANCES, key=lambda v: v != "primary"),
        },
        "changed": changed,
    }


class Refused(Exception):
    def __init__(self, errors):
        super().__init__("; ".join(errors))
        self.errors = errors


def find(files: dict, story_id: str):
    for name, (_, blocks) in files.items():
        for i, block in enumerate(blocks):
            if block.story.get("id") == story_id:
                return name, i
    return None, None


def remove_block(blocks: list, i: int) -> None:
    gone = blocks.pop(i)
    comments = "".join(line for line in gone.tail.splitlines(keepends=True) if line.startswith("#"))
    if comments and i > 0:  # a comment after a deleted story stays, after the story before it
        blocks[i - 1].tail = blocks[i - 1].tail.rstrip("\n") + "\n\n" + comments + "\n"


def save_story(payload: dict) -> None:
    """Add a story, or replace the one whose id is `original_id`."""
    target = payload.get("file")
    original_id = payload.get("original_id")
    story = clean(payload.get("story") or {})
    if target not in STORY_FILES:
        raise Refused([f"unknown file {target!r}"])

    errors: list = []
    check_stories.check_story(story, "story", errors)
    errors = [e.removeprefix("story: ") for e in errors]

    files = load_all()
    story_id = story.get("id")
    old_file, old_index = find(files, original_id) if original_id else (None, None)
    if original_id and old_file is None:
        errors.append(f"no story with id {original_id!r} in the files any more; reload the page")
    if isinstance(story_id, str) and story_id != original_id:
        other, _ = find(files, story_id)
        if other:
            errors.append(f"the id `{story_id}` is already used in {other}")
        elif used_before(story_id):
            errors.append(f"the id `{story_id}` belonged to a story that was deleted; ids are never reused")
    if errors:
        raise Refused(errors)

    if old_file is None:
        header, blocks = files[target]
        if blocks and not blocks[-1].tail.strip("\n"):
            blocks[-1].tail = "\n"
        blocks.append(Block(render(story), ""))
        write_file(target, header, blocks)
        return

    header, blocks = files[old_file]
    old = blocks[old_index]
    if story == old.story and target == old_file:
        return
    match = ID_COMMENT_RE.match(old.body.splitlines()[0])
    body = render(story, match.group(1) if match else "", list(old.story))
    if target == old_file:
        old.body, old.story = body, story
        write_file(old_file, header, blocks)
        return
    remove_block(blocks, old_index)
    write_file(old_file, header, blocks)
    header, blocks = files[target]
    if blocks and not blocks[-1].tail.strip("\n"):
        blocks[-1].tail = "\n"
    blocks.append(Block(body, ""))
    write_file(target, header, blocks)


def delete_story(payload: dict) -> None:
    files = load_all()
    name, i = find(files, payload.get("id"))
    if name is None:
        raise Refused([f"no story with id {payload.get('id')!r}; reload the page"])
    header, blocks = files[name]
    remove_block(blocks, i)
    write_file(name, header, blocks)


# --- The server -------------------------------------------------------------


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # keep the terminal quiet
        pass

    def reply(self, code: int, body, content_type: str = "application/json") -> None:
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def local(self) -> bool:
        """Only this machine's own page may talk to the server."""
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        origin = self.headers.get("Origin")
        port = self.server.server_address[1]
        allowed = {f"http://{h}:{port}" for h in ("localhost", "127.0.0.1")}
        return host in ("localhost", "127.0.0.1") and (origin is None or origin in allowed)

    def do_GET(self):
        if not self.local():
            return self.reply(403, {"errors": ["not local"]})
        if self.path in ("/", "/index.html"):
            return self.reply(200, (ROOT / "editor.html").read_bytes(), "text/html; charset=utf-8")
        if self.path == "/api/state":
            return self.reply(200, state())
        self.reply(404, {"errors": ["not found"]})

    def do_POST(self):
        if not self.local() or self.headers.get("Content-Type") != "application/json":
            return self.reply(403, {"errors": ["not local"]})
        actions = {"/api/story": save_story, "/api/delete": delete_story}
        action = actions.get(self.path)
        if action is None:
            return self.reply(404, {"errors": ["not found"]})
        try:
            payload = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)))
            action(payload)
        except Refused as refused:
            return self.reply(400, {"errors": refused.errors})
        except (ValueError, KeyError, TypeError, AttributeError) as error:
            return self.reply(400, {"errors": [f"could not save: {error}"]})
        self.reply(200, state())


def selftest() -> int:
    failures = 0
    restyled = []
    for name in STORY_FILES:
        text = (ROOT / name).read_text()
        header, blocks = split_file(text)
        if join_file(header, blocks) != text:
            print(f"error: {name}: taking the file apart and joining it changes it")
            failures += 1
        if [b.story for b in blocks] != yaml.safe_load(text):
            print(f"error: {name}: the blocks do not hold the same stories as the file")
            failures += 1
        for block in blocks:
            match = ID_COMMENT_RE.match(block.body.splitlines()[0])
            try:
                written = render(clean(block.story), match.group(1) if match else "", list(block.story))
            except ValueError as error:
                print(f"error: {name}: {error}")
                failures += 1
                continue
            if written != block.body:
                restyled.append(f"{name}: {block.story.get('id')}")
    if restyled:
        print(f"note: {len(restyled)} stories would be re-wrapped the first time they are saved:")
        for item in restyled:
            print(f"  - {item}")
    print(f"editor selftest: {failures} error(s)")
    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Local editor for the story files.")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true", help="do not open the page")
    parser.add_argument("--selftest", action="store_true", help="check the reading and writing, then exit")
    args = parser.parse_args()
    if args.selftest:
        return selftest()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    url = f"http://localhost:{args.port}/"
    print(f"Story editor at {url} (Ctrl+C to stop). It writes to the YAML files in {ROOT}.")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
