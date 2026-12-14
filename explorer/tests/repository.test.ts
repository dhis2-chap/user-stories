// The story files of this repository, as the site build and `pnpm editor` see them.
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { parse } from "yaml";
import { STORY_FILES } from "../src/data/types.ts";
import { loadLocal } from "../src/lib/local-stories.ts";
import {
  clean,
  idComment,
  joinFile,
  render,
  splitFile,
} from "../src/lib/story-yaml.ts";

const root = fileURLToPath(new URL("../../", import.meta.url));
const read = (file: string) => readFileSync(`${root}${file}`, "utf8");

function editorRendering(): Record<string, string> {
  const out: Record<string, string> = {};
  for (const file of STORY_FILES) {
    for (const entry of splitFile(read(file)).blocks) {
      out[`${file}:${entry.story.id}`] = render(
        clean(entry.story),
        idComment(entry),
        Object.keys(entry.story),
      );
    }
  }
  return out;
}

test("the story files make a valid catalog", async () => {
  const state = await loadLocal(root);
  assert.ok(state.ok, state.ok ? "" : state.error);
  assert.ok(state.catalog.stories.length > 0);
});

test("every story file can be taken apart and put together unchanged", () => {
  for (const file of STORY_FILES) {
    const text = read(file);
    assert.equal(joinFile(splitFile(text)), text, file);
  }
});

test("every story is rewritten to the same values", () => {
  for (const file of STORY_FILES) {
    for (const entry of splitFile(read(file)).blocks) {
      const text = render(
        clean(entry.story),
        idComment(entry),
        Object.keys(entry.story),
      );
      assert.deepEqual(
        parse(text, { version: "1.1" }),
        [clean(entry.story)],
        String(entry.story.id),
      );
    }
  }
});

// The explorer and editor.py must write the same YAML, so that saving a story
// in one and then the other does not change it back and forth.
const python = (() => {
  try {
    execFileSync("python3", ["-c", "import yaml"], { stdio: "ignore" });
    return true;
  } catch {
    return false;
  }
})();

test(
  "every story is written exactly as editor.py writes it",
  { skip: !python && "needs python3 with PyYAML" },
  () => {
    const script = `
import json, sys
sys.path.insert(0, ${JSON.stringify(root)})
from editor import split_file, render, clean, ID_COMMENT_RE, ROOT
from check_stories import STORY_FILES
out = {}
for name in STORY_FILES:
    _, blocks = split_file((ROOT / name).read_text())
    for block in blocks:
        match = ID_COMMENT_RE.match(block.body.splitlines()[0])
        out[f"{name}:{block.story['id']}"] = render(clean(block.story), match.group(1) if match else "", list(block.story))
print(json.dumps(out))
`;
    const expected = JSON.parse(
      execFileSync("python3", ["-c", script], { encoding: "utf8" }),
    );
    assert.deepEqual(editorRendering(), expected);
  },
);
