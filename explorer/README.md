# Story explorer

A website for the stories in this repository, published at
[Chap sandbox / User stories](https://chap-sandbox.dhis2.org/user-stories/). It
reads the YAML files one folder up; this folder holds only the website.

```
user-stories/
  modeling.yaml, readers.yaml, …   the stories (the explorer reads these)
  explorer/                         this website
  .github/workflows/explorer.yml    builds and publishes it
```

## How a change reaches the site

1. Someone changes a story, by hand, with `editor.py` or with `pnpm editor`
   (below), and pushes to `main` or merges a pull request.
2. [explorer.yml](../.github/workflows/explorer.yml) tests the explorer, builds
   the site from the YAML at that commit and copies it to the Sandbox.
3. The site shows the new stories a few minutes after the push. The commit it
   was built from is at
   [deployment.json](https://chap-sandbox.dhis2.org/user-stories/deployment.json)
   and under "About these stories" on the site.

A pull request runs the same tests and build without publishing, so a change
that would break the site shows up before it is merged.

## Edit stories in the explorer

```sh
cd explorer
pnpm install
pnpm editor
```

Open http://127.0.0.1:3043. It is the same site, reading the YAML in this
repository on every load, with an **Edit story** button on each story and a
**New story** button. Saving writes the story to its YAML file, and the terminal
prints the path of every file it writes. Commit and push with git as usual.

The explorer writes YAML exactly as `editor.py` does: only the saved story is
rewritten, and comments and every other story stay byte for byte as they were.
The tests check this against `editor.py` for every story. A save that breaks
the rules in the repository README is refused, with the reason. See
[local editing](docs/local-editing.md).

## Work on the explorer

```sh
pnpm dev        # http://127.0.0.1:3042, read only
pnpm test
pnpm typecheck
pnpm build      # static site in out/; NEXT_PUBLIC_BASE_PATH=/user-stories for the Sandbox
```

Next.js 16, React 19, TypeScript, Tailwind 4 and Phosphor icons, following
[Devotta's app-template](https://github.com/dev-otta/app-template). The design
follows the Chap learning material and Chap Blocks: see
[design references](docs/design.md). The tests use the small, fixed story files
in `tests/fixtures/`, plus checks of the real files in this repository.
Publishing is described in [hosting](docs/hosting.md).

The labels current/planned/proposed describe intent, not verified software
availability. Plausible needs are assumptions. Outcomes are success criteria,
not a checklist of completed work.

The explorer was first developed in
[dhis2-chap/user-story-explorer](https://github.com/dhis2-chap/user-story-explorer),
which holds its earlier history.
