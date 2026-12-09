# User stories: lighter process and three fields

Decided on 2026-12-09, after a review of this repo, Jira and the meeting notes.
Not yet discussed with the whole team. Steps 1, 3, 4 and 5 below were done the
same day; steps 2 and 6 remain. `README.md` holds the rules as they are now.

## Why

The repo has 23 stories and 48 open "Story idea" issues, and almost none of it is
decided. Nobody has the mandate to accept a story, and accepting one is expensive
as the rules stand: a story is "permanent", and a `current` story is a requirement
on the docs. So everything waits for a team meeting that has not happened.

The principle from here on: a story that may be wrong or imprecise is better than
no story. Adding and changing stories must be easy for everyone on the team. More
rules are added when we see they are needed.

## Decisions

1. **Stories are not permanent.** They are always under development and can be
   rewritten or deleted. The one rule that stays: an `id` is never reused for
   another story, because tools and tests refer to it.
2. **Anyone on the team can add or edit a story, without approval** from a second
   person or a team meeting. Pushing to `main` or opening a pull request are both
   fine.
3. **`status` keeps its three values.** `current`: we mean to support this today.
   `planned`: we think we will support it. `proposed` stays as an option, with a
   new meaning: the author is unsure and wants someone else to look at it. It is
   never required.
4. **New field for how sure we are that the need exists:** `plausible` (we believe
   someone needs this) or `observed` (we have seen someone who needs it). Default
   `plausible`. Anyone can set `observed` for now; this will be tightened as the
   process matures.
5. **New field for importance:** `primary` or `secondary` (a small subset of
   users, or a side path). Default `secondary`. We aim for few primary stories.
6. **`starts_at` and `done_when` are required only for stories that are `primary`
   and `current`**, and docs-review runs only on those.
7. **A new story needs only `id`, `reader`, `goal` and `status`.**
8. **No new stories are written as part of this change.** The 48 open story
   ideas are gone through afterwards.

`status` is about us (do we support it), the new certainty field is about the user
(do we know the need is real). Every combination means something: `planned` and
`observed` is the strongest argument for the roadmap, `current` and `plausible` is
something we built without knowing whether anyone needs it.

## Also decided

- **Field names:** `need: plausible | observed` and `importance: primary |
  secondary`. `evidence` was avoided because `readers.yaml` already uses it for a
  list of sources.
- **`need: observed` requires `notes`** saying what was observed (a workshop, a
  request from a country), without names of people, since the repo is public.
  This is the same pattern as `notes` on `proposed` stories today.
- **`proposed` stays a value of `status`**, as today, rather than a separate flag.
  A proposed story then does not say whether it is current or planned until
  someone lifts it. Tools keep skipping it.
- **A cap of ten primary stories**, printed as a note by the check when it is
  exceeded, and the list of primary stories as the one thing the team meeting
  goes through. Without some limit, `primary` loses its meaning.

## Format after the change

```yaml
- id: newcomer-first-eval
  reader: newcomer model developer
  goal: get a first model running and evaluated with `chap eval`
  status: current            # current, planned or proposed
  need: observed             # plausible (default) or observed
  importance: primary        # secondary (default) or primary
  starts_at: [...]           # required when primary and current
  done_when: [...]           # required when primary and current
  notes: >-                  # required when need is observed or status is proposed
    ...
```

## What has to change

### 1. dhis2-chap/user-stories (done 2026-12-09)

- `README.md`
  - Format: add `need` and `importance` with their defaults.
  - Replace "Stories are permanent" with decision 1, and reword the `id` rule: do
    not reuse an id (renaming still means a new id).
  - New meaning of `proposed`; drop "the team has not decided yet" and "deleted if
    the team drops it".
  - `starts_at` and `done_when`: required for primary and current stories only.
  - Rewrite "Proposing a change" as "Adding and changing stories": edit directly,
    no approval needed; `proposed` or a pull request when you want a second
    opinion; issues stay for loose ideas and for people outside the team.
  - Update "Status": remove the "final set" plan, say that the primary stories are
    what remains to be picked.
- `check_stories.py`
  - Accept `need` and `importance`, check their values.
  - `starts_at`: error only when missing on a primary and current story (today:
    every current story).
  - `done_when`: error when missing on a primary and current story (today: a note
    for every current story).
  - `notes` required when `need: observed`.
  - Print the primary stories as a note, and a note when there are more than the
    cap.
- `.github/ISSUE_TEMPLATE/story-idea.yml`: the intro says the team goes through
  ideas at its team meeting; reword.
- Story files: no edit is needed, since every story gets the defaults. See step 2.

### 2. Pick the primary stories

Until some stories are marked `primary`, docs-review has no journeys to check and
says so in a warning. Pick the primary stories among the 23, mark them, and write the
missing `done_when` on the ones that are also `current` (12 of 23 stories have
`done_when` today; none of the climate stories do). Stories that rest on a Jira
persona or a workshop (CLIM-373, CLIM-374, CLIM-430) are candidates for
`need: observed`.

### 3. dhis2-chap/claude-plugins, docs-review plugin (done 2026-12-09, version 0.1.4)

- `scripts/pick.py`: a story is a journey when it is `current`, `primary` and has
  `starts_at` (today: `current` with `starts_at`). Update the docstring and the
  "not journeys" line.
- `reference/subagent-stories.md`, `reference/subagent-journey.md`, `sources.md`
  and `SKILL.md`: describe the new fields and which stories are journeys. The
  stories reviewer should ask for `done_when` only on primary and current
  stories.

### 4. dhis2-chap/learning-material, the user-stories guide (done 2026-12-09)

`material/guides/user-stories` reads the YAML from GitHub when the page opens.

- `src/stories.ts`: read `need` and `importance` with the defaults; change the
  text for `proposed` ("Suggested, not yet decided").
- `src/StoryBrowser.tsx`: show the two new fields and let the reader filter on
  importance, so the primary stories can be shown alone.
- `src/ProposeStory.tsx` and `src/slides.tsx`: check the text about how a story is
  proposed and decided.
- `src/__tests__/stories.test.ts`: cover the new fields.
- `material/topics/user-stories/topic.yaml`: the title of the CLIM-1491 link.

Other decks there mention stories (`modeling-app-flow`, `guided-setup`,
`since-september-2026`); check that none describes the old process.

### 5. chap-first-brain (done 2026-12-09)

- `AGENTS.md`, section "User stories": it says stories are permanent, that a story
  is never deleted and that the team decides at its team meeting. Rewrite it from
  the new README.

### 6. Jira

- CLIM-1491 "Land the final set of user stories": narrow it to picking the primary
  stories, agreeing reader names and writing `done_when` for primary and current
  stories.
- CLIM-1846 (brainstorm): the sweep of 2026-11-20 did this; close it when the 48
  ideas have been gone through.
- CLIM-1844 (collect sources) and CLIM-1845 (climate team review): the climate
  team can now edit its file directly; reword or close.
- CLIM-1780 and CLIM-1456: "every current story" becomes "every primary and
  current story".

### No change needed

- chap-core: `AGENTS.md` rule 4 still holds.
- `terminology.yaml` and its `proposed` status are separate and not touched.
- `readers.yaml` stays a draft; agreeing on reader names is still open.

## Order

1. Step 1 as one pull request. It is backward compatible: no existing story fails
   the new check.
2. Step 2, the primary stories.
3. Steps 3 and 4.
4. Steps 5 and 6.
5. Afterwards, outside this plan: go through the 48 open story ideas.
