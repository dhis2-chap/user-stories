// A small, fixed set of story files for the tests, so that they do not change
// when the stories in this repository do. tests/repository.test.ts checks the
// real files.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { buildCatalog } from "../src/data/catalog.ts";
import { SOURCE_FILES } from "../src/data/types.ts";

export const fixtureDir = fileURLToPath(
  new URL("./fixtures/", import.meta.url),
);

export const fixtureSources: Record<string, string> = Object.fromEntries(
  SOURCE_FILES.map((file) => [
    file,
    readFileSync(`${fixtureDir}${file}`, "utf8"),
  ]),
);

export const fixtureCatalog = buildCatalog(fixtureSources, {
  repository: "dhis2-chap/user-stories",
  ref: "HEAD",
  commit: "a".repeat(40),
  fetchedAt: "2026-12-14T12:00:00.000Z",
});
