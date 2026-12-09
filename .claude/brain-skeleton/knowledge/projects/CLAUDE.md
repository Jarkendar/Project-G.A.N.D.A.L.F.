# CLAUDE.md — knowledge/projects/

## Purpose

Project-related knowledge. This folder holds **two distinct content types**
that share the same directory and naming convention (`<slug>.md`) but have
different schemas, writers, and privacy defaults — read the `kind:` field (or
its absence) before treating a file as one or the other.

> Superseded 2026-12-09: the folder now holds **three** content types — the
> two above plus Content type 3 (project logs). Where this section says "two",
> read "three"; the `kind:` / `type:` field tells them apart (see below).

## Content type 1 — Project reference pages

Hand-written reference pages for already-existing or shipped projects/repos —
what it is, its architecture, its status. Manually curated; highest quality.

**Frontmatter (no `kind` field):**
```yaml
date: <ISO8601>
source: manual
privacy: public          # override to private if the content warrants it
status: active
tags: [projects, <topic tags>]
title: "<Project title>"
```

**Writers:** user (manual) only.

## Content type 2 — Idea dossiers

Researched dossiers produced by the `develop-idea` skill for a project idea
that does not exist yet: feasibility assessment, prior-art research, a
proposed execution scenario, future expansion ideas, and a personalized
skill-growth assessment. See `.claude/skills/develop-idea/SKILL.md` for the
full body template and workflow.

**Frontmatter (`kind: idea-dossier` present):**
```yaml
date: <ISO8601>
updated: <ISO8601>
source: develop-idea
privacy: private          # always — explicit override of the folder default
kind: idea-dossier
status: active
origin: inline | backlog
backlog_ref: backlog/projects/<slug>.md   # only when origin: backlog
effort: <S|M|L|XL|->
tags: [projects, idea-dossier, <topic tags>]
title: "<Idea title>"
```

**Writers:** `develop-idea` skill only; gate before every write.

## Content type 3 — Project logs

Running records of a project kept by the owner's project assistant after a
stage of work: decisions taken and experiments tried, with what came of them.
Two kinds of file:

- `<slug>.log.md` — the log of one project (`<slug>` = the project's slug).
- `lessons.md` — one shared file of lessons that cut across projects.

**Frontmatter (`type: project-log` present):**
```yaml
date: <ISO8601>
updated: <ISO8601>
source: retro-projektu
privacy: private          # always — explicit override of the folder default
type: project-log
project: <slug>           # for lessons.md: all
status: active
tags: [projects, project-log, <topic tags>]
title: "<Project title> — log"     # lessons.md: "Project lessons"
```

**Writers:** C.I.R.D.A.N., in the `retro-projektu` task only, and only after
the owner's explicit `y` on the plan showing the entries to be added. No other
agent writes these files.

**Append-only:** entries (decisions, experiments, lessons) are only ever added,
each dated, at the end of the file. An existing entry is never edited, reworded,
reordered or removed; a changed mind is a new entry that points back to the old
one. Only the `updated:` field of the frontmatter is bumped on a write. The file
is created on the first retro of a project, with the frontmatter above.

## Privacy level

**Mixed, by design** — unusual for `knowledge/`. Reference pages default
`public` (may reach the Claude API context window); idea dossiers are always
`private` (personal feasibility/skill-growth assessment). Always check the
file's own `privacy:` field before treating content as shareable — do not
assume folder-level public applies uniformly here.

Addendum 2026-12-09: project logs (`*.log.md`, `lessons.md`) are always
`private`, like idea dossiers — they record the owner's own decisions and
mistakes.

## File naming

`<slug>.md` — lowercase kebab-case, derived from the project/idea title.
Both content types share this convention, which is why `develop-idea` runs a
collision check (see its SKILL.md, step 5) before writing: a slug match
without `kind: idea-dossier` means it hit an existing reference page, not a
prior dossier, and must not be overwritten.

Addendum 2026-12-09: project logs are `<slug>.log.md` (same slug as the
project's reference page or dossier) and the single shared `lessons.md`. A
project must not take the slug `lessons`, since `lessons.md` is reserved for
the shared file. Before creating a log, a `<slug>.log.md` that already exists
is appended to, never replaced.

## Relationship to backlog/projects/

An idea dossier is often the researched successor to a
`backlog/projects/<slug>.md` capture (see `backlog/CLAUDE.md`). When promoted
via `develop-idea`, the backlog item is marked `status: done` with a
`promoted_to:` pointer — it stays in place, it is not deleted.
