# User stories

Who uses the Chap modeling platform and the climate data tools, and what they
need to be able to do. One place for the whole team, kept apart from the
product repos so a story can span several of them and be edited without a
release.

The stories are read by tools, so they are YAML with a fixed format. The
`docs-review` plugin in
[dhis2-chap/claude-plugins](https://github.com/dhis2-chap/claude-plugins)
walks the most important stories (those that are `primary` and `current`, see
"Where a story stands") through the docs as that reader and reports where they
get stuck.

The repo also holds the team's terminology, `terminology.yaml`: the names we
use for Chap and its parts and what we mean by the words we use about models
and evaluation. See "Terminology" below.

It holds the team's principles too, `principles.yaml`: what the team has
decided and what it holds to be right, such as that a model score means
nothing without a baseline. See "Principles" below.

And it holds the docs question set, `docs-questions.yaml`: questions a reader
of our stories would ask, each with the facts a correct answer holds. It is
used to measure what the docs answer. See "Docs questions" below.

## Files

One file per domain. Each team owns its file.

| File | Domain |
|------|--------|
| `modeling.yaml` | modeling platform: chap-core, chapkit, SDKs, model examples |
| `modeling-app.yaml` | people using the Modeling App in a country: setting up evaluations, judging them |
| `climate-data.yaml` | climate data: open-geo-service, climate-tools, Climate app (only open-geo-service so far) |
| `cross-domain.yaml` | stories that span domains, for example setting up open-geo-service and chap-core together; owned by both teams |

Add a file when a new domain does not fit any of these.

## Format

Each file is a list of stories:

```yaml
- id: newcomer-first-eval            # unique across all files, kebab-case, never reused
  reader: newcomer-model-developer   # who: a key from readers.yaml
  goal: get a first model running and evaluated with `chap eval`
  why: ...                           # optional: what the reader gets from reaching the goal
  context: ...                       # optional: what the reader already has and knows
  status: current                    # current, planned or proposed
  need: observed                     # optional: plausible (default) or observed
  importance: primary                # optional: secondary (default) or primary
  starts_at:                         # where the reader starts, in order
    - url: https://chap.dhis2.org    # the front page of our docs, or
    - repo: dhis2-chap/chap-core     # a repo on GitHub, as org/name
  done_when:                         # checkable outcomes
    - ...
  jira: [CLIM-374]                   # optional: the Jira issue describing this reader
  notes: >-                          # optional: context for the team, free text
    why this story is here, what is still open, how to read it
```

A new story needs only `id`, `reader`, `goal` and `status`. A story that may be
wrong or imprecise is better than no story: stories are always under
development, and anyone can rewrite or delete one.

- `id` is how tools and tests refer to a story. Do not rename one; add a new
  story and delete the old one instead. Never reuse the `id` of a deleted
  story for another story.
- `goal` is one sentence. If a story needs more than one goal, split it.
- `why` is one clause on what the reader gets from reaching the goal, or what
  goes wrong today without it. Optional: leave it out when the goal says it
  already. Tools read it to judge whether a reader has really reached the
  goal; the full background stays in Jira.
- `context` says what the reader already has and knows when they start, for
  example "has a DHIS2 instance", "knows R, not Docker" or "at a workshop with
  a trainer". Optional. Tools read it, so it belongs here rather than in
  `notes`.
- `done_when` lists what must be true when the reader has reached the goal,
  as outcomes someone can check, not steps. For example, for a scheduled
  import: "values for yesterday are in DHIS2 for every org unit" and "the
  import runs again the next night without manual steps". Without it, the
  goal sentence is the only test. docs-review counts a story as reached only
  when every item holds. Required for stories that are `primary` and
  `current`.
- `status`, `need` and `importance` say where the story stands; see "Where a
  story stands" below.
- `starts_at` is where the reader starts, and that is a place we can expect
  them to find on their own: the front page of our docs, as `url`
  (`https://chap.dhis2.org` for Chap, `https://open-geo-service.dhis2.org`
  for GeoService), or a repo on GitHub, as `repo`. Most stories start at one
  of these, not at a page inside the docs: a reader does not know our pages,
  and finding the right one is part of what the story tests. So a story does
  not say which pages belong to it; they change often. For the rare reader
  who does start at one file, add `path` to a `repo` entry: a file or
  directory on the default branch. `starts_at` is required for stories that
  are `primary` and `current`. For other stories it may be empty or left out
  when nobody knows yet where the reader starts.
- `jira` lists Jira issues with background for the story, such as the older
  persona issues (now closed) or the epic that builds it. Optional. This file
  holds what can be checked, plus the one-line `why`.
- `notes` is free text for the team: where the story came from, what is
  still undecided, and anything a reader of the YAML should know. Tools ignore
  it. Keep it to a few sentences; longer discussion goes in Jira. It is
  required for `proposed` stories (say who asked for the story and what you
  are unsure about) and for `need: observed` (say what was seen). No names of
  people; this repo is public.

## Where a story stands

Three fields say where a story stands. They answer three different questions,
and each can be set without the others.

| Field | The question it answers | Values | Left out |
|-------|-------------------------|--------|----------|
| `status` | Do we support this? | `current`: we mean to support it today. `planned`: we think we will support it. `proposed`: the author is unsure about the story and wants someone else to look at it. | required |
| `need` | Do we know that someone needs this? | `plausible`: we believe someone does. `observed`: we have seen someone who does. | `plausible` |
| `importance` | How much does it matter? | `primary`: one of the few stories that matter most. `secondary`: a small group of users, or a side path. | `secondary` |

`status` is about us and `need` is about the user, so every combination means
something. A story that is `planned` and `observed` is a strong argument for
the roadmap. One that is `current` and `plausible` is something we built
without knowing that anyone needs it.

- **`status`.** A story is not closed when it works; it stays `current` for as
  long as we mean to support it. Change a story from `planned` to `current`
  when the work that makes it true is done. `current` says what we want a
  reader to be able to do today, not that the docs are complete: a story may
  fail the docs review on a missing or wrong page and still be `current`, and
  the gap is then something to fix. The Learn pages in the Modeling App count
  as docs. `proposed` is never required: a
  story can go in as `current` or `planned` at once, and anyone who has looked
  at a `proposed` story can change it to one of those. A `proposed` story needs
  `notes` saying who asked for it and what the author is unsure about.
- **`need`.** Set `observed` when there is something to point to: a
  participant at a workshop, a request from a country, a support question. Say
  what was seen in `notes`, which is required then. Anyone can set `observed`
  for now.
- **`importance`.** We aim for at most twenty `primary` stories. Anyone can
  mark a story `primary`. Two people then look over the primary ones, each on
  their own, and what they disagree on is taken to a team meeting. A story
  that is `primary` and `current` is one we hold ourselves to: it must
  have `starts_at` and `done_when`, and tools that check stories, such as
  docs-review and tests, use only these stories. Everything else is there to
  describe who we think our users are, and costs nothing to keep.

For example, a story that someone on the team believes in but has not seen:

```yaml
- id: analyst-export-harmonised-dataset
  reader: analyst
  goal: export the dataset the Modeling App would send to a model
  status: planned
```

It is `plausible` and `secondary`, because neither field is set. If a country
later asks for it, add `need: observed` and a `notes` line saying so.

## Readers

`readers.yaml` lists the readers the stories are written for: a key, a name,
one line of description, and the evidence the description rests on (Jira
persona issues, meeting notes). There are ten readers, and `reader` in a story
is one of the keys. What is special about the person in one story, for example
"has no machine learning background", goes in that story's `context`. To add a
reader, add it to `readers.yaml` in the same change as the story that needs
it.

## Terminology

`terminology.yaml` is the one source for the team's terms. It is public so
that anyone can read it and other code can fetch it. To look up a word, search
the file for it: every name a term goes by is in its `term`, `aliases` or
`avoid`.

```yaml
- id: backtest                 # unique, kebab-case, never renamed
  term: Backtest               # the name as we write it
  group: Evaluation            # Products, Models, Evaluation or Model Marketplace
  status: current              # current or proposed
  definition: >-               # one or two short, plain sentences
    Go back in the historical data, let a model forecast ahead from there, and
    compare with what was reported.
  note: One specific way to evaluate a model.   # optional: one short remark shown with the definition
  details: >-                  # optional: the longer working definition
    Testing a model on historical data by repeatedly pretending to stand at
    different points in the past, ...
  aliases: [backtesting, retrospective validation]   # optional: other names and forms of the same thing
  avoid: [...]                 # optional: names we do not use for it, such as "CHAP" for Chap
  see_also: [evaluation, hindcast]                   # optional: ids of related terms
```

- `id` is how code refers to a term. Do not rename one, and do not delete a
  term without checking who shows it (see "Who reads it").
- `definition` is what glossaries show, word for word, to people who are new to
  the subject, such as a district health officer. Keep it to one or two short
  sentences without jargon. `note` is shown right after it: another name the
  reader will meet, or how the term relates to its neighbour.
- `details` is for people who write about Chap or build it: the fuller working
  definition, how the word is used in the code, known mix-ups. No names of
  people, meetings or internal documents; this file is public.
- `term` is the name we write. `aliases` are other names the same thing is
  found under: old names, names in the code, other forms. `avoid` holds names
  we do not use at all. A lookup searches all three. A name leads to one term
  only, so it cannot be listed under two. A word with several
  senses gets its own entry that names the senses and points to them with
  `see_also`, as `model` and `template` do.
- `group` is one of the four groups. To add a group, add it to `GROUPS` in
  `check_terminology.py`, and tell the repos under "Who reads it": each has
  its own copy of these checks and refuses a group it does not know.
- `status` is `current` for a term the team uses as written here, and
  `proposed` for an entry the team has not gone through yet. A `proposed` entry
  is the best wording so far and may change.

### Who reads it

Each of these keeps a copy of the file and updates it automatically, so a
change here reaches them within a day:

| Repo | What it does with the terms |
|------|-----------------------------|
| [dhis2-chap/chap-core](https://github.com/dhis2-chap/chap-core) | serves them from its REST API, to look up one term or fetch them all (pull request [#911](https://github.com/dhis2-chap/chap-core/pull/911), a draft as of 2026-11-20) |
| dhis2-chap/learning-material | shows the terms about models and evaluation on its [glossary page](https://chap-sandbox.dhis2.org/learning-material/guides/glossary/), picked by `id` |
| dhis2-chap/chap-first-brain | the team's knowledge base; AI agents look terms up there before they write |

To use the terms somewhere else, fetch
`https://raw.githubusercontent.com/dhis2-chap/user-stories/main/terminology.yaml`
and keep a copy, rather than writing the definitions again. Check what you
fetched before you replace your copy (`python3 check_terminology.py <file>`
does it), so that a broken file here never replaces a good copy.

### Proposing a change to a term

- **Pull request**, for a concrete change. To change a term, edit its entry
  and say in the pull request why, and who asked for it. To add a term, add an
  entry with a new `id` and `status: proposed`. Run `check_terminology.py`
  first. One term, or one group of terms that belong together, per pull
  request.
- **Issue**, for a word that is used in two ways, a definition that reads
  wrong, or a term that is missing, when you do not have the wording yet. Say
  where you met the word and what was unclear.

The team goes through proposals at its team meeting, as for stories. An
accepted term gets `status: current`. A term the team drops is deleted, after
checking that no page shows it.

## Principles

`principles.yaml` is the one source for what the team holds to be right. A
principle is a decision the team has made or something it believes, for
example how a model should be evaluated. No field separates the two. The file
is public so that anyone can read it and other code can fetch it.

```yaml
- id: score-needs-baseline       # unique, kebab-case, never renamed or reused
  principle: A model score means nothing without a baseline.   # one sentence
  details: >-                    # optional: what the sentence means in practice
    Every evaluation is read against the built-in baselines, and a model that
    does not beat them should not go into a prediction setup.
  group: Models and evaluation   # one of the three groups
  about: [evaluation, baseline-model, prediction-setup]   # optional: ids of the terms it is about
  status: current                # current or proposed
  jira: [CLIM-1298]              # optional: CLIM issues with the background
```

- `principle` is one sentence that can be quoted word for word. `details` says
  what it means in practice and where it stops applying.
- `status` is `current` for a principle the team holds to, and `proposed` for
  one that someone has put forward. **Only `current` principles carry weight.**
  Tools and AI agents check drafts, issues and docs against the `current`
  ones. A `proposed` principle may be wrong: nothing is checked against it,
  and nobody cites it as the team's view.
- `about` lists the ids of the terms in `terminology.yaml` that the principle
  is about. That is how to find what the team holds about a subject: every
  principle with `evaluation` in `about` is part of how we think evaluation
  should be done. A subject is not a thing of its own in this repo.
- `group` is one of "Countries and ownership", "Models and evaluation" and
  "Platform and model development". To add a group, add it to `GROUPS` in
  `check_principles.py`.
- `jira` lists CLIM issues that hold the background. A principle does not need
  a source: the git history says who wrote it and when, and the commit message
  says why.
- **The file is public.** No names of people, meetings or partner
  organisations, no internal documents and no links to the roadmap project in
  it.
- `id` is how tools and other texts refer to a principle. Do not rename one,
  and never reuse the `id` of a deleted principle.

### Changing a principle

Anyone on the team can add a principle, change one or set it to `current`,
without asking first: edit the file and push to `main`, or open a pull request
when you want someone to look. Say in the commit message why. Run
`check_principles.py` before you push. Use `proposed` when you are unsure
whether the team agrees. A principle the team no longer holds is deleted. The
team may ask for review of `current` principles later; for now it is as light
as for stories.

### Who reads it

dhis2-chap/chap-first-brain, the team's knowledge base, keeps a copy and
updates it automatically, within minutes in working hours and within a few
hours otherwise. AI agents look the principles up there before they state a
team position. To use the principles somewhere else, fetch
`https://raw.githubusercontent.com/dhis2-chap/user-stories/main/principles.yaml`.
A reader should ignore fields and groups it does not know, so that one can be
added here without breaking it. Only `check_principles.py` in this repo is
strict about them.

## Docs questions

`docs-questions.yaml` is the docs question set: questions a reader of our
stories would ask, each with the facts a correct answer holds. A tool lets an
AI agent answer every question from the docs alone and compares the answer
with the facts. Each question ends in one of three outcomes:

- **correct**: the docs gave an answer that holds every fact.
- **not found**: the docs did not answer the question, or only part of it.
- **wrong**: the docs gave an answer that contradicts a fact.

Run before and after a round of docs work, the question set shows whether the
docs got better at what readers ask. The tool is being built as part of the
`docs-review` plugin in
[dhis2-chap/claude-plugins](https://github.com/dhis2-chap/claude-plugins).

```yaml
- id: eval-default-backtest      # unique, kebab-case, never renamed or reused
  question: How many splits and how long a forecast does `chap eval` use when I give no backtest options?
  story: newcomer-first-eval     # optional: the id of the story the question belongs to
  facts:                         # what a correct answer says, one statement each
    - 7 train/test splits.
    - A forecast of 3 periods at each split.
    - The splits are 1 period apart.
  checked_against:               # where the facts were checked
    - repo: dhis2-chap/chap-core # a repo on GitHub, as org/name
      version: v2.9.0            # a release, or a commit when the repo has no releases
      where: [chap_core/cli_endpoints/_args.py, "chap eval --help"]   # optional: files or commands
  status: proposed               # proposed or current
  notes: >-                      # optional: context for the team, free text
    why the question is here, what is still unsure
```

- **The facts come from the software, never from the docs**: the code,
  `--help`, a schema, what is released. A fact copied from a docs page would
  only test that the docs agree with themselves. For the same reason, write
  the question from the story (its `goal` and `done_when`), not from a page.
- `question` is one question, in the words of a reader who has that goal and
  does not know our pages. It does not name a docs page.
- `facts` are short statements, each of which an answer either holds or does
  not. Keep to what a correct answer must say, at most six. An answer may say
  more. A question that needs more facts is two questions.
- `story` is the id of the story the question belongs to. A question without
  a story is allowed, for something readers ask that no story covers.
- `checked_against` says which repo and which version the facts were checked
  against, so that it is clear when they need checking again. `version` is a
  release or a commit, never a branch. `where` lists the files or commands the
  facts were read from. Check against the version the docs describe: docs built
  from the default branch can describe what is not released yet. When a run
  says `wrong`, first check that the fact still holds there.
- `status` is `proposed` for a question someone has written, and `current`
  when a person has checked its facts against the software. **Only `current`
  questions are run.** An AI agent may write `proposed` questions; a person
  sets `current`. A `proposed` question may hold a wrong fact.
- A question the docs cannot answer today is a good question. Do not remove
  or reword a question because the docs fail it. Remove it when readers no
  longer ask it, and correct its facts when the software changes.
- `id` is how results from different runs are compared. Do not rename one, and
  never reuse the `id` of a deleted question.
- **The file is public.** No names of people, meetings or partner
  organisations in it.

### Adding and approving a question

Anyone on the team can add a question: edit the file and push to `main`, or
open a pull request when you want someone to look. To approve a `proposed`
question, open the places in `where` at that version, check every fact, and
set `status: current`. Run `check_questions.py` before you push.

## Checks

`check_questions.py` checks `docs-questions.yaml` against the rules above:
required fields, kebab-case unique ids, one question per entry, at most six
facts, valid statuses, that every `story` names a story, and that every
`checked_against` entry has a repo and a version that is not a branch.

`check_principles.py` checks `principles.yaml` against the rules above:
required fields, kebab-case unique ids, valid groups and statuses, that every
`about` names a term in `terminology.yaml`, that `jira` holds CLIM keys, that
`principle` is one sentence, and that no text names an issue in the roadmap
project.

`check_terminology.py` checks `terminology.yaml` against the rules above:
required fields, kebab-case unique ids, valid groups and statuses, that no name
leads to two terms, and that every `see_also` names a term.

`check_stories.py` checks the story files against the rules above: required
fields, kebab-case unique ids, one-sentence goals, valid values for `status`,
`need` and `importance`, `starts_at` and `done_when` on every story that is
`primary` and `current`, `notes` on every `proposed` story and every story
with `need: observed`, and the shapes of `starts_at`, `done_when` and `jira`.
It also lists the primary stories, with a note when there are more than twenty.

All four run in CI on every push and pull request (`.github/workflows/check.yml`),
together with `editor.py --selftest`, which checks that the editor can read
and rewrite every story file.
To run them locally:

```sh
pip install pyyaml && python3 check_stories.py && python3 check_terminology.py && python3 check_principles.py && python3 check_questions.py
```

## Adding and changing stories

Anyone on the team can add a story or change one, without asking first: edit
the file for its domain and push to `main`, or open a pull request. Nobody has
to approve it. Run `check_stories.py` before you push.

You do not have to write the YAML by hand. `editor.py` is a small editor that
runs on your own machine:

```sh
uv run editor.py
```

It opens a page that lists every story, with search, filters and sorting.
Change `status`, `need` and `importance` in the list, or click a story to
edit all of it in a panel next to the list; add, delete or move a story
between files. It writes to the
YAML files and rewrites only the story you saved. A save is refused, with the
reason shown, when `check_stories.py` would report an error or when the `id`
has been used before. `reader` suggests the keys in `readers.yaml`; the field
accepts other text, and the check then prints a note. Commit and push in the
terminal as usual. Without uv: `pip install pyyaml && python3 editor.py`.

- **Not sure about a story?** Give it `status: proposed` and say in `notes`
  what you are unsure about, or open a pull request and ask someone to look.
- **An idea that is not a story yet**, or a question about an existing story:
  open an issue. No YAML needed: the "Story idea" issue form asks for the
  reader, what they need to do, why, and where the idea came from. Anyone on
  the team can write the story from an idea and close the issue, or close it
  with a reason.
- **Outside the team?** Open an issue or a pull request.

The one thing that is looked over afterwards is which stories are `primary`;
see "Where a story stands".

## Explorer

The stories are published as a website at
https://chap-sandbox.dhis2.org/user-stories/, with search, filters and a view
per reader. The site is in `explorer/` and is built from the YAML here on every
push to `main` that changes a story; see `explorer/README.md`. To edit stories
in the same site on your own machine, run `pnpm install && pnpm editor` in
`explorer/` (needs Node.js 24 and pnpm). Like `editor.py`, it writes to the YAML
files and rewrites only the story you saved; commit and push as usual.

## Status

The rules above are from 2026-12-09; `plan-process-change.md` says what changed
and why. The climate stories are copied from the user stories in
open-geo-service `docs/project_description.md`. The modeling stories were
drafted from the structure of the docs. The Modeling App and cross-domain
stories were added on 2026-11-06 from the capacity-building meeting notes (user
roles in the Modeling App) and from the installation needs.

Still open:

- `done_when` is missing on 11 of the 36 `current` stories (2026-12-11), all
  of them `secondary`. It is required once a story is also `primary`.
- On 2026-12-09 every story that started at a page inside the docs was moved
  to the front page of the docs. Some may start better at a repo, for example
  the stories for contributors to chap-core. The chap-devops and chapkit docs
  are on their own sites, so stories that need them depend on chap.dhis2.org
  linking there.
- `caps-pipeline` was set to `planned` on 2026-11-10 because it had no
  `starts_at`; it goes back to `current` when the CAPS docs exist.
- The Google Doc linked from CLIM-430 was read on 2026-12-11. Most of it is
  covered by stories already here, and telling which models suit the case
  went into `analyst-start-evaluation`. A modeller who wants to see their own
  model in the Modeling App became `modeller-own-model-in-local-app`, which is
  `proposed`: whether we mean to support it is open.
