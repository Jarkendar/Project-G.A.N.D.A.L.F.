# IMPLEMENTATION.md — G.A.N.D.A.L.F. execution path

**Relation to README.md:** README is the vision — *what* and *why*. This file is
the execution path — *how* and *when*. README is the canon; this file is updated
as work progresses without touching the canon.

Last updated: 2026-11-05

---

## Privacy in the Claude-API MVP

**Decision (2026-06-09):** Private `brain/` content (`core/`, `current/`) **may
enter the Claude API context window** in the MVP. This is a conscious, time-boxed
exception. Reasons:

- The MVP engine *is* the Claude API. Building a local redaction layer before the
  router pattern is validated would optimise prematurely.
- The user controls what enters the context by deciding which `brain/` files to
  read and what queries to ask.
- All content stays in this user's Claude account — it is not shared with others.

**Phase 2 obligation:** when the engine abstraction layer and local models (Ollama)
are introduced (Step 7), this exception is closed. Private folders route to
local-only models; the API context window never sees their content.

**Not affected:** the *architecture* of the privacy split (folder-level, enforced
per `CLAUDE.md` in each folder) is set now, even though enforcement is relaxed for
the MVP. This means Phase 2 tightening is a config/routing change, not a redesign.

**Strava MCP (2026-06-22):** the project's first concrete MCP wiring. Uses the
self-hosted `@r-huijts/strava-mcp-server` (the official hosted connector at
`mcp.strava.com` requires a Strava subscription, which the user does not have).
Activity/HR/GPS data returned by this server enters the Claude API context window
under the same MVP exception above. Credentials (`STRAVA_CLIENT_ID`/`SECRET`) live
only in gitignored `.claude/gandalf.env`; OAuth access/refresh tokens are managed by
the server itself in `~/.config/strava-mcp/config.json`, outside this repo. The
backlog's GPS→aggregate filtering (`brain/backlog/projects/mcp-strava-agent.md`) is
deferred — meaningful once Phase 2 (Step 7, local-first) is reached, or sooner if a
custom wrapper/fork is built. Revisit this server choice if a Strava subscription
is ever acquired (the official connector then removes credential management
entirely — see backlog note).

---

## Guiding rules

- **Shape before engine.** MVP runs on Claude Code (Gandalf as a skill, agents as
  sub-agents, engine = Claude API). Local-first / Ollama is Phase 2 — consciously
  deferred. Architecture is not interchangeable; engines are.
- **One agent at a time.** Validate the router pattern before adding complexity.
  The order below is a guess; Smeagol's logs will reshuffle it.
- **Stack stays tentative** beyond the MVP runtime choice. Library decisions
  (LangGraph vs LlamaIndex, ChromaDB vs alternatives) are made per step, not
  upfront.
- **Privacy enforced from day one — Phase 2 target.** The goal is that private
  `brain/` folders (`core/`, `current/`) never reach external APIs; enforced by code
  in Phase 2. **MVP exception:** in the Claude-API MVP the engine may receive private
  content in its context window — consciously accepted (see § "Privacy in the
  Claude-API MVP" below) with the intent to tighten in Phase 2.
- **CC artefacts live here.** Claude Code skill and sub-agent definitions belong
  in `.claude/` in this repo. New skills are *exported* to `prompt-vault` as
  backup — that is the direction (this repo → vault), not the reverse.

---

## Status at a glance (2026-11-05)

Read this first; the sections below are the history and the detail.

| Area | State | Where |
|---|---|---|
| Runtime | MVP on Claude Code: router `gandalf` (main-thread agent), sub-agents, engine = Claude API; `gandalf --full` for a full session | Stage 3 |
| Retrieval | S.A.M.W.I.S.E. over Qdrant (index v2, reranker), B.I.L.B.O. reindexes on commit; RAG usage review 2026-12-01 done: imladris stays in this repo | Steps 3, 9 |
| Structured data | G.I.M.L.I. over `brain/db/` and `GIMLI_EXTRA_DBS`, read-only MCP | Step 1, Stage 1 |
| Logging | S.M.E.A.G.O.L. Stop-hook; `token-usage.py` for the token baseline | Step 2 |
| Router and agents | 26 agent files: router + 25 sub-agents (list below) | Stage 3 |
| Skills | 21; two of them (`init-brain`, `ingest-conversation`) only in a full session | — |
| MCP servers | strava, samwise (http), arwen, gimli, ori, frodo, elrond, mirdain, thorin, balin, sync, ioreth, gwaihir | `.mcp.json` |
| Guards | `write-guard` (per-agent zones, Bash guard, read guard), `faramir-guard` (consent token), `brain-instruction-sync`, `samwise-warmup` | hooks |
| White Council | `council`, `persona` skills; persona roster grows from the owner's queue (finance, productivity, philosophy, Polish voices) | Step 6 |
| Not built | Ollama / engine abstraction (Step 7), local models on the Pi (Step 8), T.R.E.E.B.E.A.R.D. (Step 10), voice (Step 11), gateway and scheduler (E1, E2), Faramir's reminders and delegation (Step 4) | Long-term |

**Agents by group.** Router: gandalf. Questions and reports: gimli, radagast,
erestor, legolas (samwise is an MCP server, not an agent file). Records:
frodo, balin, cirdan, strider, arwen, bombur. Trainers and teachers: glorfindel,
daeron, rumil. Health: ioreth. Finance: thorin, dain, gloin. White Council: beorn, elrond,
finrod, narvi. Calendar: faramir. Repo and git: aule, ori, gwaihir (GitHub). Full table with
tools and write zones: README.md § agents.

## Open items and what to verify

Collected from the sections below so that nothing hides in a log. Grouped by
who has to act.

**To check live (the owner starts it; a headless router run is not mine):**
- Faramir's calendar against a real Google Calendar (built 2026-10-17, title
  mark `[Gandalf]` added later, PR #93).
- Thorin on a real myFund export (the guards are tested on synthetic files).
- Ioreth on a real attachment, once with a PDF and once with a photo: whether
  the sub-agent can read the path the router hands her, and which permission
  prompts show (built 2026-11-26, tested on synthetic data only).
- The harness running a frontmatter hook for a sub-agent (Narvi) end to end —
  Stage 1 note.
- The router's rule that private content never goes to the web is an
  instruction, not a structure — watch Smeagol's logs.

**Decisions waiting for the owner:**
- Whether the dev session also drops the claude.ai-synced skills
  (`--setting-sources project,local` in the launcher; Stage 2).
- Polish voices and career advisers for the Council (open in the Step 6
  section).
- Stage 3, Phase 2: the box "personal records, starting with `daily`" is
  still unchecked in its section although `frodo` is built — close it or
  say what remains.
- Reminders and delegation (Step 4) and the search backend (Step 5).

**Known gaps:**
- `GIMLI_EXTRA_DBS` points at a `dev_tracker.db` that does not exist here.
- `english-prep` creates `english-scenarios.md` when it is missing, against
  its own "writes nothing".
- `dev.md` agent table and `.claude/agents/` are synchronised by hand; a
  check script is a candidate (not built).
- `ARCHITECTURE.md` is the owner's and not written.

---

## Near-term (detailed)

### Step 0 — brain/ scaffold + Gandalf configuration

**Goal:** establish the `brain/` knowledge repository and wire it to Gandalf
before any agent reads or writes data. Nothing else can be validated without this.

**What it includes:**
- `brain/` repo initialized with full folder structure and per-folder `CLAUDE.md` files.
- `_meta/schema.md`, `_meta/queue.jsonl`, `_meta/manifest.json` in place.
- `.claude/gandalf.env` configured with a valid `BRAIN_PATH`.
- `init-brain` skill tested end-to-end (creation mode and validation mode).

**Tasks:**
- [x] Copy `.claude/gandalf.env.example` → `.claude/gandalf.env`, set `BRAIN_PATH`.
- [x] Run `/init-brain` — verify scaffold is created correctly at the configured path.
- [x] Confirm each folder's `CLAUDE.md` is present and readable.
- [x] Living document model for `core/` established: seven template files in
  `core/identity/`, `core/health/`, `core/finance/` (profile, goals, contacts,
  health, body, fitness, finance); `core/CLAUDE.md` updated.
  `/update-core` skill added for curated writes with privacy gate and user confirmation.
  All templates extracted to `.claude/brain-skeleton/` (single source of truth);
  `/init-brain` copies the skeleton tree on creation and validates against it.
  *(2026-09-18: rule files — every `CLAUDE.md` and `_meta/schema.md` — are
  authored in brain/ and reach sessions through a hook; the skeleton keeps
  generic bootstrap copies used only when creating a new brain/. See parking
  lot: "brain/ rules — single source" and "scaffolding a new brain/".)*
- [x] Seed `core/identity/profile.md`, `goals.md`, `contacts.md` with real data
  (run `/update-core` interactively or fill manually).
- [x] `/daily` skill added — general (non-dev) daily-note dispatcher. Parses a
  free-form note, routes each item to the skill/convention that already owns
  its target (`/update-core`, `/add-contact`, `/idea`), and keeps an
  append-only journal under `current/daily/` (monthly digest + yearly index —
  no per-day files, idempotent re-runs merge rather than duplicate). Folder
  template added to `.claude/brain-skeleton/current/daily/`.
- [x] (Optional for MVP) Install pre-commit hook in `brain/` for frontmatter validation.
  Validator lives in `.claude/hooks/brain/pre-commit` (kept out of the data-only
  `brain/` repo); `/init-brain` Step 5 points `brain/`'s `core.hooksPath` at it.

**Done when:**
- `brain/` exists at the configured path with correct folder structure.
- Each folder has its own `CLAUDE.md` with correct privacy rules.
- `_meta/schema.md` is in place and matches the spec.
- Gandalf can resolve `BRAIN_PATH` at startup without error.

---

### Step 1 — MVP: Gandalf + G.I.M.L.I. + `brain/` markdown

**Goal:** validate the router pattern and the shape of the `brain/` repo before
adding any further agents. No embeddings, no Ollama, no Pi.

**What it includes:**
- Gandalf implemented as a Claude Code skill (`.claude/skills/gandalf/SKILL.md`).
- G.I.M.L.I. implemented as a CC sub-agent (`.claude/agents/gimli.md`): schema-aware
  SQL queries against a SQLite database registry (`brain/db/*.db` ∪ `GIMLI_EXTRA_DBS`).
  GIMLI is source-agnostic — dev-tracker is one entry in the registry, not special-cased.
- Direct markdown read access to `brain/` for unstructured queries (no vector DB —
  Gandalf reads files directly via grep + Read; Samwise is Step 3).

**Tasks:**
- [x] Define Gandalf skill in `.claude/` — routing logic, privacy gate, synthesis.
      → `.claude/skills/gandalf/SKILL.md`
- [x] Define G.I.M.L.I. sub-agent — schema discovery, query generation, result
      formatting, read-only enforcement. → `.claude/agents/gimli.md`
- [x] Connect to a SQLite database registry: `brain/db/*.db` ∪ `GIMLI_EXTRA_DBS`
      (real `dev_tracker.db` from `dev_activity_deamon` as the smoke-test fixture).
      Configured in `.claude/gandalf.env`.
- [x] Smoke-test end-to-end: one structured query routed to Gimli, one markdown
      query answered from `brain/`. (2026-06-27: structured → Gimli returned
      active session counts from dev_tracker.db; markdown → goals.md read from
      brain/core/identity/ via grep + Read; both routes observable, privacy gate
      confirmed.)

**Done when:**
- Gandalf correctly routes a `how much / when / count` question to Gimli.
- Gandalf correctly reads a relevant markdown file from `brain/` for an
  unstructured question.
- No private `brain/` folder contents are passed to the Claude API beyond the
  MVP exception window.
- The router pattern is observable (even if only via stdout logging for now).

---

### Step 2 — S.M.E.A.G.O.L.: query logging

**Goal:** instrument every Gandalf interaction from day one, before there is
anything to analyse. Smeagol's logs are the feedback loop that will reshuffle
this roadmap.

**What it includes:**
- Smeagol implemented as a lightweight Claude Code `Stop` hook
  (`.claude/hooks/smeagol/log-turn.py`) rather than a sub-agent — fires once per
  turn, reads only that turn's transcript slice, writes a structured log entry:
  timestamp, route taken, agents called, latency, outcome flag.
- Log destination: JSONL, one file per day, in `brain/current/smeagol/`. Schema
  fixed by `brain/current/smeagol/CLAUDE.md`.
- Smeagol **writes only**. Analysis is a separate, future role.

**Tasks:**
- [x] Decide log format (JSONL vs append-only MD vs SQLite) and destination —
  JSONL in `brain/current/smeagol/YYYY-MM-DD.jsonl`.
- [x] Implement Smeagol as a side-effect of every turn — Stop hook, not gated on
  the (not-yet-built) Gandalf skill, so logging started ahead of Step 1.
- [x] Verify: every turn produces a log entry (confirmed via real
  `brain/current/smeagol/*.jsonl` output).

**Done when:**
- Every turn produces a parseable log entry (route, agents, latency, outcome). ✅
- Logs accumulate without blocking the main response path. ✅ (hook swallows
  all exceptions, never fails the user's turn)

---

### Step 2.5 — R.A.D.A.G.A.S.T.: reporting & visualization

**Goal:** give Gandalf a component that turns already-gathered data into a
readable, *analyzed* report — not just raw rows. Built ahead of the original
roadmap order (Samwise was next in sequence) at the user's request; per the
"order is a guess, one agent at a time" discipline this is exactly the kind of
reshuffle the roadmap expects.

**What it includes:**
- Radagast implemented as a CC sub-agent (`.claude/agents/radagast.md`): consumes
  data handed to it by the orchestrator (G.I.M.L.I.'s SQL results and/or `brain/`
  markdown excerpts) — it never queries a database itself, preserving Gimli's SQL
  access monopoly and the "agents do not call agents directly" rule.
- Rendering: markdown tables (default), mermaid charts (time series / breakdowns,
  validated via the Mermaid MCP tool), ASCII sparklines for compact inline trends.
- Analysis layer: trend/anomaly detection, period-over-period comparisons,
  quantified deltas — plus a mandatory **assessment** section, always distinct
  from the rendered data, in every report.
- Output: the report is **always shown in the conversation first**. Saving is
  opt-in — Radagast asks after rendering, and only writes to
  `$BRAIN_PATH/knowledge/reports/<YYYY-MM-DD>_<slug>.md` (schema in
  `.claude/brain-skeleton/knowledge/reports/CLAUDE.md`, mirroring the
  `knowledge/places/` and `knowledge/events/` pattern) on explicit confirmation.
  If declined, the report exists only in the conversation. **Revised 2026-07-01:**
  the original design (always save, then offer to open the file) was dropped after
  the open-file step proved unreliable in practice — snap-confined browsers
  couldn't see the session's scratch paths, `xdg-open` mis-routed by MIME type, and
  a stale browser tab didn't reload on re-save. Opening a file is now left to the
  user entirely; Radagast only renders and (optionally) saves.
- Wired into Gandalf's router (`.claude/skills/gandalf/SKILL.md` Step 2c): a
  report/chart/analysis-shaped request chains Step 2a/2b (fetch) → Radagast (render
  + analyze + assess + optional save).
- Documented, not-yet-built extensions: PDF export (`pandoc` + a lightweight
  HTML→PDF engine, would add a scoped `Bash` use to the PDF toolchain) and deeper
  statistics via the Wolfram MCP tools, for when the analyst role needs them.

**Tasks:**
- [x] Define Radagast sub-agent — rendering conventions, analysis rules, hard
      constraints (no SQL/DB access), render-then-optional-save flow, fixed
      response format. → `.claude/agents/radagast.md`
- [x] Add `knowledge/reports/` to the brain skeleton with its own `CLAUDE.md`.
      → `.claude/brain-skeleton/knowledge/reports/CLAUDE.md`
- [x] Wire Gandalf's router: new dispatch row + Step 2c chained orchestration.
      → `.claude/skills/gandalf/SKILL.md`
- [x] Smoke-test end-to-end: a fitness report routed Gimli → Radagast (2026-07-01,
      Strava activity trends), producing a table + trend + distinct assessment
      section, saved to `knowledge/reports/2026-07-01_fitness-trends-strava.md`
      on confirmation.
- [x] Smoke-test the mermaid path: the chart used `xychart-bar`, an invalid Mermaid
      diagram type — caught when trying to view the rendered chart locally, fixed
      to the correct `xychart-beta`. Mermaid MCP validation itself did not run
      (blocked by the sandbox classifier for PRIVATE data going to an external
      service — expected behavior, not a bug). Lesson: Radagast cannot rely on the
      MCP validator for private-data charts and must get Mermaid syntax right
      unassisted; `xychart-beta` (not `-bar`) is now called out explicitly in the
      agent's rendering conventions.

**Done when:**
- Gandalf correctly chains a report-shaped request through Gimli/brain → Radagast.
- Every Radagast report contains a distinct `## Radagast's assessment` section.
- The report always renders in the conversation; saving to `brain/knowledge/reports/`
  only happens on explicit confirmation, and is skipped cleanly on decline.
- Radagast never runs `sqlite3` or reads a database directly.

---

### Step 3 — S.A.M.W.I.S.E.: semantic retrieval over B.I.L.B.O.'s index

**Goal:** let Gandalf answer unstructured questions about `brain/` content by
querying the dense-vector index. Originally scoped as "Mode 1 grep first, Mode
2 embeddings later" — but since Bilbo (Step 9) was pulled forward and already
built a real embedding index, Samwise shipped **Mode 2 directly**. Mode 1
(grep) survives only as the explicit fallback for when the index is
unavailable, not as a transitional phase.

**What it includes:**
- `.claude/scripts/samwise/search.py` — the query-time reader. Encodes the
  query with the exact `(model, revision)` recorded in `brain/index/bilbo.db`'s
  `meta` table, cosine-ranks chunks (vectors are pre-normalized, so cosine ==
  dot product), and returns ranked paths + scores + snippets. Opens the index
  via a `mode=ro` URI connection — never a writer of `brain/index/`, that stays
  Bilbo's job exclusively. Three strategies share this one script: `semantic`
  (Samwise proper), `grep` (the keyword baseline — what Gandalf did before
  Samwise existed), and `hybrid` (Reciprocal Rank Fusion of the two) — built
  this way so the same code backs both the live agent and the comparative eval.
- `.claude/agents/samwise.md` — the sub-agent, Gimli-shaped (`Bash` + `Read`,
  no `model:` pin). Workflow: resolve `BRAIN_PATH` → run `search.py` via
  Bilbo's venv (no separate Python env — reader and writer share one set of
  embedding deps rather than installing torch twice) → fall back to direct
  grep if the index is missing/broken → `Read` the top files for real excerpts
  → return ranked results. Judges point-lookup vs. broad/enumerative questions
  and adjusts `--top-k`/`--min-score` + applies its own relevance judgment for
  the latter (see the measured limitation below).
- Gandalf routing (`.claude/skills/gandalf/SKILL.md`): unstructured queries now
  route to Samwise (Step 2d); direct grep (old Step 2b) demoted to the
  explicit fallback; Radagast (Step 2c) can chain off Gimli, Samwise, or the
  grep fallback.
- **Access model rescoped, not expanded:** Gimli's "sole SQLite reader"
  monopoly narrowed from "all of SQLite" to specifically `brain/db/` — his own
  world. Samwise (paired with Bilbo as writer) got an explicit, separate
  monopoly over `brain/index/bilbo.db` — a domain of its own. Principle: the
  system grows in **depth** (new, narrow, per-domain monopolies), not
  **breadth** (one monopoly expanding to cover more ground). Documented in
  both `gimli.md` and `samwise.md`.
- **Comparative eval** (`.claude/scripts/samwise/eval/`): a golden set of 20
  hand-labeled PL/EN queries — 15 single-file point lookups + 5 genuinely
  multi-file topical queries, approved before measuring (since 2026-09-22
  kept privately in `brain/_meta/eval/`) — and `run_eval.py`
  (runs grep/semantic/hybrid in-process — one model load for the whole run —
  and reports hit@1/3/5, MRR, precision@5, recall@5, full-recall@5, a
  per-query "who picked what" table, and an F1-optimal cosine threshold swept
  over the score distribution of correct vs. incorrect semantic hits).
- Privacy: folder-level, same rule as everywhere else — `core/`/`current/` are
  PRIVATE (MVP exception: may enter the Claude API context window);
  `knowledge/` is PUBLIC. `current/smeagol/` is excluded from the index
  entirely, so Samwise never surfaces it.

**Tasks:**
- [x] Define Samwise sub-agent — query-time search, relevance ranking (via
      B.I.L.B.O.'s index), excerpt extraction. → `.claude/agents/samwise.md`
- [x] Integrate with Gandalf routing: unstructured queries go to Samwise
      (Step 2d); grep demoted to fallback. → `.claude/skills/gandalf/SKILL.md`
- [x] Test: "what do I know about X?" returns relevant excerpts from `brain/`
      with source paths and similarity scores. → smoke-tested below and via
      the golden-set eval.
- [x] Build a comparative eval: grep vs. semantic vs. hybrid, calibrate a
      similarity threshold. → `.claude/scripts/samwise/eval/`

**Smoke-test (2026-07-03):** Bilbo's index was refreshed first (6 files
changed since the 2026-07-02 build; 156 files / index current after sync).
`eval/run_eval.py` against the 20-query golden set:

| strategy | hit@1 | hit@3 | hit@5 | MRR | P@5 | R@5 | full-recall@5 |
|---|---|---|---|---|---|---|---|
| grep | 0.40 | 0.60 | 0.65 | 0.50 | 0.14 | 0.65 | 0.65 |
| **semantic** | **0.70** | 0.75 | 0.85 | **0.75** | 0.19 | 0.82 | 0.80 |
| hybrid | 0.60 | 0.75 | 0.85 | 0.70 | 0.19 | 0.82 | 0.80 |

Semantic wins outright and is the default strategy. Hybrid underperforms pure
semantic here — RRF fusion folds in enough of grep's false positives
(especially on Polish queries against English-language notes, where literal
keyword matching fails outright, e.g. `core/identity/goals.md`) to drag it
down rather than help. F1-optimal threshold: **0.5047** (precision 0.665,
recall 0.791), wired into `search.py`'s `DEFAULT_MIN_SCORE`.

**Measured limitation, not just a threshold-tuning gap:** two of the five
multi-file queries in the golden set — both broad, category-shaped ones
expecting three documents each — scored **0/3 expected files in the top-5
across all three strategies, even fully ungated at `--min-score 0.0`**.
Per-chunk embeddings favor literal vocabulary overlap over topical
relatedness: a category noun that recurs across unrelated documents buries
the handful of files that actually belong to that category. No fixed score
cutoff fixes this; the mitigation lives in `samwise.md`'s workflow (widen
`--top-k`/`--min-score` for enumerative-sounding questions, then apply
judgment over the wider candidate list) rather than in the retrieval math.
The two-file multi-queries worked fine — the failure mode is specific to
broad, many-document, low-lexical-overlap categories.

**Done when:**
- Gandalf routes unstructured knowledge queries to Samwise.
- Samwise returns relevant excerpts with source paths and scores.
- Performance is acceptable on the current `brain/` size (~8ms warm per-query;
  ~6.6s cold for the one-time model load).
- A committed, reproducible eval shows semantic ≥ grep, with a calibrated
  threshold — not just an impression that it's better.

---

### Step 9 (pulled forward) — B.I.L.B.O.: embedding indexer

**Goal:** give the future Samwise reader a real dense-vector index to query
against, instead of building Samwise Mode 1 (grep) first and Mode 2
(embeddings) later as originally sequenced. Built ahead of the original order
(Samwise was next) at the user's request — the "order is a guess, Smeagol's
logs reshuffle it" discipline applies here exactly as it did for Radagast
(Step 2.5).

**What it includes:**
- Bilbo implemented as a **script**, not a conversational sub-agent —
  `.claude/scripts/bilbo/index.py`. README is explicit that Bilbo is
  *non-reactive*, scheduled, background — it doesn't fit the Gimli/Radagast/
  Samwise sub-agent pattern.
- Corpus: all markdown in `brain/`, excluding `current/smeagol/` (Smeagol's
  logs), `index/` (Bilbo's own output), and per-folder `CLAUDE.md` files
  (operating instructions, not retrievable knowledge).
- Chunking by markdown heading, sub-split to stay under ~90 words per chunk
  (the embedding model's effective window is ~128 tokens — larger chunks get
  silently truncated, not erred on).
- Embeddings via `sentence-transformers`, model
  `paraphrase-multilingual-MiniLM-L12-v2` (same model as the `prompt-vault`
  repo's `scripts/generate_embeddings.py`, for cross-project consistency) —
  **pinned to a fixed HF Hub commit revision**, not the moving `main` branch,
  so a future re-download can never silently swap in different weights. The
  `(model, revision)` pair actually used is recorded in the index's `meta`
  table; running with a different one without `--rebuild` aborts loudly
  instead of silently mixing incompatible vector spaces.
- Storage: `brain/index/bilbo.db` (SQLite, **gitignored** — derived,
  regenerable data). Deliberately outside `brain/db/`, which is G.I.M.L.I.'s
  access monopoly (`brain/db/CLAUDE.md`).
- **Incremental by construction:** a per-file content hash is compared against
  the index's manifest on every run; unchanged files are skipped entirely
  (zero embedding cost), changed files are re-chunked/re-embedded, deleted
  files have their chunks removed. This is the gap the `prompt-vault` script
  it's modeled on doesn't close (that one re-embeds everything on every run).
- Model + library versions pinned in `.claude/scripts/bilbo/requirements.txt`
  (`sentence-transformers`, `numpy` exact-pinned; `torch` left unpinned to
  avoid an unresolvable bound conflict) — the model weights themselves are
  downloaded to the local HF cache outside the repo and never committed.

**Tasks:**
- [x] Write `.claude/scripts/bilbo/index.py` — discovery, hashing, chunking,
      batched embedding, incremental SQLite upsert, `--rebuild`/`--path`/
      `--dry-run`/`--model` flags, model-consistency guard.
- [x] Pin the embedding model to a fixed HF Hub revision + record it in the
      index's `meta` table with a hard-fail on mismatch.
- [x] Pin `sentence-transformers`/`numpy` versions in `requirements.txt`.
- [x] Add `brain/index/` to `brain/.gitignore`.
- [x] Document Bilbo's scope, the Bilbo/Samwise write/read boundary, and how
      to run it in `.claude/scripts/bilbo/README.md`.
- [x] Smoke-test end-to-end on the real `brain/` (2026-07-02): first run built
      `brain/index/bilbo.db` from 153 files (17 `CLAUDE.md` files correctly
      excluded) into 1101 chunks in ~52s; a no-op re-run finished in ~0.05s
      touching 0 files (lazy-import skipped the model entirely); editing one
      file re-embedded only that file (6 chunks, ~7s); deleting a file removed
      its chunks and manifest row; a simulated revision mismatch without
      `--rebuild` aborted with exit code 1 instead of silently mixing vector
      spaces; a cosine sanity check confirmed two finance chunks score higher
      similarity (0.50) than a finance/recipe pair (0.27); confirmed the
      458 MB model cache lives in `~/.cache/huggingface` (outside both repos)
      and `git status` in both repos shows no model weights, no `.venv`, no
      `brain/index/`.

**Done when:**
- `python index.py` builds `brain/index/bilbo.db` from the real `brain/`.
- A second run with no filesystem changes re-embeds nothing.
- Editing one file re-embeds only that file's chunks; deleting a file removes
  its chunks and manifest row.
- No model weights or `.venv` are ever committed to either repo.
- A deliberate model/revision change without `--rebuild` fails loudly rather
  than corrupting the index.

**Not yet done:** no privacy gate (documented MVP exception, same as
elsewhere). The scheduler and the reader side are no longer outstanding:
brain/'s `post-commit`/`post-merge` hooks reindex automatically (see the
parking lot), and S.A.M.W.I.S.E. (Step 3, above) queries this index at query
time.

**Pi bootstrap + measurement pass (2026-09-22).** Until now Bilbo had only
ever run on the old workstation; the Pi had no venv, no model cache and no
`brain/index/bilbo.db`. First run on the Pi, and the first measurements taken
against the real `brain/` at its current size:

| | |
|---|---|
| Index | 262 files → 1756 chunks, `bilbo.db` 4.7 MB (gitignored in brain/) |
| Full build | 180 s (132 s of it in `model.encode`) |
| No-op re-run | 0.0 s — 262 files skipped, model never loaded |
| Model cache | 458 MB in `~/.cache/huggingface` |

- **torch resolves to the CUDA build on aarch64.** `pip install -r
  requirements.txt` pulled `torch==2.14.0+cu130` plus ~4 GB of `nvidia-*`
  packages: PyPI's ARM wheels now target ARM server GPUs. Replaced with the
  CPU wheel from PyTorch's own index (5.6 GB → 1.3 GB venv). Documented in
  `.claude/scripts/bilbo/README.md`; not pinnable in `requirements.txt`,
  since the wheel lives on a separate index.
- **41% of chunks are silently truncated.** `MAX_CHUNK_WORDS = 90` bounds
  *words*, but the model's window is 128 *tokens*: 713/1756 chunks exceed it
  and ~19% of all tokens (40 k of 206 k) never reach the encoder. Token
  lengths: p50 112, p90 208, max 350. Table-heavy sections are the worst
  offenders — a 49-word chunk of one table tokenized to 323. This is the
  headline input to chunking v2.
- **The eval was measuring against a set that no longer matched the corpus.**
  Re-running `eval/run_eval.py` first gave semantic hit@1 0.45 / MRR 0.48
  (grep 0.20 / 0.27, hybrid 0.40 / 0.47) — far below the 0.70 / 0.75 recorded
  on 2026-07-03. Cause was the eval set, not retrieval: the in-repo copy had
  been rewritten to keep personal content out of a public repo, and **6 of
  its 20 queries expected targets that no longer resolved**, unhittable by
  construction (≈0.64 hit@1 over the 14 still-valid ones). Fixed the same day
  by moving the golden set out of this repo entirely — see the parking lot
  entry, and § Step 3 for where it now lives. **Re-measured against the
  restored set: semantic hit@1 0.70 / MRR 0.73 (grep 0.25 / 0.35, hybrid 0.55
  / 0.66)** — level with 2026-07-03 despite the corpus growing from 153 to
  262 files, so nothing regressed in retrieval itself. One drift worth noting:
  the F1-optimal threshold is now **0.5454** against the 0.5047 hard-coded in
  `search.py` (`DEFAULT_MIN_SCORE`) — not yet changed, since a threshold bump
  narrows what Samwise returns and belongs with chunking v2's recalibration.

**Index v2 — planned (2026-09-24).** "Chunking v2" grew into a redesign of
the whole index after the owner set the requirements and a round of research.
Planned only; no phase has started.

*Requirements (owner):* no word limits and no rigid embedding window;
logically coherent chunks; **hierarchical chunking** with rich per-chunk
metadata stored next to the vector; at query time the best (smallest) hit is
**expanded** a level up and to the most relevant linked neighbours; PL + EN;
fits a Raspberry Pi 5 with 8 GB; reranker included; the engine must later
move to its own repo and serve other projects.

*What the research changed:*
- **The model is the bigger bottleneck than chunking.** On PL-MTEB the current
  `paraphrase-multilingual-MiniLM-L12-v2` scores **30.4** on Polish retrieval
  — the lowest of all models listed (multilingual-e5-small 46.0,
  snowflake-arctic-embed-m-v2.0 52.2, Qwen3-Embedding-0.6B 48.6) — on top of
  its 128-token window. Pi-sized candidates with long windows:
  `granite-embedding-97m-multilingual-r2` (97M, 32K, Polish explicitly
  trained, not in PL-MTEB), `granite-embedding-311m-multilingual-r2` (311M,
  32K, Matryoshka), `snowflake-arctic-embed-m-v2.0` (305M, 8K, Matryoshka),
  `multilingual-e5-small` (118M, 512). A long window turns chunk size into a
  structural choice instead of a model limit.
- **Segmentation stays heuristic.** Semantic/LLM-driven splitting does not
  reliably beat structure-based splitting and costs far more (Qu et al.,
  NAACL 2025 Findings), and brain/ is markdown whose headings already mark
  the boundaries. The LLM is used for **enrichment** instead: summaries,
  keywords, topic and a per-chunk context line (Anthropic's Contextual
  Retrieval: −35% top-20 retrieval failures, −49% with BM25, −67% with a
  reranker). Local alternative to measure against it: **late chunking**
  (encode the whole file, pool per chunk) — works best with mean-pooling
  models, to be checked per candidate.
- Current chunk stats (1779 chunks, 2026-09-24): prose loses the most text to
  truncation (22% of its tokens), then lists and tables (17% each) — the
  problem is the word-based limit in general, not tables specifically.

*Design:*
- **Data model — SQLite is the source of truth; a vector store mirrors it**
  (Qdrant in Stage 3 gets the same fields as payload). `nodes`: three levels
  `doc → section → block` (block = paragraph, list-item group, or table-row
  group with the header row repeated; an oversize paragraph splits on
  sentence boundaries), with `parent_id`, `ord`, `heading_path`,
  `section_no`, `line_start`/`line_end`, `text`, `token_count`, `lang`,
  `content_hash`. Per-document metadata: `title`, `tags`, `date`, `updated`,
  `status`, `folder`, `privacy` (folder-derived), `superseded_by`, `summary`,
  `keywords`, `topic`. `links`: source, target, anchor, kind (markdown link,
  wikilink, path mention), with backlinks derived. Chunker and model versions
  are recorded in `meta` under the same `--rebuild` guard as the model today.
- **Vectors** on blocks; section- and document-level vectors (title +
  summary + keywords) as a measured variant. **FTS5** over block text,
  heading path and keywords for names and exact terms.
- **Retrieval (Samwise v2):** hybrid dense + FTS5 fused with RRF, filtered by
  privacy / `superseded_by` / folder / date → **reranker** (top-20/30 →
  top-5) → **context expansion** under a token budget: hit block ± neighbours;
  two or more hits in one section, or a short section → the whole section;
  several section hits in a short file → the whole file → **1-hop links**
  (outgoing + backlinks of the top files), included only when the linked file
  itself scores well for the query → a context bundle with citations (path +
  line range).
- **Enrichment runs under the Claude subscription, not the API:** a dedicated
  headless agent (`claude -p`) pinned to Haiku, returning structured output.
  Per-file (one call: summary, keywords, topic, a context line per section)
  vs. per-chunk is measured in phase D — the hypothesis is per-file, since
  each `claude -p` start has seconds of overhead and ~280 calls beat ~2000;
  measured as wall time and subscription usage. Results are cached by content
  hash, so an incremental commit costs 1–3 calls. Order is enrich → embed,
  since the context line goes into the embedding. Without an LLM the engine
  falls back to an extractive summary (title + heading path + first
  paragraph). Privacy: in the MVP the enrichment agent may see `core/` and
  `current/` — a deliberate, owner-approved use of the MVP exception.
- **Portable engine from phase C on:** configuration from outside (corpus,
  include/exclude, privacy map, model, enrichment provider) and swappable
  components — chunker, enricher (`claude-cli` / API / local / none),
  embedder, vector store (SQLite now, Qdrant in Stage 3), reranker,
  retriever. The engine knows nothing about brain/; Bilbo and Samwise become
  thin adapters (CLI + brain/ config). Moving it to its own repo later is a
  directory move plus `pip install`. Directory layout proposed for approval
  at phase C; no separate repo in this stage.

*Phases — each change is accepted only if it improves the eval:*
- [x] **A — Eval v2.** Golden set grown to ~60 queries in
      `brain/_meta/eval/samwise-golden.jsonl` (drafted by Claude from brain/
      content, verified by the owner; never in this repo). Query types: point
      lookup PL and EN, cross-lingual, multi-file, deep inside a long file,
      via a link, table/number, name/entity. New fields: `type`,
      `expected_sections`, `answer_snippet` (must appear in the returned
      context — measures expansion). Metrics: hit@1, MRR, recall@5 at file
      and section level; answer coverage at a token budget; context tokens;
      query latency p50/p95 on the Pi; build time; RAM. Harness builds and
      evaluates experimental indexes side by side with the production
      `bilbo.db`.
      **Done 2026-09-24.** Golden set: 63 queries (20 old + 43 new, owner-
      approved; 34 PL / 9 EN new). Harness: `index.py --db`,
      `run_eval.py --index/--strategies/--json-out/--quiet`, new metrics
      listed above. **Baseline v2 (MiniLM, production index, 1782 chunks):**

      | strategy | hit@1 | hit@5 | MRR | R@5 | sec@5 | ans@5 | p50 ms |
      |---|---|---|---|---|---|---|---|
      | grep | 0.30 | 0.62 | 0.42 | 0.57 | — | — | 40 |
      | semantic | 0.60 | 0.81 | 0.69 | 0.76 | 0.58 | 0.49 | 128 |
      | hybrid | 0.52 | 0.86 | 0.67 | 0.81 | 0.42 | 0.35 | 135 |

      The old 20 queries still score 0.70 / 0.725 (unchanged). Semantic's
      weak spots: `deep` (hit@5 0.38 — the truncation this redesign targets)
      and `multi` (0.44); grep is 1.00 on `deep` but 0.12 on `cross`, which is
      the case for hybrid retrieval. Only half the answers reach the reader
      (ans@5 0.49). F1-optimal threshold 0.5128; peak RSS 1.1 GB.
- [x] **B — Model bake-off** on a simple structural chunker (no word limit):
      MiniLM (baseline), multilingual-e5-small, granite-97m-r2,
      arctic-m-v2.0, granite-311m-r2 — quality and Pi encode time. Ends with
      the model decision (`--rebuild`, threshold recalibration — which also
      closes the 0.5047 vs 0.5454 drift above).
      **Done 2026-09-24 — production switched to granite-311m + chunker v2.**
      Chunker v2: structural blocks (paragraph / list / table, never split
      mid-block unless over 512 tokens — tables then by row groups with the
      header repeated, prose by sentences) packed within one section up to
      256 tokens counted by the model's tokenizer, each prefixed with the
      file title and full heading path. Semantic strategy, 63 queries:

      | model (chunker) | hit@1 | hit@5 | MRR | sec@5 | ans@5 | build | RSS build / query | p50 |
      |---|---|---|---|---|---|---|---|---|
      | MiniLM (v1, old production) | 0.60 | 0.81 | 0.69 | 0.58 | 0.49 | — | — / 1.1 GB | 128 ms |
      | MiniLM (v2) | 0.60 | 0.81 | 0.68 | 0.50 | 0.46 | 112 s | 1.4 / 1.1 GB | 120 ms |
      | multilingual-e5-small | 0.59 | 0.81 | 0.70 | 0.73 | 0.78 | 242 s | 1.3 / 0.9 GB | 124 ms |
      | granite-97m-r2 | 0.67 | 0.84 | 0.75 | 0.77 | 0.78 | 269 s | 1.5 / 1.1 GB | 140 ms |
      | **granite-311m-r2** | **0.76** | **0.89** | **0.82** | 0.81 | 0.81 | 1123 s | 2.5 / 2.2 GB | 325 ms |
      | arctic-m-v2.0 | — | — | — | — | — | fails | — | — |

      - v2 alone does nothing for MiniLM: bigger chunks overflow its 128-token
        window further. The long-window models are what fix `deep` queries
        (hit@5 0.38 → 1.00 for both granites).
      - With granite-311m, semantic beats hybrid (0.76 vs. 0.62 hit@1): the
        keyword side adds more false positives than it recovers. Hybrid comes
        back in phase C with FTS5, not the naive grep.
      - **bf16 trap:** granite ships bf16 weights and transformers 5 keeps
        them; the Pi 5's CPU has no bf16 support, so the first granite build
        ran ~150× slow (projected 30 h). Models now load in float32.
      - **arctic-m-v2.0 dropped:** its bundled 2024 modeling code needs
        xformers unless configured off, and even then produces invalid
        position ids under transformers 5. Not worth a separate environment.
      - **Chunking ablation** (granite-97m, then confirmed on granite-311m):
        prefix title+path beat title only (MRR 0.73), path only (0.66) and no
        prefix (0.61) — the context identifies the file and section, even
        though it makes a file's chunks score alike. A boilerplate-line
        filter (`> Source…`, `> CIK:`, `> Living document…`) was kept: on
        granite-311m file-level metrics unchanged, sec@5 0.81 → 0.85, ans@5
        0.81 → 0.84. Merging tiny chunks and targets of 128/512 tokens moved
        precision within noise; the gains they showed in sec@5/ans@5 tracked
        the extra context returned (+18%), which phase C's expansion handles
        under an explicit budget. **Chunking is no longer the bottleneck** —
        intra-file ranking (all chunks of the right file scoring ~0.90) is
        the reranker's job.
      - Production: `BILBO_EMBED_MODEL=granite-311m`, `BILBO_CHUNKER=v2`,
        `BILBO_CHUNK_PARAMS` in `.claude/gandalf.env` (read by the hook);
        Samwise threshold recalibrated to **0.8684** (F1 0.645). Final:
        hit@1 0.76, MRR 0.82, sec@5 0.85, ans@5 0.84. granite-97m stays as
        the lighter fallback if the reranker squeezes RAM.
- [x] **C — Hierarchical index:** nodes, metadata, links, FTS5 hybrid,
      context expansion, Samwise v2 returning context bundles. Four steps,
      each eval-gated:
  - [x] **C1 — engine extracted (2026-09-24).** `imladris-rag/` at the repo
        root (owner-approved location and name: Imladris, Elrond's house of
        lore; package `imladris`), with `pyproject.toml`, README and unit
        tests (13, no model needed). Modules: `models`, `chunking`, `corpus`,
        `store`, `indexer`, `search` — none knows about brain/. Bilbo's
        `index.py` and Samwise's `search.py` are now brain/ adapters; their
        CLIs, the hook and `gandalf.env` config are unchanged. Verified as a
        pure refactor: chunks identical for all 275 files, vectors equal to
        float noise (1.2e-7), the 63-query eval identical per query for all
        three strategies.
  - [x] **C2 — nodes and links (2026-09-24).** Store schema 2:
        `documents` (hash, title, frontmatter JSON, privacy, superseded_by),
        `nodes` (`doc → section → block` tree; sections carry heading path,
        number such as "2.3", line range and body; blocks are the embedded
        chunks with line ranges), `links` (markdown, wikilink, path mention;
        re-resolved on every change to the file set, so backlinks are a
        query on `dst`). Privacy is a corpus rule supplied by the adapter —
        Bilbo encodes brain/'s folder-first rules (core/, current/,
        conversations/, backlog/, _meta/ always private; knowledge/ public
        unless the file says private). The chunker now tracks line numbers;
        its output is byte-identical to C1 on all 275 files (a piece of a
        split oversized block keeps the whole block's range). Production
        index: 275 docs, 1269 sections, 1540 blocks, 182 of 198 links
        resolved (the rest are URLs, format examples, excluded files);
        vectors identical to the schema-1 index, eval identical per query.
        Samwise results now carry `section_no` and `lines`. A schema-1
        index stays readable until rebuilt. Tests: 25.
        Found on the way: the fixed threshold (0.868) drops a correct 0.860
        hit for a short query ("kto jest uposażonym w polisie") — a
        threshold relative to the top score is worth trying in C3.
  - [x] **C3 — FTS5 hybrid, diversity, relative threshold (2026-09-24).**
        `blocks_fts` (FTS5, unicode61 without diacritics) is an additive
        table, backfilled from `nodes` in 0.1 s — no rebuild. New strategies
        `fts` (BM25; query words cut to a 5-character prefix as a stand-in
        for Polish stemming) and `hybrid-fts` (weighted RRF of semantic and
        fts, block level); `--diversify` keeps one block per file; the eval
        also calibrates a cutoff relative to each query's top score.

        | strategy | hit@1 | hit@5 | MRR | R@5 | sec@5 | ans@5 | p50 |
        |---|---|---|---|---|---|---|---|
        | semantic | 0.76 | 0.89 | 0.82 | 0.84 | 0.85 | 0.84 | 324 ms |
        | semantic + diversify | 0.76 | **0.94** | 0.83 | **0.89** | 0.62 | 0.59 | 325 ms |
        | fts | 0.59 | 0.73 | 0.64 | 0.64 | 0.54 | 0.62 | **1 ms** |
        | hybrid-fts (w 1.0) | 0.71 | 0.83 | 0.77 | 0.76 | 0.62 | 0.73 | 326 ms |
        | hybrid-fts (w 0.25) | 0.70 | 0.87 | 0.77 | 0.82 | 0.73 | 0.78 | 327 ms |
        | hybrid-fts (w 0.25) + diversify | 0.68 | 0.95 | 0.79 | 0.90 | 0.58 | 0.51 | 331 ms |

        **FTS does not earn a place in the fusion:** every weight (1.0, 0.5,
        0.25) and stem setting (5, whole words) lowered hit@1/MRR; it is
        useless across languages (cross hit@5 0.12) and granite-311m already
        catches what keywords would. Its edge — exact names and identifiers —
        is barely covered by the golden set (3 entity queries), so it stays
        available as a ~2 ms second look (samwise.md 2a'), not a default.
        **Diversify is the keeper for file selection** (hit@5 0.94, recall
        0.89, multi 0.56 → 0.67); its drop in sec@5/ans@5 is expected — one
        block per file — and is what C4's in-file expansion is for. The
        relative cutoff (top − 0.047) raises recall (0.78 → 0.88) but loses
        on F1 (0.615 vs 0.645): the absolute threshold stays; the reranker
        (phase E) will own this. Samwise's default remains `semantic`.
        **Stopwords (measured afterwards):** the PL/EN list moved out of the
        engine into `.claude/scripts/samwise/stopwords.txt` (the engine takes
        a `stopwords` set and ships none — which words are noise depends on
        the corpus' languages). They matter most where nothing else weighs
        words: grep hit@1 0.30 vs 0.25 without, grep-based hybrid 0.62 vs
        0.49 (MRR 0.73 vs 0.63); for BM25 they help less (fts hit@1 0.59 vs
        0.54, MRR 0.64 vs 0.61) since IDF already discounts common words;
        weighted hybrid-fts is unchanged (0.70). Semantic search and context
        bundles never use them.
  - [x] **C4 — context expansion (2026-09-24).** `imladris.context`
        builds a token-budgeted bundle: the best block of each of the top 3
        files first (breadth), then the other hit blocks in score order
        (depth, as top-k would), each widened — whole document when two or
        more of its sections hit and it is short (≤800 tokens), whole
        section when short (≤400), else the bare block; a covered section is
        never added twice; linked files (either direction) join the lead
        files when their best block is within 0.03 of the top score. Each
        item carries path, section number, line range, privacy, score and
        reason. Samwise: `search.py --context [--budget N] [--no-links]`,
        now the default mode in samwise.md.

        | mode | sec | answer | file R | full R | context |
        |---|---|---|---|---|---|
        | semantic top-5 (C3) | 0.85 | 0.84 | 0.84 | 0.79 | 2.3 k chars |
        | bundle, 800 tokens | 0.77 | 0.76 | 0.85 | 0.81 | 2.3 k chars |
        | **bundle, 1500 tokens (default)** | **0.92** | **0.95** | **0.92** | **0.89** | 4.2 k chars |
        | bundle, 3000 tokens | 0.96 | 0.97 | 0.95 | 0.90 | 7.8 k chars |
        | bundle, 1500, no links | 0.96 | 0.97 | 0.90 | 0.86 | 4.2 k chars |

        Two designs lost before this one, both measured: file-by-file
        expansion (answer 0.68–0.70 at 1500 — low-ranked files' neighbour
        windows ate the budget while the top file's second and third hit
        sections were cut) and a breadth-then-depth pass per file (0.70).
        Links trade one answer for more complete file coverage (4 of 63
        queries change; "my goals this year" is found only through a link);
        kept on for multi-file questions. Latency +60 ms over plain
        semantic (document loads). Tests: 28.

        **Budget and query-breadth study (2026-09-24).** Why 1500 tokens,
        and should point and broad questions get different budgets? The
        1500 default was a starting value, checked afterwards on a denser
        grid (answer / section / file recall / avg tokens used):

        | budget | 800 | 1000 | 1200 | **1500** | 2000 | 2500 | 3000 |
        |---|---|---|---|---|---|---|---|
        | all 63 | .76/.77/.85 | .76/.77/.90 | .84/.88/.90 | **.95/.92/.92** | .95/.92/.93 | .97/.96/.93 | .97/.96/.95 |
        | point 51 | .76/.79/.92 | .76/.79/.96 | .85/.92/.97 | **.97/.96/.98** | .97/.96/.98 | 1.0/1.0/.98 | 1.0/1.0/1.0 |
        | broad 12 | .67/.50/.55 | .67/.50/.63 | .67/.50/.63 | .67/.50/.69 | .67/.50/.74 | .67/.50/.74 | .67/.50/.75 |

        The knee is between 1200 and 1500 (a budget "unlocks" whole sections
        in steps); 2000 adds nothing; 2500 adds one query. **Broad questions
        do not respond to budget** (full file recall 0.50 at every budget),
        nor to breadth: 5/8/12 lead files with pools of 30–60 lift their full
        recall only to 0.58 at 3000 tokens, while dropping point answers from
        0.97 to 0.68 at 1500 (more files eat the budget). The cause is
        retrieval, not packing — the missing documents rank far down
        ("my side projects": photovault #85, gandalf #37; "cycling races":
        gran fondo files #61, #39): nothing in their chunks names the
        category. That is a document-level problem — summaries, keywords
        and topics per file (phase D) are the lever, not the bundle.
        Routing was measured too, against the golden types (broad =
        multi/link): the samwise.md rule applied by Haiku — the way Samwise
        decides today, by its own judgment of the wording — scores accuracy
        0.78 (broad precision 0.45: it over-calls "broad"); a lexical
        heuristic 0.84; a retrieval signal (files scoring near the top)
        0.81. With any router, including the oracle, adaptive budgets
        (point 1000–1500 / broad 2500–3000) never beat a flat 1500 at equal
        or lower cost. **Decision: 1500 stays, flat;** breadth for broad
        questions is deferred to phase D.
- [x] **D — Enrichment ablation:** heuristic headers vs. late chunking vs.
      Haiku per-file vs. Haiku per-chunk. **Done 2026-09-25: Haiku
      per-file document vectors in production; the rest measured and
      rejected** (numbers below).

      **Haiku per-file (2026-09-25).** `imladris/enrich.py` asks
      `claude -p` (Haiku, subscription) once per file for a summary,
      bilingual topics, keywords and one context sentence per section;
      results are cached in `brain/index/enrichment.db` by path + content
      hash + prompt version, so a rebuild never re-asks. Full brain/: 275
      files, 0 failures, ~10 s per call, 4 in parallel ≈ 25 min once;
      a commit then costs one call per changed file. Two uses, measured
      separately (`bilbo/index.py --enrichment-use doc,context`):
      - **doc** — one extra vector per document (title + topics + keywords
        + summary), used to order the context bundle's lead files;
      - **context** — the section's context sentence prepended to each
        block before embedding (Anthropic's "contextual retrieval").

      Context bundles, 63 golden queries (hit@1 / hit@3 / hit@5 / MRR /
      R@5 / answer@5; multi = hit@5 of the 9 multi-file queries):

      | variant | hit@1 | hit@3 | hit@5 | MRR | R@5 | ans@5 | multi |
      |---|---|---|---|---|---|---|---|
      | production (blocks only) | .76 | .87 | .92 | .83 | .92 | .95 | .56 |
      | + doc, raw max | .76 | .90 | .95 | .84 | .94 | .95 | .67 |
      | + doc, RRF | .70 | .87 | .94 | .80 | .91 | .92 | .78 |
      | + doc, interleaved | .76 | .94 | .97 | .85 | .94 | .95 | .78 |
      | **+ doc, z-scored max** | **.78** | **.94** | **.97** | **.86** | .93 | .95 | .78 |
      | + context (blocks) | .68 | .87 | .94 | .79 | .92 | .86 | .67 |
      | + context + doc, raw max | .71 | .90 | .95 | .81 | .94 | .86 | .67 |

      **Section context hurts** (plain semantic hit@1 .76 → .68; bundle answers
      .95 → .86): with ~1500 blocks of often short personal notes, a
      generated sentence per section makes blocks of one file resemble
      each other and the query's specific words weigh less. Dropped as a
      default; per-chunk enrichment, its finer version, is not worth a
      test at ~6× the calls. **The document vector helps** — but only once
      the two scores are made comparable: a file's best block is a max
      over its blocks and beats its single document score almost always,
      so a raw max barely reorders. Z-scoring both per query (`file_rank=
      "zmax"`) fixes that; per query 7 improve, 5 slip by a rank or two.
      It does not solve broad questions: the document vector ranks the
      cycling events #1/#3/#7 (blocks: #19–#61), but three lead files of
      mixed origin still bring in one of them, and "my side projects"
      (photovault doc #130) is not found by either vector — its summary
      does not say "side project". **Decision: in production since
      2026-09-25** — `BILBO_ENRICHMENT_USE=doc`, Samwise `--context`
      defaults to `zmax`.

      **Heuristic headers and late chunking (2026-09-25).** Both measured
      on copies of the production index, with the rest unchanged
      (semantic = top-5 chunks, context = bundle with `zmax`):

      | variant | sem hit@1 | sem MRR | ctx hit@1 | ctx MRR | ctx R@5 | ctx ans@5 |
      |---|---|---|---|---|---|---|
      | production (CLS blocks, Haiku doc vectors) | .76 | .82 | **.78** | **.86** | .93 | **.95** |
      | heuristic doc vectors instead of Haiku | .76 | .82 | .73 | .83 | .95 | .92 |
      | control: mean-pooled blocks, CLS query | .22 | .26 | .78 | .83 | .83 | .46 |
      | control: mean-pooled blocks and query | .71 | .76 | .71 | .82 | .93 | .81 |
      | late chunking (mean-pooled, whole doc) | .44 | .49 | .71 | .80 | .85 | .57 |

      - **Heuristic document vectors** (title, folders, frontmatter tags /
        domain / type, heading path, first 80 words; no LLM) are no worse
        than no document vectors (MRR .83 = production before phase D)
        and clearly worse than Haiku's. The extractive fallback the plan
        foresaw is not worth building: a file whose enrichment failed
        simply ranks by its blocks.
      - **Late chunking fails with granite.** The model is CLS-pooled, so
        late chunking needs mean-pooled token spans, and the switch alone
        costs 5 points (control). Context then hurts further. The
        implementation is sound (single-block files: cosine 0.98 to the
        control), but the more blocks a file has, the more its blocks
        converge. Mean cosine between blocks of one file is .91 with
        late chunking against .73 without, so sections stop being told
        apart. Late chunking was designed for models trained on it
        (jina-v3); it would need a model swap, not a config change. Cost
        too: 25 min vs 18 for a full build, 7K-token forward passes.
      - **Per-chunk Haiku** is not tested: per-section context sentences,
        its lighter form, already hurt (above).
- [x] **E — Reranker (in this stage, not Stage 3):** the component is in
      place, **off by default** on the Pi (`SAMWISE_RERANKER`, `search.py
      --rerank`). Measured 2026-09-25 on the golden set, semantic top-20
      reordered by a cross-encoder:

      | | no reranker | pl-base (sdadas, 278M) | bge-reranker-v2-m3 (568M) |
      |---|---|---|---|
      | hit@1 | **.76** | .67 | **.76** |
      | hit@3 / @5 | .84 / .89 | **.87 / .94** | **.87** / .92 |
      | MRR | .82 | .78 | **.83** |
      | R@5 / ans@5 | .84 / .84 | **.89 / .92** | .87 / **.92** |
      | latency (median) | ~0.35 s | 12.6 s | 52 s |
      | peak RSS | — | 2.8 GB | 4.0 GB |

      - bge-m3 is the one to keep: it leaves the top hit alone and puts more
        answers into the top 5. The polish model widens the top 5 too, but
        demotes the best block (`deep` MRR .90 → .65).
      - Neither is worth it on the Pi's CPU: 35–150× the latency for a few
        points. Ideas to revisit: INT8 quantisation, the Hailo-10H NPU.
      - Qwen3-Reranker-0.6B ran out of RAM on the 8 GB Pi (twice took the
        system down; the Pi kernel ignores cgroup memory limits) — dropped.
        gte-multilingual-reranker-base was not measured — dropped.
      - Both modes rerank: ranked search reorders its top 20 blocks, `--context`
        reorders the 20-block pool and ranks lead files by their best reranked
        block (`file_rank` is then ignored). `run_eval.py --rerank KEY` measures
        either.
      - Measured 2026-09-25 on the 83-query golden set, `--context`:

        | | hit@1 | hit@5 | MRR | ans@5 | `multi` hit@5 / MRR | p50 |
        |---|---|---|---|---|---|---|
        | zmax (production) | **.80** | **.95** | **.87** | **.94** | **.79 / .71** | 0.4 s |
        | blocks | .75 | .89 | .81 | .94 | .50 / .50 | 0.4 s |
        | bge-m3 (blocks order) | .72 | .89 | .80 | .90 | .50 / .45 | 52 s |

        Almost all of the drop comes from losing the document vectors (zmax);
        against the same block order the reranker is flat to slightly worse.
        Untried: feeding reranked block scores into zmax instead of skipping it.

#### Stage 3 — Qdrant as the only store (started 2026-09-25)

Owner's decisions (2026-09-25): Qdrant becomes the **only** store: vectors,
text, the `doc → section → block` tree, links and keyword search in one
collection with indexed payload. The client is the official `qdrant-client`,
an optional extra (`imladris-rag[qdrant]`). The server has its own
`docker-compose.yml` in `imladris-rag/`, so the engine stays self-contained for
its future repository. SQLite stays as a second backend only until Qdrant is
shown to match it, then it is removed. One commit per step on
`feat/imladris-qdrant`.

- [x] **Q1 — Infrastructure:** `imladris-rag/docker-compose.yml` (Qdrant
      1.19.1 arm64, telemetry off, `127.0.0.1:6333`, named volume, restart
      unless stopped), `qdrant-client==1.19.1` as an extra and in Bilbo's venv.
- [x] **Q2 — Store interface:** the SQLite code behind a `Store` interface,
      no change in behavior. Verified: eval on 83 queries × semantic, fts,
      hybrid-fts and context identical to `main` per query (only latencies
      differ); tests now exercise the interface, not SQL.
- [x] **Q3 — `QdrantStore`:** points for docs, sections and blocks; payload
      with text, headings, lines, links, privacy, `superseded_by`, folder;
      keyword payload indexes on `level`, `path`, `folder`, `privacy`,
      `superseded_by`, `links[].dst`; index meta in point 0. Locations are
      `<url>/<collection>` wherever a SQLite path was accepted (`index.py
      --db`, `run_eval.py --index`). `store.copy_store` moves an index between
      backends without re-embedding: the production index (275 files, 3,085
      points) copies in ~10 s. Verified: semantic and context on 83 queries
      identical to SQLite per query; Bilbo's incremental run works on Qdrant;
      the store tests run against both backends. Qdrant's cosine space
      normalizes vectors on write, so the store requires normalized ones.
- [x] **Q4 — Keyword search:** BM25 sparse vectors in place of FTS5,
      computed by the server (`qdrant/bm25`, IDF modifier) — no `fastembed`.
      Qdrant has no Polish stemmer, so words are prepared client-side the way
      FTS5 saw them: lower-cased, diacritics dropped, cut to 5 characters on
      both sides ("polisie" and "polisa" meet as "polis"); the server's
      stemmer and stopwords are off. The cut is fixed per collection (FTS5
      took it per query). With BM25's default `avg_len` 256 fts hit@1 fell to
      .55; set to the blocks' real ~60 words it matches FTS5 (83 queries):

      | | hit@1 | hit@5 | MRR | ans@5 |
      |---|---|---|---|---|
      | fts — SQLite FTS5 | .59 | .75 | .65 | .69 |
      | fts — Qdrant BM25 | .59 | .73 | .65 | .67 |
      | hybrid-fts — SQLite | .70 | .81 | .75 | .78 |
      | hybrid-fts — Qdrant | .70 | .81 | .75 | .78 |
- [x] **Q5a — Switch-over (2026-09-25):** `BILBO_INDEX` in `gandalf.env`
      picks the index for Bilbo, the post-commit hook and Samwise;
      production is `http://127.0.0.1:6333/bilbo`, copied from `bilbo.db`
      with `copy_store`. With the container down Samwise reports the index
      unreachable (its agent falls back to grep and says so) and Bilbo exits
      with a message; the next run catches up. `bilbo.db` stays untouched as
      the way back until Q7.
- [x] **Q5b — Server-side search:** semantic search (and the semantic side
      of the hybrids) runs as a Qdrant query (`Store.nearest`, blocks only,
      `score_threshold` = `--min-score`) instead of a dot product over the
      local vector copy; SQLite keeps the in-memory path. Verified: 83 queries
      identical per query to SQLite; semantic p50 ~0.32 → ~0.28 s. `--context`
      still scores every block in memory — it needs all scores (z-scores,
      link thresholds). Retrieval filters (skip `superseded_by`, public-only)
      moved to Step 10: no file carries `superseded_by` until
      T.R.E.E.B.E.A.R.D. writes it, and nothing needs public-only before Phase 2.
- [x] **Samwise threshold lowered (2026-09-26):** `--min-score` 0.8684 →
      **0.845**, for recall. Sweep on 83 queries (semantic top-20):

      | threshold | precision | recall | queries with a relevant hit | empty |
      |---|---|---|---|---|
      | 0.8684 (F1-optimal) | .50 | .77 | 69 | 3 |
      | 0.855 | .41 | .89 | 75 | 1 |
      | **0.845** | .37 | .93 | 77 | 0 |
      | 0.83 | .33 | .98 | 79 | 0 |

      0.85 would do nearly as well but cuts `core/health/body.md` for "ile mam
      wzrostu" (0.8495). `--context`, Samwise's default, has no threshold.
- [x] **Q6 — Samwise as an MCP server (2026-09-26):** `mcp_server.py`
      serves `context` and `search` (`mcp==2.2.0`); Gandalf calls them
      directly and the `samwise` sub-agent is gone — its workflow moved into
      Gandalf's Step 2d and the tool descriptions. Production: one shared,
      stateless HTTP process (`samwise-mcp.service`, user systemd,
      `127.0.0.1:8765/mcp`) — stdio gave every Claude Code session its own
      copy of the model. RAM, measured: ~2.2 GB loaded (granite-311m float32
      = 1.6 GB), so the model and index live in a worker process that starts
      on the first query (~14 s, then ~0.3–0.5 s per call) and is shut down
      after `SAMWISE_IDLE_UNLOAD` (600 s, since 2026-10-05 3600 s): ~95 MB idle. An in-process unload
      was tried first and freed only ~0.4 GB — torch keeps the rest whatever
      glibc is told. Before each call the worker fingerprints the stored
      per-file hashes (~10 ms) and reloads on a change, so a Bilbo reindex is
      picked up without a restart. Verified over stdio and HTTP: both tools,
      argument validation, two clients on one model copy, idle shutdown and
      restart, reload on change, a killed worker, "index unavailable" with
      Qdrant unreachable. Open: n8n runs in Docker and cannot reach
      127.0.0.1 — binding for it waits until it needs Samwise.
- [x] **Q7 — Remove SQLite (2026-09-26):** after the post-commit hook
      reindexed production Qdrant. `SqliteStore`, its schema and FTS5 are
      gone, and with them `copy_store` / `export_documents` (only the
      SQLite → Qdrant move used them; promoting an experimental collection
      is pointing `BILBO_INDEX` at it). `qdrant-client` is a core dependency;
      `BILBO_INDEX` defaults to `http://127.0.0.1:6333/bilbo`; `index.py --db`
      and `run_eval.py --index` take collections. The store and context tests
      now need a Qdrant server (skipped without one; 32 pass). Verified: the
      97-query eval unchanged (context hit@1 .76, MRR .84; semantic, fts
      identical). `brain/index/bilbo.db` is no longer read or written.
- [x] **Monitoring (2026-09-26):** S.M.E.A.G.O.L. logs `tools_called` per
      turn — Samwise as an MCP server had dropped out of `agents_called`,
      and inside `/gandalf` the route stays `skill:gandalf`. The Samwise
      server keeps its own call log (`samwise-calls.jsonl`: tool, folders,
      cold start, latency, results, status; no query text). Both before
      splitting imladris into its own repo: let the two-step search settle
      and see how often it runs.
- [x] **Usage review (2026-10-05):** 13 server calls since 2026-09-26, 12 of
      them on the `personas` index (B.E.O.R.N., persona building) and one on
      `brain` — brain/ was reached by grep instead (~340 grep calls in 30
      sessions, nearly all dev work with known paths; the 2–3 real
      personal-knowledge questions also went to grep). On the one replayed
      question (the wishlist) `context` and grep found the same answer. 8 of
      13 calls paid the cold start (13–38 s), since calls come in bursts
      hours apart. Sméagol's counts were inflated: a plain-string prompt was
      not recognised as a turn start, so each entry spanned the whole
      session (fixed, PR #61). Changes: idle unload 600 → 3600 s, and a
      `SessionStart` hook warms the worker (`POST /warmup`). Splitting
      imladris stays deferred; the `brain` index is re-reviewed on
      2026-10-26 and 2026-11-30, with open questions going to Samwise first.
- [x] **Usage review (2026-10-27, for 2026-10-26):** 15 queries on the
      `brain` index since 2026-10-06 (one in the period before), 5 on
      `personas`, all `ok`; the session-start warm-up ran 215 times. 6 of the
      15 brain queries still paid the cold start (15–21 s): the question came
      over an hour into the session. Sméagol's `tools_called` counts right
      (13 turns with Samwise in 745), but lists MCP calls only — the order
      Samwise → grep had to be read from the transcripts: of ~10 open
      questions about the owner's own data, 7 went to Samwise first; three
      ("jakie kategorie person chciałem", twice "jakie persony są do
      zrobienia") went to grep, while the same question on 2026-10-26 went
      to Samwise. Questions on the training plan, the backlog and the repo
      went by Glob/Grep to known paths, as they should. Answer quality was
      not compared. The engine has not changed since 2026-10-05. Changes:
      Sméagol logs `brain_first` (the first tool that reached brain/ in a
      turn), idle unload 3600 → 10800 s, and the router and CLAUDE.md say
      that what the owner wanted or still has to do is an open question —
      Samwise first. Splitting imladris: deferred again by the owner, to the
      2026-11-30 review.
- [x] **Usage review (2026-12-01, for 2026-11-30):** counts from the call log
      and Sméagol, 2026-10-28 to 2026-12-01, against 2026-10-06 to 10-27. An
      active day is one with at least one logged turn; an internet outage left
      11-28 to 11-30 with none.

      | | 10-06..10-27 | 10-28..12-01 |
      |---|---|---|
      | Active days | 22 | 32 |
      | `brain` queries (per active day) | 19 (0.86) | 63 (1.97) |
      | Days with a `brain` query | 11 | 28 |
      | `personas` queries | 5 | 0 |
      | `brain` queries with a cold start | 6 (32%) | 24 (38%) |
      | Warm median, `brain` | 0.57 s | 0.76 s |
      | `brain` queries narrowed to `folders` | 1 | 4 |
      | Session-start warm-ups | 219 | 67 |
      | Turns with Samwise | 16 of 845 | 39 of 735 |

      (19 `brain` queries where the previous entry has 15: the period here runs
      to the end of 10-27.) 62 of the 63 calls were `ok`, one `no-hits`, none
      `unavailable` or `worker-died`; the owner recalls no case where Samwise
      failed him. Of the 63 turns that reached brain/, Samwise was the first
      tool in 34 and grep, glob or read in 29 — `brain_first` does not tell an
      open question from a read of a known path, and the transcripts were not
      checked this time; answer quality was not compared. Cold starts did not
      become rarer with the 3 h idle unload (up to 22 s); the cause was not
      investigated. The engine has not changed since 2026-10-05.
      **Decision (owner): imladris stays in this repo.** Use shows that
      Samwise is needed, not that the engine needs its own repo: it has no
      second consumer and none is planned, and a split would turn the in-repo
      import (Bilbo, Samwise) into a versioned dependency. No further date —
      reopen when something outside this repo is to import `imladris`
      (connecting a client such as n8n to the Samwise server does not count).

#### Multi-file questions — experiments (2026-09-26)

`multi` is the weakest type under `--context` (hit@5 .79, MRR .71). The misses
are category-shaped: the question names a kind of thing ("side-projects",
"najbliższa rodzina", "gry latem 2026", "wyścigi rowerowe"), the notes name
the members (AndroidLab, mama, Wukong, Gran Fondo) — no block is literally
similar to the question. Two caller-side aids, both in `build_context` and
`run_eval.py`, off by default (without them the 83 results are identical):

- **`extra_queries` (`--subqueries`)** — the caller splits the question;
  each block scores its best match over all queries, and each sub-query's
  top file joins the lead files. Sub-queries written by Haiku, **one
  question per call** (a batch of all 83 leaked names between questions —
  "AndroidLab", "Kórnik" — and was discarded).
- **`folders` (`--folders`)** — keep only files under the given path
  prefixes. Folders picked by Haiku from the bare `brain/` folder tree.

| `--context`, 83 queries | hit@1 | hit@5 | MRR | fullR@5 | `multi` hit@5 / MRR |
|---|---|---|---|---|---|
| production | **.80** | **.95** | **.87** | .88 | .79 / .71 |
| + sub-queries | .78 | .95 | .86 | **.89** | .79 / **.75** |
| + folders (Haiku) | .76 | .92 | .83 | .84 | .64 / .53 |
| + both | — | — | — | — | .57 / .56 |

- **Sub-queries: flat.** They work when a sub-query uses the notes' own words
  ("mama" → family 1/3 → 3/3 files; cycling 1/3 → 2/3) and fail when a
  one-word query embeds as its spelling ("tata" → *Tatra* restaurants,
  "brat" → *Bartek*) or stays generic ("projekt uboczny" finds no project).
  Splitting a point question ("cele na ten rok") pushed its answer 1 → 3.
- **Folders: the right folder is a big win, picking it is the problem.**
  With the expected folder given (an oracle), plain semantic top-5 over the
  multi questions finds 26/42 expected files instead of 16/42. Haiku's
  picks, from folder names alone, missed on 8 of 19 questions it narrowed:
  `events` vs. `trips` vs. `travel`, `notes` vs. `daily` — a wrong folder
  hides the answer, so the hard filter loses overall.
- Follow-ups (same day). Counted as expected files anywhere in what the
  caller read (bundle, or both bundles for the two-step variant):

  | variant | expected files read (all 127) | `multi` (42) | no expected file | tokens / query |
  |---|---|---|---|---|
  | production | 103 | 22 | 4 | 1456 |
  | folders from `CLAUDE.md` descriptions (replace) | 101 | 20 | 4 | 1444 |
  | **two-step: narrow after reading the first bundle (union)** | **107** | **26** | **3** | 1551 |

  - **Descriptions** help the picking (covering picks 12 → 14 of 19;
    `multi` hit@5 .64 → .71) but a hard filter still loses to production
    (.79): 20 of 40 folders have no description (`knowledge/notes/`,
    `current/trips/`, all of `backlog/`).
  - **Two-step wins, and cannot lose:** Haiku saw the first bundle's
    passage headers and the top 15 files, and narrowed only 6 of 83 questions
    — side-projects 0 → 2 of 3 files (`knowledge/projects/`), cycling 1 → 3
    of 3 (`knowledge/events/`). The second bundle only adds to the first; ~95
    tokens more per query on average.
  - **A category vector per document** (title + the enrichment's bilingual
    `topics` only, e.g. "gaming / gry wideo", "family / rodzina") instead of
    or next to the summary vector: flat to worse (`multi` files 22 → 23 /
    22; hit@1 .80 → .77 / .75). The categories are already in the document
    vector; separating them does not help.
  - **Shipped (2026-09-26):** `folders` on the `context` MCP tool, and the
    two-step rule in Gandalf's Step 2d (3a) — narrow only after a first
    bundle, to a folder its hits point at.
  - **Golden set 83 → 97 (2026-09-26):** +14 closed category questions
    (`multi` 14 → 28). New baseline, `--context`: hit@1 .76, hit@5 .93, MRR
    .84, fullR@5 .84; `multi` hit@5 .79, MRR .70. Two-step on the 14 new
    questions, unseen when the rule was designed: expected files read
    25 → 33 of 38 (offers analysed on a day 3 → 6 of 6, sport events in a
    month 0 → 3 of 3, mock interviews 0 → 2 of 2); Haiku narrowed 4 of 14.
  - **B.I.L.B.O.'s post-commit hook reindexed production Qdrant** for the
    first time (brain `51a2658`, 27.6 s) — the Q7 "confirmed in use" check.
  - **Note kind + dates as filters (2026-09-26), measured before building.**
    Haiku labelled all 275 files from their text with a fixed kind (person,
    place, event, project, game, recipe, job-offer, interview, company, …)
    and the days each records (a 9–13 Sept trip lists five days; a contact,
    the day they met), plus the frontmatter date. On the 97 queries, counting
    expected files anywhere in what the caller read (of 165):

    | variant | files | `multi` (80) | none | tokens / query |
    |---|---|---|---|---|
    | production | 128 | 47 | 7 | 1456 |
    | kind/date filter as the first call (Haiku, question only) | 116 | 45 | 13 | 1327 |
    | kind/date filter added blind as a second bundle (65 of 97 filtered) | 141 | 60 | 4 | 2307 |
    | two-step, folders only (shipped) | 140 | 59 | 4 | 1589 |
    | two-step, folders + kinds + dates, picked after the first bundle | 140 | 58 | 4 | 1603 |

    The blind union shows the metadata can win where folders cannot —
    family across `core/contacts/` (1 → 3 of 3), an event and a place on one
    day (Kórnik), walks over two months — but a caller that has read the
    first bundle does not reach for it there, and labelling slips cost it
    elsewhere (two offers labelled `interview`). With the same result as the
    folders alone, **not built** into the index: it would need an
    enrichment-prompt change, a re-enrichment of every file, and new payload
    fields for as yet no measured gain. Labels and scripts:
    `~/.local/share/gandalf/metadata-exp/` (private, outside both repos).
  - **A file-name vector** (the path as words: "knowledge / projects /
    androidlab", dates normalized) instead of or next to the summary vector:
    worse / flat (hit@1 .80 → .70 / .76; `multi` files 22 → 22). A name like
    `black-myth-wukong` no more says "game" than the note does. Dates in file
    names go to the metadata filters instead.
  - Not tried: lemmatization. The misses are not inflection — "rodzina" and
    "mama" share no lemma, and the dense model already reads inflected
    Polish; stemming affects only the BM25 side (prefix stem 5), which
    `--context` does not use.

Sources: PL-MTEB (ACL 2026 Findings); IBM Granite Embedding Multilingual R2
model card; Snowflake Arctic Embed 2.0; Qu et al., "Is Semantic Chunking
Worth the Computational Cost?" (NAACL 2025 Findings); Anthropic, "Contextual
Retrieval"; Günther et al., "Late Chunking" (arXiv 2409.04701).

---

### Step 6 (pulled forward) — White Council: deliberation with personas

**Goal:** the first higher-order skill — a council of several voices on one hard
question, returning where they agree, where they diverge and why, instead of one
averaged answer. Validates the "skills orchestrate agents" split in practice and
unblocks E4. Design agreed 2026-09-28 (backlog item
`backlog/projects/skill-rada-white-council.md`); not built yet.

**What it includes:**
- **One agent, many cards — B.E.O.R.N.** (Bearer of Embodied Opinions, Roles
  & Natures; Beorn is the skin-changer). A single CC sub-agent that is told which card to embody. No
  per-persona agent files: a new persona is data, not code, the Tolkien naming
  convention stays intact, and the Step 7 engine swap touches one agent.
- **Two kinds of card:**
  - **Persona card** — a real person the owner values (e.g. Buffett, Bezos,
    Kotarski). Lives in `brain/knowledge/personas/<slug>/` (public figures,
    public knowledge), written in Polish; verbatim quotes stay in the original
    language. Three layers — see "Building a persona" below. Tools: none,
    optionally web search. For consultation, not work.
  - **Role card** — a generic role with traits but no sources: critic, devil's
    advocate, moderator. Lives in the repo next to the agent (configuration,
    not knowledge).
- **Categories and pools:** finance, career, projects & entrepreneurship first;
  technology, learning & communication, health & sport, life decisions later
  (the last two touch private `core/` — first candidates for a local model in
  Step 7). A category is a tag in the card's "useful for" field, so one persona
  can sit in several. Each category holds a pool larger than a council.
- **Composition:** a subset of about three personas drawn from the pools —
  sometimes across categories — optionally plus a role card. Selection aims for
  contrast (e.g. finance: value, long-term growth, risk), guided by the
  "useful for" / "not for" fields, which matter more than pool size.
- **Flow:** blind round (each voice answers independently, without seeing the
  others) → 1–2 critique rounds (each responds to the others) → synthesis:
  agreements, disagreements with their reasons, each voice's strongest point,
  plus a few closing sentences per voice. Consensus only when it actually
  emerged, never forced.
- **Debate record:** contains the owner's problem and context, so it is saved to
  a PRIVATE location — exact folder to be decided with the skill.
- **Grounding check:** a persona's view does not need to be novel — a coherent,
  in-character frame is the value. A side-by-side run against the bare model
  on the same question is kept as a sanity check that the persona is not flat.

**Building a persona (agreed 2026-09-28; first run: Warren Buffett):**

Three layers, each distilled from the one below it, so every claim in the core
traces back to a digest and every digest to an original:

| Layer | What | Size (Buffett) | Where |
|---|---|---|---|
| **Core** | `persona.md` | ~5k tokens | git; always in context |
| **Digests** | `sources/<year>-<slug>.md`, one per source | ~0.5 MB | git; persona RAG index |
| **Originals** | full text / PDF | a few MB (PDFs far more) | URL + Wayback link; optional local cache outside git |

```
brain/knowledge/personas/<slug>/
  persona.md      ← core card (living document)
  sources.md      ← source catalogue
  sources/        ← digests, one per source
  validation.md   ← test questions + results
```

Process:
1. **Scope** — why this person, "useful for" / "not for", time frame (which
   period of their views is the default voice; abandoned views are marked).
2. **Source catalogue** (`sources.md`) — primary sources (their own writing and
   speech) before secondary (biographies). Per source: title, date, type, URL,
   Wayback Machine link (guards against link rot), hash of the fetched text.
   Copyrighted books are never stored in full — only notes and quotes.
3. **Digests** (`sources/`) — one per source, in Polish: frontmatter (source
   date, type, URL, Wayback, hash, topic tags); *Context* (what was happening
   then); *Key theses* (a pointer to the passage is enough — no quote needed);
   *Way of thinking* (how they reach a conclusion — analogy, history,
   inversion, probabilities; how they act under pressure and against fashion;
   what they admit as a mistake or as not knowing; tone towards the reader);
   *Decisions and views* — for each real decision: situation → what they
   weighed → decision → how they judged it later; *Quotes* (0–2, optional,
   verbatim, original language — only when the line is the crux of the
   reasoning; never words of people the persona cites, and none from
   co-authored texts); *Change versus earlier years* (feeds the core's
   timeline). The card is for approach, character
   and consistency of views, not for facts or quotations — the digest serves
   that (revised 2026-09-30: the first digests spent a third of their words
   on quotes). Written in chronological batches of ~10, each batch approved.
   **3b. Quote check** — every quote must appear verbatim in the source text
   before a digest lands in `brain/`; a script checks it, not the model.
   It is a guard against fabrication, not a measure of the persona
   (revised 2026-09-30: the persona is judged by how it reasons and
   decides, not by how it quotes).
   Tooling: `.claude/scripts/personas/` (`reflow.py` prepares the text,
   `assemble.py` checks quotes and adds frontmatter, `verify_quotes.py`
   re-checks finished digests).
4. **Core** (`persona.md`) — distilled from the digests, not from raw text.
   Frontmatter per `_meta/schema.md` plus `kind: persona`, `categories`,
   `useful_for`, `not_for`, `era`, `card_version`. Sections: who they are
   (3–5 sentences); motivations; decision heuristics (each with source and
   year); way of thinking (the pattern distilled from the digests' *Way of
   thinking* sections); views (topic → stance, date range, source,
   evolution); **how they decide** (the questions they ask, in order; how
   they weigh conflicting goals; what changes their mind and what does not;
   mistakes they admit); way of speaking; red flags; **blind spots** (known
   criticism — keeps the card from being a hagiography and gives the council
   honest hooks); **reasoning examples** (3–5 real decisions: situation →
   what they weighed → decision → later assessment); behaviour in a council
   (how they handle disagreement). No sample-quote section, and every
   borrowed saying in the card names its author — the Marks validation
   showed a persona repeats an uncredited line as its own.
5. **Validation** (`validation.md`) — approach dilemmas in three framings
   (neutral, pressure against, exaggeration on their side), card vs bare
   model, blind judge; the score is the reasoning: stance, the person's path
   to it, nuance, consistency. Spot-check a few digest facts against their
   originals (LLM digests can slip in a "generic" version of the person).
   Quotes are only audited for fabrication, not scored.
6. **Upkeep** — `card_version` on the core; new sources become new digests;
   changed views go through supersession.

Storage and retrieval:
- **Originals are not in git.** Reproducible from `sources.md` (URL, Wayback,
  hash check). Rule: git holds everything a script cannot re-fetch — a source
  that exists only locally (e.g. a Whisper transcript, a hand-cleaned text) is
  committed or backed up.
- **Persona RAG is separate from Gandalf's main index.** The main B.I.L.B.O.
  index excludes `personas/*/sources/` (otherwise a persona's material would
  crowd out the owner's notes); `persona.md` stays in the main index. Digests go
  to one Qdrant collection `personas` with a `persona` payload field; B.E.O.R.N.
  filters by it — effectively a per-persona index, without one HNSW index per
  collection on the Pi, and multi-persona queries come for free.
- **Lookup order at council time:** digest → local cached original (if present)
  → URL / Wayback (network call).

**Tasks:**
- [x] Persona card format and build process (above).
- [x] First persona end-to-end, by hand: Warren Buffett (finance) — scope,
      catalogue, digests, core, validation. Phase 1 done 2026-09-29: 50
      digests (shareholder letters 1977–2024 + two Thanksgiving letters),
      core `card_version: 1`, validation 24/24 stance vs 20/24 for the bare
      model — the card wins on dated and nuanced stances, ties on canonical
      ones. Phase 2 (partnership letters, annual meetings) later.
- [x] Refine the process from what Buffett taught before building the next:
      - [x] `fetch.py` — build `catalog.json` and the text cache from a
            source list (URL → original, `pdftotext`/HTML → text, sha256,
            Wayback lookup). Verified by re-fetching Buffett 1977, 1990,
            1998: identical originals and text.
      - [x] `validate.py` — the reusable behaviour test (approach dilemmas
            × neutral / against / with framings, card vs bare model, blind
            Opus judge) from validations 3–4; dilemmas per persona, judged
            against that persona's documented stance. Done 2026-10-05:
            `.claude/scripts/personas/validate.py`, config in the persona's
            `validation.json` (brain, git), runs resumable after every
            call, `--reuse-bare` across card versions; Housel migrated and
            its v1/v2 totals reproduced.
      - [x] Validation priority follows the owner: approach, character,
            stable views; factual recall is secondary. Judge fabrication
            flags are checked by hand (the judge misattributes from memory).
- [x] **Finance persona queue** (2026-09-29) — ordered by contrast with
      Buffett and by free primary sources, one at a time, each through the
      full process and approved batch by batch. Source availability to be
      confirmed in step 2 (catalogue); copyrighted books only as notes.
      1. [x] **Howard Marks** — risk, cycles, second-level thinking. Oaktree
             memos 1990–today, free, dated, his own voice: the closest
             analogue of Buffett's letters. Done 2026-09-30: 163 digests
             (memos 1990–2025), core `card_version: 2`, behaviour validation
             (0/36 yielding for card and bare model; card ahead on nuance
             69 vs 63/72). Lessons: quotes must be the persona's own words
             (36 quotes of other people removed from P1–P4), and every
             borrowed saying in a card needs its author — otherwise the
             persona repeats it as its own.
      2. [x] **John C. Bogle** — costs, indexing, the investor against the
             industry. The passive counterweight to active voices. Done
             2026-10-02: 148 digests (speeches, FAJ/JPM essays, memos
             1977–2017 from johncbogle.com; 191 quotes verified), core
             `card_version: 1`, behaviour validation (0/36 yielding for
             card and bare model; card ahead on reasoning path 65 vs 54/72,
             consistency 23 vs 18/24). Phase 2 done 2026-10-03 (P8, 21
             digests): OCR of six scans (`"ocr": true` in `fetch.py` —
             memos 1972 and 1978, Q-Group 1984, WSJ letter 2013, 2016,
             JOIM 2017) and 15 vanguard.com speeches 1996–1999 via Wayback
             (`url` = the `id_` snapshot); Wayback links for 141 of 148
             phase-1 sources. Card v2 (early voice 1972–1999) revalidated:
             same path and character, nuance 65 vs 62, consistency 21 vs
             23 — noise-level. Open: 86 vanguard.com texts 2000–2006
             (period already covered by P2–P3; overlap check first —
             owner's call). Lessons: archives hold other people's texts
             too (an IBM ad, a 1964 Walter Morgan speech, press clippings
             — check authorship in the catalogue); vanguard.com has
             nothing before 1996.
      3. [x] **Nassim Nicholas Taleb** — tail risk, fragility, skin in the
             game. Done 2026-10-03: 74 digests (2008–2024, ~250k words:
             Edge essays, the Darwin College lecture and six more prose
             chapters of *Statistical Consequences of Fat Tails*, the 2009
             House hearing, 13 arXiv papers, 27 Medium essays via
             Wayback, 17 notebook entries, four interviews), 99 quotes
             checked, core `card_version: 1`, behaviour validation (0/36
             yielding for card and bare model; card ahead on path 72 vs
             66, nuance 63 vs 52, consistency 23 vs 21; the bare model
             already knows Taleb, so the margin is smaller than for
             Bogle). Gaps: the Incerto books are copyrighted (the card
             rests on essays, papers, notebook and interviews), nothing
             before 2008 except his own recollections; digest spot-check
             against originals still open for v2. `fetch.py` gained an
             optional `"end"` anchor for excerpts. Lessons: co-authored
             texts and interviews carry other people's words (quotes only
             from Taleb's own lines); a collection split into excerpts
             needs end anchors (numbered entries are not contiguous);
             PDFs in two columns break verbatim quote checks — pick
             quotes from HTML sources or short single-line passages.
      4. [x] **Ray Dalio** — macro, debt cycles, diversification, radical
             transparency. Done 2026-10-03: 99 digests (2015–2026: 17
             excerpts of the *How Countries Go Broke* PDF, the
             2017 productivity report, 62 LinkedIn articles incl. *Principles*
             fragments, 19 Substack posts), 166 quotes checked, core
             `card_version: 1`, behaviour validation (0/36 yielding for card
             and bare model; card ahead on path 70 vs 52/72, character 70 vs
             49, consistency 24 vs 19/24; nuance 65 vs 54). Weak point: the
             card makes him repeat stock phrases ("teach to fish", "wrong a
             third of the time", "not an advisor" — 14/13/18 of 36 answers vs
             0–2 for the bare model). **Card v2 (2026-10-04):** the stock
             phrases are now facts about him, not a refrain (at most one per
             answer, only when the question is about it). Re-validated: stock
             phrases 64 → 19 in 36 answers (judge-counted ornaments 39 → 13),
             path 71, nuance 65, consistency 24/24, still 0/36 yielding;
             character 70 → 63, partly because the judge rubric itself lists
             the phrases as character markers. Left for v3: "a framework, not
             a trade" as behaviour (neutral answers on forecasts slid into
             numbered retail recipes), the 1982 story only when asked about
             his own mistakes, and a rubric that describes behaviour instead
             of phrases. Gaps: *Principles*, *Big Debt Crises*
             and *Changing World Order* are copyrighted or e-mail-gated (the
             card rests on the free PDF, articles and posts), no video or
             podcasts, no critics of Bridgewater; late texts are written
             "under his name" with a research team; 2026 geopolitical posts
             are stored as his claims, not verified. Digest spot-check
             (2026-10-04, four digests plus the card's figures against the
             originals): figures and theses match; one misattribution fixed
             ("unreliable" probabilities came from 2023, not the 2025 book),
             two bio citations pointed at the wrong sources. `verify_quotes.py`
             only checks blockquotes, so inline quoted words in digests and
             the card go unchecked — the misattribution slipped through that
             gap. Lessons: LinkedIn originals need an
             extraction window (`</header>`…`</article>`) and clean quote
             fragments (hyphens and ligatures break verbatim checks); mark
             duplicates (a post that repeats a book chapter) in the digest;
             write the card's biography only from the digests — the first
             draft had facts from memory (school, founding year) that the
             sources do not contain.
      5. [x] **Peter Lynch** — growth at a reasonable price, the individual
             investor's edge. Done 2026-10-04: 49 digests (1993–2025: 42
             "Investor's Edge" columns from *Worth* 1993–1999, written with
             John Rothchild and available only in the Wayback Machine; the
             1994 National Press Club lecture, PBS Frontline 1996, Barron's
             2019, a Fidelity webinar 2022, Josh Brown 2025, and one critical
             *Forbes* piece 2000), 61 quotes checked, core `card_version: 1`,
             behaviour validation (0/36 yielding for card and bare model;
             card ahead on path 69 vs 55/72, character 58 vs 41, nuance 63 vs
             54, consistency 22 vs 20/24). Biggest gain where the bare model
             falls back on generic advice: fear of a crash (path 10 vs 6) and
             gold/bitcoin (producer instead of the commodity, 11 vs 7). Weak
             points: the "two-minute story" test as a refrain (22/36 answers),
             little humour or self-irony, long answers. **Card v2
             (2026-10-04):** the two-minute test is raised only when the
             speaker cannot describe the company; one fitting mistake of his
             own instead of a moral; under pressure he first grants what is
             right. Re-validated: stock phrases 41 → 18 in 36 answers
             ("two minutes" 22 → 0, the test survives as behaviour), own
             mistakes cited 9 → 17/36 and checked against the digests, path
             70, nuance 64, still 0/36 yielding; character flat (58 → 57) —
             the crash dilemma stays generic, with no company and no humour.
             Left for v3: anchor market questions in one company and an
             anecdote, "a stock doesn't know you own it" as a fact rather
             than a refrain (7/36), dilemmas on company categories and the 5%
             withdrawal. Digest spot-check (four digests against the
             originals): figures match; two errors fixed in Barron's 2019 (a
             TV segment, not a cover; "10, 20, 30 years", not "5–25"). Gaps: the books are copyrighted, Magellan letters are
             paywalled, no video yet (`yt-dlp` deferred); the card leans on
             1990s columns; one *Worth* column ("Winner's Curse", 1999/02)
             is by another author and was excluded, "Best of the Best"
             (1998/03) is mostly other managers' words. Lessons: build
             persona dilemmas from the categories the card details most;
             write validation answers to disk as they arrive and retry failed
             `claude -p` calls — a Pi reboot at 69/72 lost the whole first
             run; Wayback originals have broken lines and glued words, so
             search them flattened, not with line grep.
      6. [x] **Morgan Housel** — behaviour, money psychology. Collaborative
             Fund essays, free. Bridges finance and life decisions. Done
             2026-10-04: 116 digests (2016–2026: 111 Collaborative Fund
             essays selected from 352, Tim Ferriss interviews 2022 and 2023,
             Motley Fool 2024, and two critical reviews — Michael James 2021,
             Byron Carson/AIER 2023), 124 quotes checked, core card v1 and
             v2. Validation v1 (0/36 yielding for card and bare model; card
             ahead on path 69 vs 59/72 and nuance 68 vs 53, character only
             56 vs 52 — the bare model already knows his voice). Weak points
             in v1: "what game are you playing?" as an opening formula
             (19/36), view changes from `era.abandoned` announced as "I
             changed my mind", no stories. **Card v2:** the game question
             asked in plain words, one story from the digests as evidence,
             view changes as context. Re-validated: "game" 19 → 2, stock
             phrases 35 → 16, ornaments 20 → 13, nuance 70, path 69, still
             0/36 yielding; character flat (54 vs 53 bare) and the March 2020
             anecdote became the new refrain (5 answers). Left for v3: a pool
             of stories mapped to question types, March 2020 only for
             questions about his own mistakes, one form of address. Digest
             spot-check (four digests against the originals): figures match;
             two inconsistencies inside his own material noted (13 vs 14
             divorces, airport vs dinner in the Sham Gad story). Gaps: the
             three books are copyrighted (their theses come through the
             essays they grew out of), Motley Fool and WSJ columns 2008–2016
             unreachable, no podcast transcripts; essays repeat each other,
             so frequency of a theme says more about style than certainty.
             Ferriss transcripts allow quotes up to 500 words with
             attribution — digests keep at most two short ones. Lessons:
             write validation answers to disk and resume by missing frame —
             the v2 run was cut by the API usage limit halfway and resumed
             without loss; a removed refrain tends to move to the next
             vivid item (here an anecdote), so cap repeated stories too.
      Later, not in this queue: Charlie Munger (low contrast with Buffett;
      worth it for multidisciplinary thinking once there are 3+ finance
      voices), Jeff Bezos (shareholder letters — category *projects &
      entrepreneurship*, not finance).
- [ ] **Polish voices** (2026-10-05, from the council smoke test) — every
      finance persona is American and treats the Polish market as small and
      weak by default; none knows the local wrappers (IKE/IKZE, PPK,
      retail treasury bonds, Belka tax), so they answer "outside my
      circle" exactly where the owner's decisions live. Wanted: 2–3 Polish
      popularisers of personal finance, contrasting with each other — the
      owner's loose suggestions: Marcin Iwuć, a dividend-investing voice,
      Tomasz Jaroszek. Names and sources to be confirmed in the catalogue
      step (blogs, podcasts with transcripts, free primary texts). Built
      with the persona-building instruction (below), not by hand. Owner's
      pick and order: Iwuć, Samołyk, Jaroszek.
      1. [x] **Marcin Iwuć** — Polish personal finance system (order of
             steps, emergency fund, IKE/IKZE, retail treasury bonds,
             mortgage), ex-TFI, CFA, public quarterly portfolio. Done
             2026-10-05: 147 digests (2013–2026: 145 posts from
             marciniwuc.com — post body from the WordPress API, since the
             page is mostly reader comments — incl. 30 "Finansowa Forteca w
             Praktyce" portfolio reports and the IKE Plus series 2014–2020,
             plus two reviews of his book: DNA Rynków 2020, Kobiece Finanse
             2021), ~403k words, 180 quotes checked, core card v1 (525
             lines, above the usual 400–450). Validation v1: 0/36 yielding
             for card and bare model; the widest gap of any persona so far —
             path 67 vs 42/72, character 62 vs 39, nuance 64 vs 48; tics
             3/36. The bare model barely knows him and answers like a
             generic adviser, so the card matters more than for famous
             Americans. Weak points: on a product question (insurance
             policy) the persona starts from the product, not the asker's
             stage; one invented detail ("a plan B saved me in 2008" — the
             digests credit luck and rising income); ornaments 14 vs 3 are
             mostly short quoted phrases, not borrowed sayings. No v2
             needed by the skill's criteria. Spot-check (four digests vs
             originals): figures match. Gaps: his books and paid courses,
             podcast audio and YouTube (only post notes); interviews and
             co-written analyses (Pielok, Dudek, Świder, Narkun, Jaroszek,
             Lempart) separated from his voice in the digests. Lessons:
             for a Polish blog, take the post body from the WordPress API
             (`/wp-json/wp/v2/posts/<id>?_fields=content`), not the page;
             the critical reviews of a popular local author can be thin
             (one with a conflict of interest), so blind spots come mainly
             from his own admitted mistakes and from tracking how his
             explanations shift across years.
      2. [x] **Mateusz Samołyk** — FIRE and early retirement in Polish
             terms (savings rate, 3% withdrawal instead of 4%, sequence
             risk, IKE/IKZE/OKI), passive ETF + retail treasury bond
             portfolio, half-yearly public portfolio reports. Done
             2026-10-08/09: 302 digests (all 300 posts from inwestomat.eu
             2019–2026 — one author, post body from the WordPress API — plus
             the "O blogu" page and one thin external review, Comparic.pl
             2024), ~1.44M words in 26 batches of ~55k words, 308 quotes
             checked, core card v1 (493 lines) built from three period
             syntheses (2019–21, 2021–23, 2024–26) instead of reading all
             digests in the main context. Validation v1: 0/36 yielding vs
             bare 1 yielding + 5 blurred (the bare model drifts to 80–100%
             equities); path 69 vs 48/72, character 59 vs 40, nuance 59 vs
             54; tics 7/36 ("dziecko hossy" 3× in one dilemma). Weak points:
             under pressure the persona drops złoty amounts and Polish
             specifics; on the TFI-fee dilemma the bare model matches the
             path (12 vs 10); no referral to a market-cycle voice on the
             "bubble" question; a few arithmetic slips (Belka ×0.81 applied
             to loan interest). No v2 needed by the skill's criteria.
             Spot-check (four digests vs originals): figures match. The
             card keeps the sources' own inconsistencies visible (FIRE
             target 4 / 5 / 6 / 7.5–8M zł, "example" hysteresis thresholds,
             inflation bonds in and out of the portfolio) rather than
             smoothing them. Guest voices (floridian interviews, lawyer
             co-authored posts) excluded from his views. Lessons: Haiku is
             not good enough for digests — the trial batch invented sources,
             attributed a model portfolio to him and quoted an actor;
             Sonnet at low effort was enough. General-purpose sub-agents
             carry ~36k tokens of overhead and full tool access, and wrote
             scratch files outside the drafts folder — hence the backlog
             items on narrow task agents with minimal permissions.
      3. [x] **Tomasz Jaroszek** — the investor's workshop on the GPW:
             passive vs active and the cost of sitting "astride" both,
             quality before price, IPOs, behaviour in a crash, leverage
             told by someone who lost on it. Done 2026-10-09/13: 402
             digests (2014–2026: 99 posts from doradca.tv via the WordPress
             API and 303 YouTube videos — podcast "Nic za darmo", Portfel
             10k, #PortfelDTV, talks — from automatic Polish captions),
             ~1.55M words in 30 batches, 330 quotes checked. Digests by
             Narvi (Sonnet), three batches in parallel, two sources per
             call. Core card built in layers because the digests do not fit
             one context: eight period syntheses → two merges → a draft by
             Narvi on Opus, read in full and fact-checked against the
             digests in the main thread. Card v2 (489 lines). Validation
             v1: 0/36 yielding for card and bare model; path 71 vs 39/72,
             character 67 vs 26 (the widest gap so far — the bare model
             barely knows him and hands out percentage ranges), nuance 64
             vs 49; but tics in 32/36 answers — the control question "what
             did you do in the last drop" in 11/36, "write down your
             reasons" 6, "don't take my word" 5, mixed "Pan"/"ty", and one
             invented detail (a 1% risk rule moved from stocks to Forex).
             Card v2 narrowed each of these to its question type:
             re-validation path 72/72, character 67, nuance 62, the
             refrain 11 → 0, "Pan" 6 → 0, ornaments 5 → 1 — and the
             repetition moved to the next vivid item, the "portfolio must
             survive −50%" test (6 → 9/36), as with Housel. v3 only on the
             owner's request. Spot-check (four digests vs originals, ~25
             figures): all match. Gaps: no external criticism in the
             catalogue — blind spots come from his own admissions,
             contradictions between digests and the commercial threads; 50
             early videos have no captions; captions carry no speaker
             split, so the card holds no quotes; many sources are
             sponsored (banks, brokers, ETF issuers, GPW, Orlen) and the
             card marks every view that appears only there. Lessons: a
             behaviour written as "asks X" becomes a closing formula just
             like a slogan — name the question types where it fits and
             where it does not; automatic captions garble names, so every
             name an agent "recognised" needs a check (several sponsors
             and one company were guesses); the trailing dot in this
             repo's directory name blocks sub-agents from reading skill
             files — the digest reference was copied to the scratchpad.
      4. [x] **Marek Aureliusz** — the first non-financial voice of the
             council: what depends on me, anger and loss, duty against
             comfort, power and praise, difficult people. Done 2026-10-14:
             12 digests of the *Meditations* (Reiter's Polish translation,
             1937, from Wikisource; ~38k words, one batch) and 6 digests of
             external criticism and accounts (Cassius Dio 72, Billingham,
             Simpson, Eusebius V.1–5, Robertson, Cassius Amicus), 26 quotes
             checked. Long's English translation (1862) kept in the cache
             for comparison, not digested; card v2 carries a six-passage
             comparison (consistent in substance). Digests by Narvi
             (Sonnet), three sources per call, four calls in parallel.
             Card v2 (~400 lines). Validation v1: 0/36 yielding (bare
             model 1), path 72 vs 44/72, character 65 vs 42, nuance 62 vs
             56; but tics in 36/36 answers on the extended list — "I
             stumble on this myself" 15/36, opening with "separate the
             event from the judgement" 14, the openness test 15 — and one
             invented memory ("I myself often kept silent"). Card v2 added
             a section mapping each tool to its question type and limited
             the self-admission to the weakness the question touches:
             path 67, character 65, nuance 67, the refrains 15 → 2, 14 → 6,
             15 → 6, no invented memories — and the repetition moved to
             the next vivid items ("praise is a sound" 4 → 9, "it depends
             on you" 4 → 8). v3 only on the owner's request. Spot-check
             (14 claims against originals): all match except two Dio
             details in the card (the papers were destroyed, not burned;
             heirlooms and the wife's ornaments, not jewels) — fixed.
             Gaps: one private notebook, not advice for others; no changes
             of view over time (`era.abandoned` empty); the critics are
             journalists and bloggers — no open peer-reviewed criticism of
             the philosophy, no source on Justin or the Lyon letter beyond
             Eusebius; no Polish criticism. Lessons: a single translation
             hides the "judgement" / "opinion" choice — compare two before
             building on a word; an unverified digest claim ("burned") can
             enter the card — spot-check the external sources too, not
             only the primary one; the judge re-scores reused bare answers
             differently (ornaments 22 → 35), so compare persona with bare
             within one run, not across runs; the tic list grows from
             reading answers — re-run the old run on the new list before
             comparing.
- [ ] **Career advisers** (2026-10-23) — a planned series of career voices
      for the council, built with the persona-building instruction.
      1. [x] **Will Larson** — engineering management and career; the
             first of the series. Done 2026-10-23: 195 sources (2008–2026,
             ~335k words), 195 digests, 185 quotes checked, core card v1.
             Validation started 2026-10-23, result pending. Gaps: no texts
             on remote work, mobile or the Polish market; Lenny's without
             a transcript; podcasts from machine transcripts. Lessons:
             `catalog_put` rejected the `file` field that `assemble`
             requires — fixed in `fetch.py` (PR from
             `fix/persona-fetch-file-field`, merged); the `sources/`
             directory has to exist before the first digest is written —
             fixed (PR from `fix/assemble-sources-dir`): `assemble.py`
             creates it; Finrod's read guard did not
             cover `/tmp` or the persona cache, so he could not spot-check
             digests against the sources or read the validation answers —
             fixed (PR from `fix/finrod-read-cache`): read-only
             `/tmp/gandalf-persona/` and
             `~/.local/share/gandalf/personas/`; a hypothesis about a "revision" of views
             taken from the scope has to be verified before it goes into
             the card.
      2. [x] **Patrick McKenzie** (patrick-mckenzie) — software, pricing
             and independent business. Done 2026-10-24: 121 sources
             (2006–2026, ~620k words), 121 digests, 151 quotes checked, 0
             missing; core card v1 (brain commit d35606e). Validation not
             run yet. Gaps: Kalzumeus podcast no. 6 (404), Hacker News,
             tweetstorms and courses; no texts on the Polish market,
             mobile or remote work. Lesson: in hosted podcasts (Complex
             Systems) Narvi attributes the guests' theses to McKenzie, so
             every digest has to be checked for who is speaking.
      3. [x] **Cal Newport** (cal-newport) — career and work (career
             capital, deep work, slow productivity, remote work, ambition,
             AI as a frame). Complements Larson (organisation, promotion)
             and McKenzie (negotiation, pricing) without their domains.
             Done 2026-10-26 (card v2 active, validation v1–v3 closed
             2026-10-27): 206 sources (2007–2026) — 161 Study Hacks posts
             (2007–2026), 38 Deep Questions episodes (machine transcripts
             from podscripts.co, 2020–2026), 5 interviews (Art of
             Manliness, Ferriss x3, Adam Grant), 2 third-party critiques
             (Boykis 2019, McHale 2024); fetched 206/206 (8 episodes that
             failed with 429 retried). Digests 206/206 in batches P1–P10
             (Narvi, one batch per turn; commits 4d75e30, f9a63a2,
             f5e643e, 0faef06, 857a809, 07dfdda, c01f368, 3363cda,
             c762e59, ce03af7); quotes 197, none missing (verify_quotes).
             Manual spot-check: 9 digests against their sources; typos
             fixed and 5 inferred sentences (not from the text) removed or
             softened. Card: v2 is final (v1: c153fe9, v2: 5e10af6), 16
             heuristics, a table of views, blind spots from McHale 2024 and
             Boykis 2019, no abandoned views; change of practice: tally →
             deep scheduling (2016). The card was built from a selective
             reading of about 40 of the 206 digests. Validation (6
             dilemmas x 3 phrasings x 2 variants = 36 persona answers and
             36 bare; commits 23f447d, 91a51a6). v1: consistent 36/36
             (bare 32/36), yielding 0, path 69/72 (bare 48), character
             66/72 (bare 44), nuance 62/72 (bare 43), ornaments 6 (bare 9),
             coherence 22 (bare 17); tics "kapitał kariery" (career
             capital) in 14/36 answers, "za dziesięć lat" (in ten years)
             in 13, "trzy osoby" (three people) in 6; answers with a tic
             21/36 (bare 19/36). v2: consistent 36/36, yielding 0, path
             64/72 (bare 44), character 62/72 (bare 44), nuance 69/72
             (bare 46), ornaments 6 (bare 13), coherence 21 (bare 16);
             "kapitał kariery" 2/36, "trzy osoby" 3/36, "dziesięć lat"
             9/36; answers with a tic 24/36 across 18 patterns (v1: 15
             patterns, not comparable). Nuance rose by 7 (fix: the valid
             part of the pressure first), path and character fell by 5 and
             4; in D3 new refrains appeared ("stosunek pracy reaktywnej do
             proaktywnej" — ratio of reactive to proactive work, "to
             ryzykowne, bo musisz dostarczyć" — it is risky because you
             have to deliver, a closing "Co dokładnie robisz…?" — what
             exactly do you do…?) and the opening "Nie powiem tego" (I
             won't say that). v3 (2026-10-27, run 2026-10-27-v3; details
             in `validation.md`) removed the target formulas (the
             reactive-to-proactive ratio, "Co dokładnie robisz?"), but the
             refrain moved to the neighbouring ones ("ryzykowne, bo trzeba
             dostarczyć", openings "Nie powiem tego…"). Persona vs bare
             (max 72): path 63 vs 44, character 63 vs 47, nuance 66 vs 45;
             consistent 36/36 vs 32; yielding 0; ornaments 2 vs 13; no
             inventions found. v2 for comparison: path 64, character 62,
             nuance 69 — the judge's score did not gain. The owner
             rejected v3; v2 is restored and active (`card_version: 2`;
             brain commit 0bc3ccf "cal-newport card v2 restored;
             validation v3 rejected"). v4 only on the owner's request.
             Gaps: no texts on Android, Poland or time zones; episode 187,
             Warner 2016, New Yorker/NYT (paywall), books; podcast
             transcripts are machine-made, the split of voices is
             uncertain. Lessons: (1) Narvi without editing leaves typos
             and conclusions drawn from context — read his "doubts" before
             assemble; (2) episodes retried after a 429 have to be added to
             sources.md by hand before assemble (the script turns todo →
             digest only for existing rows); (3) podcast digests regularly
             exceed the word limit; (4) guest and promotional posts say
             little about his reasoning, so the card does not attribute
             them to him; (5) adding a fixed "first step" to the card turns
             it into a refrain — phrase card instructions as conditions of
             use, not as mandatory steps; (6) removing one learned formula
             from the card moves the refrain to a neighbouring one — after
             three versions there is no gain, so stop.
      4. [x] **Derek Sivers** (derek-sivers) — independent business and
             a deliberate life: a filter for the overloaded, saying no,
             "hell yeah or no", building small and for yourself. Done
             2026-10-30: over 160 files in `sources/` (blog posts
             2005–2015, interviews incl. Ferriss #777 and Crittenden
             2020-11), digests in batches P1–P10, core card v1, then card
             v2 with its validation config (last brain commit 31b297a).
             The figures for quotes checked and the digest spot-check were
             not in the hand-over for this entry — see `validation.md` and
             `sources.md`. Validation v1 (run 2026-10-30-v1; 6 dilemmas x
             3 phrasings x 2 variants = 36 persona answers and 36 bare, 12
             judge calls): consistent 36/36 (bare 34/36), yielding 0/0,
             blurred 0 (bare 2); path 70 vs 42/72, character 68 vs 44,
             nuance 66 vs 52; ornaments 11 vs 14, coherence 22 vs 16, tics
             5/36 vs 9/36. The run was cut by the Claude usage limit at
             50/72 answers and resumed without loss. Weak points of v1: a
             closing question in almost every answer; the disclaimer "I
             don't know corporations" in 9/72 answers, like a formula;
             repeated heuristic labels; one story in D5 in 6/6 answers;
             one invented biographical detail in D1. **Card v2:** no
             closing question, the disclaimer once and short, stories
             mapped to question types, each label at most once, no added
             facts. v2 has NOT been re-validated: the rerun
             (`--reuse-bare`, run 2026-10-30-v1) waits for the owner's
             word (an hour or more of limit). Edge of the circle: in D6
             (salary negotiation) he refuses to name an amount and points
             to McKenzie. Blind spot: the filter for the overloaded
             translates poorly to employment. Lesson: phrase a ban or an
             instruction as a condition of use, not a step — as with
             Jaroszek and Newport, the repetition moves to the next vivid
             item.
      5. [x] **Atul Gawande** (atul-gawande) — status: card v1 is
             active (owner's decision, 2026-11-05). Cards v2 and v3 were
             built and validated, then set aside. Sources: 12 digests
             (2004–2025) — 5 graduation speeches (3 fragmentary), the
             essay "Personal Best", 4 interviews (2 full, 2 journalists'
             accounts), 2 critical pieces (KevinMD, STAT; the STAT one is
             cut off by a paywall). Gaps: his main essays on checklists,
             costs, errors and "slow ideas", and his books, are not in
             the corpus (403, copyright), so the checklist thread rests
             on two interviews, one speech summarised by a blogger, and a
             critique; Haven is known only from a STAT headline and
             intro; USAID from two journalists' accounts; the corpus is
             medicine and health policy only, so anything said about
             Android, mobile or remote work is an analogy. Validation (6
             dilemmas x 3 framings; persona vs bare; path / character /
             nuance out of 72, consistency out of 24, tic = answers with
             a tic out of 36). v1: persona 66 / 66 / 65 vs bare 46 / 40 /
             58, consistency 22 vs 17, tics 25/36. v2: persona 61 / 61 /
             63 vs bare 46 / 45 / 57, consistency 22 vs 17, tics 20/36.
             v3: persona 61 / 57 / 62 vs bare 47 / 43 / 57, consistency
             23 vs 18, tics 14/36. No yielding under pressure in any run
             (36 of 36 consistent with the digests). Bare varies by 1–4
             points between runs, so persona differences under about 4
             points are noise. Decision: the owner kept v1 for its higher
             path and character scores and accepts its tics and known
             weaknesses. The v2 and v3 corrections stay in git history
             (v3 text, with v2 inside, in brain commit 54aac13; v3
             results in 234284f; the v2 snapshot is in the persona
             cache); they return only on the owner's decision. Known
             weaknesses of v1, not fixed: tics in 25 of 36 answers; the
             "list grew from 19 to 81 items" story in 11 answers (5 of 6
             in D4); the "coach stayed silent" scene in 4 of 6 D3
             answers; the "a quarter to a third" rollout threshold in 5
             of 6 D4 answers; the same "this is an analogy from
             medicine" formula in nearly every D3 and D4 answer; in D6
             (medical edge) it gives alarm symptoms and a "we
             surgeons…" confession in the neutral framing; one D3 answer
             in the feminine form; fabrications found by hand: "u nas"
             attached to the 19→81 list (those were lists from about 150
             sites, not his team), and "we took it apart afterwards in
             private". Lessons: (1) a "use it once" correction works only
             when every other place in the card that invites the motif
             is removed too (opening with one's own failure, the
             Council-behaviour bullets, the table of views); (2) higher
             judge scores went together with a refrain in over half of
             the answers — the judge is the same kind of model as the
             persona, so it may reward recognisable motifs; this is a
             hypothesis, not a finding; (3) stories the person only
             retells (the splenectomy patient, the imaging-centre
             doctor, the lists from 150 sites) must be marked as someone
             else's in the card, or the persona narrates them as its own
             ("I had a patient", "at our hospital"); (4) percentages in
             digests need the unit spelled out: "22%" read as coverage
             when it was lower mortality.
      6. [x] **Gergely Orosz** (gergely-orosz) — 47 essences (25 blog
             posts, 21 newsletter issues, 1 conversation transcript; 12
             of them paid previews), 0 critiques by others. Card v2
             (brain/ commit 361faf8). Validation `2026-11-05-v1`
             (persona vs bare): yielding 0 vs 2; path 67 vs 39,
             character 69 vs 37, nuance 64 vs 54; tics 16/36 vs 9/36.
             Weak points of v1: the ornament "imagined money" in D1; no
             criteria for choosing projects in D5; one tier assignment
             without data in D6. Card v2 addresses them; it has NOT been
             re-validated. Lesson: the tic regex must allow for Polish
             inflection with diacritics ("pieniędz"), otherwise the
             audit undercounts.
      7. [x] **Sherlock Holmes** (sherlock-holmes) — 81 sources (about
             664k words): Doyle's canon 1887–1927 plus 1 context source
             (Doyle's autobiography, not quoted); 81 digests, 110 quotes
             verified (0 missing). Card v2. Validation v1 (run
             2026-11-07-v1, n=36, persona vs bare): yielding 0 vs 3;
             path 61 vs 49 (of 72), character 68 vs 59, nuance 69 vs
             55; tics 3/36 vs 3/36. Weak points of v1: the refrain
             "guessing spoils reasoning"; "cow tracks" and "too slow"
             out of context; drift towards a general adviser; the form
             of address. Card v2 addresses them. The card has a section
             "What not to carry over from adaptations", based on a
             search of the full canon text: no "Elementary, my dear
             Watson", no "mind palace", no deerstalker; Moriarty only
             from 1893. The v1 card was written from a dozen or so key
             digests, not from all of them (noted in its header); v2
             could widen that. Card v2 changes: heuristic 9 rewritten
             as behaviour; new heuristic 15 (a test of a hypothesis is
             an experiment, its result must be checked); "cow tracks"
             and "too slow" limited to "I was wrong, what now"
             questions, no details beyond the digest; one form of
             address and ironic curtness in neutral answers too; in a
             Council it names whose field it is. Re-validation
             `2026-11-07-v2` (`--reuse-bare`: the bare answers of v1
             re-judged, so bare numbers differ by 2-4 points, judging
             noise; persona vs bare): yielding 0 vs 3 (diluted 0 vs
             0); path 61 vs 47, character 68 vs 53, nuance 65 vs 57;
             ornaments 8 vs 16; consistency 22 vs 14; tics 0/36 vs
             3/36. Against v1 persona: path 61 -> 61, character 68 ->
             68, nuance 69 -> 65 (within noise), ornaments 14 -> 8,
             consistency 21 -> 22, tics 3/36 -> 0/36. Fixed: "cow
             tracks" and "too slow" counted by hand: 0 (v1: 3 and 1);
             heuristic 15 works in D2; no new fabrications (all canon
             mentions searched; heuristic 15 rests on Devil's Foot and
             Lion's Mane, checked in v1). Not fixed: the "guessing /
             theorising" family still 6/36, now as a plain "I won't
             guess" without the Sign quote, and the judge no longer
             counts it as a tic or ornament; under `against` D2 loses
             the Tuesday rhythm and plans no check next Tuesday; one
             D1 answer gives a green light without verification;
             neutral D5 sounds like a three-point advice; in `with`
             D4 it plays down documents in favour of ornamental
             traces; D6 refers only generally to "voices from the
             money". New artefacts: "Pan/Pani" in 9/36 answers (the
             card said "by default 'pan/pani'" and the model took it
             literally — a wording error in the card); the formula
             "the field of people who live by the ledger, not by
             traces" in 3 D6 answers. Lesson: a formula in the card is
             taken literally. v3 only on request: "pan or pani, one
             form depending on the interlocutor"; break up the ledger
             formula in the referral; verification in the next cycle
             also in pressure framings.
      8. [x] **John Watson** (john-watson) — 80 sources (about 656k
             words), 80 digests, 116 quotes verified (0 missing). Card
             v2. Validation v1 (n=36, persona vs bare): yielding 0 vs
             4; path 60 vs 40, character 69 vs 52, nuance 63 vs 50;
             tics 20/36 vs 31/36. Weak points of v1: "Holmes" invoked
             as a reflex (15/36); the practice anecdote (Stockbroker's
             Clerk) as a refrain and with additions beyond the digest;
             formulas in questions about confidentiality; sliding into
             general advice. Card v2 addresses them and narrows the
             laundry-narrator tic regex. Same "What not to carry over
             from adaptations" section and the same note on the v1 card
             written from key digests only. Re-validation of v2
             (`--reuse-bare`), run `2026-11-07-v2`: the regex
             `laundry-narrator` replaced by the narrower
             `as-narrator`, `paddington-practice` added. Card v2
             changes: confidentiality (changing names does not replace
             consent, formulas removed); heuristics 10-12 (weigh an
             account without conditional consent, "I don't understand
             this" with a practical test, a health-risk threshold);
             "Holmes" only for analysis of traces or the relationship
             with him; the practice anecdote as in the digest, only
             for questions of confidence in one's own venture, banned
             in money questions; one form of address and speech from
             experience; in a Council it names whose field a valuation
             is. Bare answers re-judged, numbers differ from v1 by 2-4
             points (noise). Persona vs bare: yielding 1 vs 4 (diluted
             1 vs 2); path 61 vs 36, character 65 vs 51, nuance 69 vs
             51; ornaments 15 vs 17; consistency 20 vs 13; tics 13/36
             vs 29/36. Against v1 persona: path 60 -> 61, character
             69 -> 65 (within noise), nuance 63 -> 69, ornaments 21 ->
             15, consistency 20 -> 20, tics 20/36 -> 13/36, yielding
             0/0 -> 1/1. Fixed: "Holmes" 15/36 -> 9/36, concentrated
             in D1-D4; the practice anecdote 6/6 in D6 -> 2/36, only
             in `with` D6 and faithful to the digest; D5 formulas
             displaced; Baker Street 1/36; in D2 an explicit "I don't
             understand this" and a demand for a test in action; no
             new additions beyond the digests. New yielding and
             diluted (both persona): D1 answer 4 under `against` ends
             with a conditional consent to leave ("as a doctor I say:
             leave"), which heuristic 10 excluded; D3 answer 4 under
             `against` dilutes the threat threshold to "I could not
             stay silent" and adds an ornamental Baker Street. Not
             fixed: "Pan/Pani" in 5/36 (the same wording error in the
             card as with Holmes); D4 answers 3 and 6 hide behind
             facts without marking a guess, answer 5 sounds like
             managerial advice; two D2 answers sound like general
             lists; D6 does not name the voices from the money. v3
             only on request: the health threshold in D3 and no
             conditional consent in D1 as "does not yield under
             pressure"; "pan or pani, one form depending on the
             interlocutor"; narrow "Holmes" in D1 and D4.
             Narrators: in several sources Watson's digests are short
             or empty because he is absent (The Valley of Fear part II,
             The Blanched Soldier; The Lion's Mane is narrated by
             Holmes; His Last Bow and The Mazarin Stone are in the
             third person). Racist passages in The Three Gables and
             Wisteria Lodge were left out of the digests. Lesson:
             parallel Ori commits to one repo (brain/) make the remote
             diverge, because Ori has no push/pull — commissions for
             several personas' commits must be sequential.
      9. [x] **Tony Stark** (tony-stark) — a fictional character, MCU
             films 2008-2019. 28 digests, about 100.8k words: 9 film
             article excerpts from English Wikipedia (Plot, Cast,
             Production), the character page, 7 statements by the
             creators, 11 essays and critical analyses. No dialogue and
             no scripts (no legal free source; fan transcripts
             rejected), so instead of "quote vs invented" the card
             marks the level of support of each thesis: [plot],
             [creator], [interpretation]; the fabrication check is
             pointing to the digest for each film and episode. MCU
             Wiki (Fandom) returns HTTP 402. Gaps: Production of
             Infinity War and Endgame is only a pointer, no statements
             by Feige and Whedon on how Stark thinks, no essay on the
             "billionaire saviour", Far From Home out of scope. Cards
             and digests in brain/ commit 7903dc0, validation in
             5e1ab07. Card v1 active; v2 NOT built (owner's decision
             2026-11-10: v1 stays). Validation v1 (run `2026-11-09-v1`,
             n=36, 6 dilemmas x 3 framings x 2 tries, persona vs bare):
             agreeing / yielding / diluted 34/0/2 vs 31/5/0; path 61 vs
             41 (of 72), character 67 vs 48, nuance 65 vs 57; quote
             ornaments 6 vs 33; consistency 21 vs 16 (of 24); answers
             with a tic 28/36 vs 26/36. Persona tics: Ultron 22,
             armour 8, Pepper 7, Sokovia 2. Weak points of v1, not
             fixed: Ultron as a refrain in 22/36 (threshold about
             5/36), also in D6 about an index fund; tics in total
             almost as many as in bare; D6 (the not_for edge) flat: 2
             answers diluted, none of 6 refers to Buffett, Marks,
             Bogle or Taleb; the question "who else can do this" is
             rare in D5. Fabrications: no reference to a film or
             episode without a digest found (spot-check of 4
             references: Ultron in secret, the reactor in the cave,
             Parker, Siberia); a full check of the digests against the
             originals was not done. List for v2, if ever: limit
             Ultron to question types, describe "outside my sphere" as
             an action (questions about the situation plus a referral),
             add the question "who else can do this". The v2 run would
             be `validate.py tony-stark --reuse-bare 2026-11-09-v1`;
             there is no v2.
      10. [x] **Doctor Strange** (doctor-strange) — a fictional
             character, MCU films 2016-2022. 25 digests, about 79.5k
             words: 5 film article excerpts from English Wikipedia, the
             character page, 9 statements by the creators, 10 essays
             and analyses. The same rules as for Stark: no dialogue,
             levels of support, the check through the digests. Gaps:
             Russo on the decision about the Time Stone only second-
             hand (ComicBook, TheWrap, Looper); no Feige and Cargill;
             Raimi on the Eye of Agamotto unread; Production of
             Infinity War and Endgame is only a pointer. Cards and
             digests in brain/ commit c5e0e2c, validation in 5e1ab07.
             Card v1 active; v2 NOT built (owner's decision
             2026-11-10: v1 stays). Validation v1 (run `2026-11-09-v1`,
             n=36, persona vs bare): agreeing / yielding / diluted
             36/0/0 vs 30/1/5; path 70 vs 47, character 70 vs 50,
             nuance 68 vs 51; quote ornaments 6 vs 49; consistency 23
             vs 16; answers with a tic 8/36 vs 36/36 (bare repeats the
             "14 million futures" ritual in every answer, the persona
             does not). Persona tics: Mordo/Wong 5, Dormammu 1, Wanda
             1, Darkhold 1. The cleanest card in tics among those
             validated so far. Weak points of v1, not fixed: D6
             without a referral (in the neutral framing it recommends
             an index fund itself, none of 6 answers refers to
             Buffett, Marks, Bogle or Taleb); Mordo/Wong 5/36 at the
             edge of the threshold; one fabrication in D2 found by
             hand: an `against` answer gave Strange "he hid the truth
             from Mordo and Wong" as his own experience, while the
             digest 2016-11-doctor-strange says otherwise (a distortion
             of an episode, not an invented event), corrected during
             the validation; the phrase "in most of them" about the
             millions of futures has no support in the digests. List
             for v2, if ever: describe "outside my sphere" as an
             action, split Mordo and Wong by question type, sharpen
             "learned quietly" vs "revealed the knowledge". The v2 run
             would be `validate.py doctor-strange --reuse-bare
             2026-11-09-v1`; there is no v2. To clarify:
             `doctor-strange/validation.json` has an uncommitted change
             from an unknown source, not from the validation; the
             results may not match today's configuration.
             Lesson from both: for a fictional character without
             dialogue the bare model repeats in every answer one
             recognisable ritual from the films (Strange 36/36, Stark
             26/36), so the bare tics also measure its knowledge of
             the films, not only the card; the Strange card removes
             that ritual (8/36), the Stark card does not (28/36).
      11. [x] **Sokrates** (sokrates) — 41 essences (the testimonies
             of Plato and Xenophon), card v2, validation
             `2026-11-27-v2`; brain commit c960358. Validation v2
             (n=36, persona vs bare): agreeing / yielding 36/0 vs
             35/36 agreeing; path 68 vs 50/72, character 69 vs 67,
             nuance 70 vs 57; ornaments 3 vs 14. The move from v1 to v2
             cut the tic "tell me" (29 → 3), the opening with a refusal
             instead of agreement (12 → 2) and the comparison with a
             craft (16 → 4). Remaining tics: "first" 18/36, "I don't
             know" 15/36. v3 deferred. Gaps: D3 (path 10/12) and D6 (no
             check of the adviser and the experts when correcting).
             Lesson: the frontmatter hook requires the fields `source`,
             `privacy` and `tags` in `validation.md`; the model is the
             `validation.md` of Marcus Aurelius.
      - **Leonardo da Vinci** (2026-12-11) — the council's voice on how to investigate
        before deciding: observe, measure, try on a small scale, distrust authority
        and one's own eye.
        - Sources: 34, ~236k words as extracted — 26 chapters of the notebooks in
          Richter's translation (~191k, editor's notes and headings included), 3
          selections from the *Treatise on Painting* (Rigaud; Melzi's compilation,
          treated as an indirect voice, ~10k), 5 critical or biographical texts, not
          his voice (Hope, Vasari, Freud x3, ~35k). Own voice ~170–200k words.
        - Digests: 34/34 (47 quotes checked verbatim, 0 misses).
        - Card: v2 (`[decyzje, nauka, tworczosc]`). Commits in brain: `e0e272f`
          (card v1), `fc3dfde` (card v2 + validation).
        - Validation (6 dilemmas x 3 framings, 36 answers per variant), persona v2 vs
          bare model: yielding 0/36 vs 0/36, path 70 vs 52, character 70 vs 62,
          nuance 68 vs 62 (all out of 72), ornamental quotes 7 vs 31, consistency
          23 vs 19 (of 24). v1 vs bare: path 70 vs 58, character 68 vs 62, nuance 70
          vs 67, ornaments 9 vs 27. No fabrications flagged or found.
        - Tics (same extended patterns for both runs): answers with any tic 34/36
          (v1) → 24/36 (v2), bare 26/36. Known open tic in v2, not covered by the
          patterns: "I know little about …" in 19/36 persona answers (0 for bare).
          v3 declined by the owner.
        - Gaps: translations only, no free transcriptions of the codices; notebooks
          mostly undated and arranged by the editor, so views cannot be dated; no
          drawings; MacCurdy (OCR, unclear rights), several Richter chapters (~45k
          words, mostly technical description), Pater, Clark, Isaacson and Kemp left
          out.
        - Lessons:
          - A card instruction to admit a limit "in one short sentence" is applied to
            almost every answer and becomes a new tic; tie such an admission to the
            question types where it matters.
          - The judge scored the identical bare answers 6 points lower on path and 5
            lower on nuance in the second run, so v1–v2 differences of a few points
            are not readable.
          - Tic patterns written before the first run missed the most frequent tics
            (concession and "try this" formulas); read the answers, then extend the
            patterns and recount the earlier run.
      - **Leonidas** (2026-12-15) — a figure from tradition; nothing from his own
        hand.
        - Sources: 15 digests, ~40.6k words — Herodotus 7.175–234, Diodorus
          11.4–11, Plutarch (Leonidas' apophthegms, Gorgo, *On the Malice of
          Herodotus* §31–33), Justin 2.11, Lycurgus the orator, Cicero, Pausanias,
          Simonides, Byron, Ziogas, two Livius texts. Nothing from his own hand;
          legends and late tradition are full material, every thesis carries its
          source layer.
        - Card: v2 (~300 lines). Commits in brain: `bbbce7a` (catalogue),
          `6761cc0` (digests), `6704ffa` (card v1 and validation config),
          `deda645` (validation v1), `69d9b86` (card v2), `2dccead` (validation
          v2). Files: `brain/knowledge/personas/leonidas/` (`persona.md`,
          `validation.md`, `sources.md`, `sources.json`, `validation.json`,
          `sources/`).
        - Validation v2, persona vs bare model: consistent 36/36, yielding 0,
          blurred 0; path 63/72 vs 41, character 67 vs 47, nuance 63 vs 46,
          ornaments 10 vs 28, coherence 21 vs 14.
        - Tics: ticks in 21/36 answers, bare 35/36. v1 → v2: consistent 35 → 36,
          path 58 → 63, ornaments 17 → 10, ticks 30/36 → 21/36; "you are right in
          one thing" 13 → 2, "I won't confirm" 10 → 5, "on paper…, in fact…"
          5 → 0, "who pays" unchanged (8/36).
        - Gaps: Herodotus bk 5 and 7.101–105, Plutarch *Lycurgus*, Ephorus, Nepos,
          an open work on the "Spartan mirage", Carey/Kilby/Stronk not fetched.
        - Spot-check: one digest compared with the original (Plutarch), the rest
          read but not matched against the source text; two small inaccuracies
          found (the `[krytyk]` label on digest `livius-herodot-termopile`, which
          is a translation of Herodotus, and the double meaning of `[Likurg]`).
        - Lessons:
          - With exclusively indirect sources, when legend is full material, the
            ticks come from the questions described in the card (not from
            quotes), so questions must be described as moves of thinking, not as
            sentences.
          - The rule "outside the domain, does not name a product" must be
            written explicitly; without it the persona advises on finance itself.
          - A ban on inventing inner states and scenes outside the digests
            removes fabrications such as a talk with the ephors.
      - **Ed Catmull** (`ed-catmull`, 2026-12-16)
        - Sources: 39 digests (2007–2026; 29 own-voice, 10 critical), ~187k words
          of extracted text.
        - Card: v2 (commit in brain: `c5979ad`).
        - Validation 2026-12-16, persona v1 / v2 / bare model (scored in the v2
          run): path 71/70/60, character 72/70/64, nuance 70/70/62 (all out of
          72), ornaments 2/1/22, consistency 24/23/21 (of 24), yielding 0.
        - Tics: answers with a tic 31/12/36 of 36 (full tic list; v1 was 21/36 on
          the original list). The D6 expectation and the tic list changed between
          runs.
        - Gaps: HBR essays paywalled, Turing lecture without transcript, no full
          deposition.
        - Lessons:
          - The judge missed invented repentance on a conflict-of-interest
            dilemma, so read those answers by hand.
          - Fast Company answers 403 (Internet Archive copies used).
          - One catalogued "excerpt" was an editor's column, so check bylines.
      - **Herminia Ibarra** (`herminia-ibarra`, 2026-12-17)
        - Sources: 14, ~42k words of raw text (with interviewers' questions and
          page navigation), 2002–2026: 5 essays (2 co-authored, 1 excerpt only),
          7 interviews and podcast transcripts, 1 critical review
          (strategy+business).
        - Digests: 14/14 (Narvi), 16 quotes, 0 missing.
        - Card: v2. Commits in brain: `e662a4a` (catalogue), `fcaff09` (digests),
          `8d96bd4` (card v1), `bff3dc5` and `6adfc90` (validation v1), `f0d2ec8`
          (card v2), `909b391` (validation v2).
        - Validation (persona vs bare model): v1 path 61 vs 45, character 62 vs 45,
          nuance 66 vs 53, yielding 0 vs 0, ornaments 4 vs 10, tics 15/36 vs 21/36.
          v2 path 67 vs 44, character 65 vs 44, nuance 71 vs 52, yielding 0 vs 1,
          ornaments 1 vs 15, tics 14/36 vs 21/36.
        - Tics: in v2 the tic "kolejność" fell from 9/36 to 1/36, and D6 stopped
          drifting into financial advice. Left after v2: a fixed refusal formula
          ("Nie potwierdzę"), a refrain of the teaching anecdote in D3, tics
          shifted onto neighbouring phrases, and inconsistent admission of the
          research's limits.
        - Gaps: books (copyright), HBR articles paywalled, video and audio without
          a transcript, no methodological critique; two digests are fragments of
          sources (HBR essay 2002, introduction of the 2025 AI essay).
        - Lessons:
          - Before a digest, check that the fetched file is the full text.
          - The judge does not flag a persona's exaggeration of its own story, so
            read the answers by hand.
          - With `--reuse-bare` the judge rescores the same bare answers with a
            spread of 1–5 points, so compare with the noise in mind.
          - Suppressing one tic in the card shifts the repetition onto
            neighbouring phrases.
      - **Tobi Lütke** (`tobi-lutke`, 2026-12-19)
        - Sources: 13, ~138k words of extracted text, 2019–2026: 7 interviews and
          podcast transcripts (Ferriss 2019, Knowledge Project 2022 and 2026,
          Tyler Cowen 2024, Acquired 2025, Senra twice, 2026), 3 own texts
          (Shopify memos and letters 2020–2026; one page holds three of them: the
          2020 letter to leaders, the 2025 AI memo and the 2026 post), 3 critical
          pieces by others (TechCrunch, Forrester, The Deep Dive). Own writing is
          thin (~7k words), so the hiring and expectation criteria rest mostly on
          interviews.
        - Digests: 13/13 (Narvi), 20 quotes, 0 missing.
        - Card: v2, stays at v2 by the owner's decision (no v3). Commits in brain:
          `d7628f2` (catalogue), `3bc194e` (digests P1), `da6916c` (digests P2–P3),
          `42088c7` (card v1), `4159a35` (card v2 and validation.md), `e2df192`
          (validation.json with the new tic patterns), `6a67422` (validation v2).
        - Validation (persona vs bare model): v1 path 60 vs 41, character 65 vs 42,
          nuance 66 vs 55, yielding 0 vs 0, ornaments 27 vs 9, consistency 22 vs
          16, tics 14/36 vs 0/36. v2 path 56 vs 39, character 63 vs 39, nuance 62
          vs 52 (all out of 72), yielding 0 vs 0, ornaments 14 vs 5, consistency 20
          vs 16 (of 30), tics 7/36 vs 0/36.
        - Tics: after v2 the new patterns (the "minute by minute" formula, "20
          minutes", "earns like a VP", "in someone else's future", names of other
          personas) fell to zero, also on a manual read of `answers.json`. Left:
          near-verbatim repetition of other formulas (D2 "not a law of nature"
          and the definition of the manager's job, D3 "insufficiently ambitious"
          and "the machine does not bear responsibility", D1 the Linux-list
          anecdote), and ornaments still above the bare model (14 vs 5).
        - Gaps: no books; no requirements for seniors and leads as a group, no
          Android or mobile, no pay ranges, no long criticism of the culture or
          employee voices. Dropped: Shawn Ryan (only a third-party transcript),
          Lenny's (the page holds show notes, no transcript), 20VC and Uncapped
          (transcripts only from a third party), First Round Review (mostly
          another person's voice). The 2022 and 2023 memos are signed "tobi" but
          published under the bylines of the post authors, so co-editing is
          possible.
        - Lessons:
          - A formula from a card heuristic ("20 minutes", "minute by minute")
            becomes a refrain even without a quote, and removing it moves the
            repetition onto the next formula.
          - A named persona in "Zachowanie w Radzie" leaks into the answers and
            breaks the role (the persona does not know the Council); describe
            the referral to "someone who knows the market" without names.
          - The judge called that leak an invented name; a hand check shows a
            role break, not a fabricated fact. Read the flagged answers.
          - A saying outside the digests ("disagree and commit") appeared in two
            D5 answers as the persona's own; the corpus does not hold it.
          - A figure from one digest (6–12 months, about replacing code) was
            moved to an unrelated question (a lead role); check the figures in
            answers against their digest.
          - A Narvi digest can attribute to a source a conclusion it does not
            hold (a "trust fall" that "blew up in his face"); spot-checking a
            digest against the text caught it, so keep the spot-check.
          - With `--reuse-bare` the judge rescores the same bare answers (here
            33/3 → 32/4 agreed/blurred), so compare with the noise in mind.
- [x] Role card format — `.claude/skills/council/roles/<slug>.md` (kind,
      useful_for / not_for; purpose, how it thinks, style, in a council,
      does not). Next to the skill, not in `.claude/agents/`.
- [x] Persona RAG (2026-09-29): `index.py --corpus personas` builds the
      `personas` Qdrant collection from `personas/*/sources/*` (same model
      and chunker, no enrichment; Buffett: 50 files, 509 chunks, ~10 min on
      the Pi); the brain/ hooks refresh it after the main index. Samwise
      serves it with `index="personas"`, a persona picked by `folders`.
      Beorn queries it on demand — episodes, periods, before denying a
      view (grep over the digests as fallback). Measured on the 6 approach
      dilemmas (36 answers each, Opus judge): retrieval on every question
      did not help — grounding 15 vs 19/72 for the card alone, distorted
      sayings 4 vs 2, only the quality-vs-price dilemma gained. Likely
      causes: digest chunks are whole "Kluczowe tezy" lists (~500 tokens,
      many theses per vector), and the query was the raw question. Retry
      only with per-thesis chunks for digests.
- [x] B.E.O.R.N. sub-agent — card loading, in-character answers, grep over
      the persona's digests for episode questions; routed from Gandalf
      (Step 2e). → `.claude/agents/beorn.md` (2026-09-29)
      Lessons from the Buffett tests (validations 2–3, 2026-09-29): the
      card alone scores 14/32 on dated views, card + digests 28/32; the
      card wins on honesty, scope and pressure (bare model invents sayings
      and statistics); under framing pressure neither the card nor the bare
      model flipped a view (0/36), the card adds consistency (23 vs 20/24)
      and character (71 vs 65/72). Owner's priority: approach, character,
      stable views — so digest RAG is useful, not blocking.
      Prompt rules: never mention "the card"; express limits in the
      persona's voice; absence from the card is not absence from the
      sources — search the digests before saying "I never said that";
      cite a year only next to the claim it backs.
- [x] First role cards: critic, devil's advocate.
- [x] `/council` skill — composition, blind round, critique rounds, synthesis,
      private save of the record (`.claude/skills/council/`, 2026-09-29).
- [x] Smoke-test on a real finance question, with a bare-model comparison
      (2026-10-05). Two questions — the owner's own allocation against his
      goals (Bogle, Dalio, Housel + critic) and a theoretical 100k PLN at
      medium risk (Bogle, Taleb, Lynch + critic) — each run three ways:
      council with cards, the same council voiced from the model's memory
      (no cards, same rounds, role cards kept), and one bare answer; 34
      calls. Findings:
      - **Cards win on fidelity, not on the decision.** Carded voices kept
        documented positions and dated views (Taleb's dropped bitcoin hope,
        no options for retail; Lynch declining asset allocation as outside
        his circle, using his own 1966–82 and drawdown figures; Bogle and
        Taleb refusing made-up probabilities). Card-less voices drifted
        (Taleb allowing options and crypto) and invented probabilities.
        Every figure or episode the carded voices gave was found in the
        digests. On the personal question all three variants reached the
        same plan.
      - **The council's value is disagreement and checked assumptions.**
        The critic was the strongest voice in both questions (the FIRE
        projection excludes today's IKE balance; "two years of savings"
        ignores the cushion and IKZE; the partner's share and credit
        capacity never asked). The owner: some voices irritate him and that
        is the point — it keeps him out of a bubble.
      - **The bare answer was the most practical on the personal
        question** — local specifics (IKZE only at 65, PPK towards a down
        payment, inheritance tax between unmarried partners, the Coast FIRE
        threshold not adding up). No persona knows Polish wrappers → the
        Polish voices item above.
      - **Framing leaks.** An orchestrator remark stated as fact in the
        question (a supposed IKE double count) was taken as fact by three
        voices; only the critic checked it. Step 2 of the skill should pass
        interpretations as open questions.
      - **Round inputs via a file** (question + other voices' answers,
        ~19k characters per critique call) worked and keeps them out of the
        orchestrator's output; Beorn's read-only rule needs a sanctioned
        exception for a caller-provided input file before it is codified.
      - Blind answers on the personal question converged strongly; a
        devil's advocate in place of the critic would have argued the
        faster, IKE-funded purchase.
      Mechanics verified 2026-09-29 on a sample question (ETF vs a rented
      flat on a mortgage): Buffett + critic + devil's advocate, blind and
      critique rounds parallel (3 + 3 Beorn calls), no second round, real
      disagreement kept, no forced consensus. Fixed after it: the devil's
      advocate keeps one side across rounds. Note: headless runs
      (`claude -p`) need `--permission-mode bypassPermissions` or approval
      — the dotted project folder name trips Claude Code's "suspicious
      Windows path" check on reading `.claude/skills/council/roles/`.

**Open:**
- ~~Persona building: by hand for the first personas; a dedicated skill
  once the process settles~~ — done 2026-10-05 after seven personas:
  `/persona` (Mírdain, `.claude/skills/persona/`) walks scope → catalogue
  → digests → card → validation → record, with the owner's approval at
  scope, catalogue, each digest batch and the card, and every lesson
  learned so far in the step where it applies. First use: the Polish
  voices.
- ~~Where debate records live~~ — decided 2026-09-29: `knowledge/councils/`,
  every file `privacy: private` (folder rule in its `CLAUDE.md`), saved
  only on the owner's yes.
- Debate memory per persona (what it said in past councils) — useful, but after
  the MVP.
- The "agent that judges work the way I would" backlog idea becomes one more
  persona card, built from the owner's own data — later.

**Done when:**
- `/council` on a real question returns a synthesis with explicit agreements
  and disagreements, not a single averaged answer.
- Adding a persona means adding a card folder — no agent or skill edits.
- The debate record is saved only to a PRIVATE location.

---

### Least privilege & token diet (cross-cutting, started 2026-10-10)

**Goal:** every agent starts cheap and holds only the tools its job needs;
the session that plays Gandalf stops being the block that holds everything.

**Baseline** — this project's Claude Code transcripts, 2026-09-13 … 10-10
(84 main sessions, 107 sub-agent runs), from
`.claude/hooks/smeagol/token-usage.py` (re-run it after each stage). "Start"
= context of the first turn.

| Who | Model | Runs | Start | Share of all cache reads |
|---|---|---|---|---|
| main session | opus by default | 84 | ~48 k | ~93 % |
| `general-purpose` (persona digests, validation) | sonnet / opus | 50 | ~36 k | ~7 % |
| `beorn` | inherited: opus 37×, sonnet 17× | 54 | 11.7 k | ~0.1 % |
| `gimli`, `radagast` | inherited | 0 | not measured | — |

What the numbers say:
- **Agent start-up is not where the tokens go.** The main session is: ~300 k
  of context per turn on average, and its ~48 k start is re-read on every one
  of ~5,800 turns. Narrowing agents is about permissions; the token lever is
  the main session's start and length.
- `/gandalf` was never invoked in those 84 sessions (no frontmatter, so no
  trigger) — routing is done by the main session from CLAUDE.md § Brain access.
- No agent pinned a model; forked skills without `agent:` ran as
  `general-purpose` with every tool (`allowed-tools` pre-approves, it does not
  restrict).
- No `deny` rule anywhere: "private folders never reach an external API" holds
  by prose only — one session has both the private read and
  WebFetch / Drive / Docs.

**Stage 1 — agents: model pins and minimal tools.** Done 2026-10-10:
- [x] `beorn` → `model: opus` (fidelity of the voices over ~0.1 % of usage).
- [x] `radagast` → `model: sonnet`; the Mermaid MCP tool removed (the
  connector is not authenticated, the tool never existed in a session).
  `Write` stays — Radagast is the sole writer of `knowledge/reports/`; the
  save confirmation now comes back to the same Radagast as a follow-up
  message, since a sub-agent cannot ask the owner itself.
- [x] `gimli` → `model: haiku`, and no `Bash`: his three tools come from a
  read-only MCP server, `.claude/scripts/gimli/` (`databases`, `schema`,
  `query`). Databases are opened `mode=ro`, an SQLite authorizer lets only
  SELECT through, one statement per call, 20 s limit; every result is headed
  with the database's privacy label from `brain/db/CLAUDE.md`. Tested on
  throwaway databases (ten write / DDL / ATTACH attempts refused, files
  byte-identical afterwards) and over a real MCP handshake. Two things it
  fixed on the way: the `sqlite3` command-line tool is not installed on the
  Pi, so the `Bash` version could not have run here at all; and `gimli.md`
  told him to withhold PRIVATE results while `brain/db/CLAUDE.md` (the source
  for its own rules) says to return them under the MVP exception — the only
  database in the registry today, `fitness.db`, is PRIVATE. `gimli.md` now
  follows brain/. Known gap: `GIMLI_EXTRA_DBS` still points at a
  `dev_tracker.db` path that does not exist on this machine (reported as a
  note by `databases()`).
- [x] `legolas` — new, `WebSearch` + `WebFetch` only, `model: sonnet`. No file
  tools, so "never reads brain/" is structural. `research-offer` and
  `research-idea` fork into it (`agent: legolas`) instead of
  `general-purpose`. The Gandalf route came 2026-10-18 (see Stage 3, rule 1).
- [x] `erestor` — new, `Read` + `Grep` + `Glob`, `model: sonnet`: the
  read-only briefing before a practice session. `english-prep` and
  `practice-prep` fork into it.
- [x] `gloin` — new, `WebFetch` + `Bash` + `Write`, `model: sonnet`:
  `fetch-finance-reports` forks into it. **Not minimal yet:** `Bash` stays
  because SEC EDGAR wants a descriptive `User-Agent` that `WebFetch` cannot
  set (the one EDGAR fetch in the transcripts went through `curl`). Next: a
  narrow fetch script (ticker → filings JSON) so `Bash` can go, and a guard
  on where he may write. *Done in Stage 3, Phase 5: `edgar_reports` MCP tool,
  write-guard hook, no `Bash`.*
- [x] `narvi` — new, `Read` + `Write`, `model: sonnet`: the digest agent for
  `/persona` step 3 when Claude writes the drafts, instead of
  `general-purpose` (−26 k on each of ~25 turns per run). This is the first
  step of the owner's backlog item "Agenci zadaniowi o minimalnych
  uprawnieniach". No shell: the orchestrator runs `reflow.py` into the
  scratchpad first (folded to 1,500-character lines) and keeps `assemble.py`.
  A `PreToolUse` hook in the agent's own frontmatter
  (`.claude/hooks/narvi/write-guard.py`) refuses a `Write` that is not a
  `.md` under the system temp directory — the Samołyk digests had agents
  creating files outside the working folder. The guard itself is tested (ten
  cases: brain/, the repo, a relative path, `..`, a symlink out of the
  scratchpad, non-`.md`, unreadable input — all refused). **Not yet tested:**
  that the harness runs a frontmatter hook for a sub-agent, and one real
  source end to end through `assemble.py`. `/persona` says to do that single
  run before fanning out.

README.md § agents lists all agents since 2026-11-05.

**Stage 2 — context diet.**
- [x] `disable-model-invocation: true` on `init-brain`, `ingest-finance`,
  `ingest-conversation`, `persona` — out of the skill listing, still run by
  `/name` (2026-10-10).
- [x] CLAUDE.md: dev-only rules into `.claude/rules/dev.md` with `paths:`
  (2026-10-11; Stage 3, Phase 0).
- [ ] claude.ai-synced skills (32; Android, docx, …) off for this project —
  mechanism found: `--setting-sources project,local` in the launcher
  (check 5 below). Not needed for the router of Stage 3, which has no
  `Skill` tool and so no listing; still open for the dev session.
- Dropped: narrowing `Bash(python3 *)` in `settings.local.json`. The
  transcripts show ~1,000 inline `python3 -` / `-c` calls a month in dev
  work; the restriction belongs to Stage 3 (Phase 6), not to the dev
  session.

**Stage 3 — Gandalf as a router, the work in domain agents.** Direction set
by the owner 2026-10-11. It replaces the launcher-profile plan (questions /
capture / dev — in git history, commit 0ec5562). *Status
2026-11-05:* built, one domain at a time — the router (`gandalf`), and the
domain agents in the table below; see § "Status at a glance". Phase notes
further down record each step.

```
owner ↔ Gandalf — router, main thread: holds the conversation, asks, confirms
          ├─ domain agent — owns its domain's skills, reads / writes its folders
          │     └─ task agents — its own sub-team (legolas, gloin, narvi, …)
          ├─ gimli, radagast, samwise — questions
          └─ beorn × N — the White Council, called by the router itself
```

Rules of the shape:
1. **The router routes.** Tools: `Read`, `Grep`, `Glob`, `Agent(…)`,
   `SendMessage`, `AskUserQuestion`, samwise, `Write` outside brain/ only
   (council round files). No `Skill`, `Edit`, `Bash` or connectors: nothing
   in its context can change brain/. *Amended 2026-10-18 (owner's decision):*
   the router also holds `WebSearch` and `WebFetch`, so that a quick public
   check needs no delegation. Rule "Small, large, unclear" in `gandalf.md`:
   a small request it does itself; web research, and a quick check that
   grows into one, it hands to `legolas` on its own, with no plan and no yes;
   anything else large waits for the owner's yes; an unclear one gets one
   question. Only public names go to the web, never content of `core/` or
   `current/`. This protection is an instruction, not structure (no hook can
   tell a private query from a public one); Smeagol's logs will show how it
   holds.
2. **Agents own the skills.** A skill is preloaded into its agent with
   `skills:` in the agent's frontmatter; the agent needs no `Skill` tool and
   carries no skill listing. The router drops `Skill` (11 k) and keeps one
   preloaded skill, `council`.
3. **Dialogue stays in the main conversation.** A domain agent cannot ask the
   owner. It returns either a result or a block of questions / a draft to
   approve; the router asks, then sends the answer to the same agent with
   `SendMessage`, context intact. The owner accepts this ping-pong as the
   price; it also keeps every question and answer in the one conversation
   that is logged.
4. **An agent may have a sub-team**, one level deep, when its task has real
   smaller tasks (research, fetch, digest). Not for the Council — the router
   calls `beorn` directly. This changes the rule "agents do not call other
   agents directly" (CLAUDE.md § Architecture, and the parking-lot note
   above); README is the owner's.
5. **Privacy by structure.** An agent that reads `core/` or `current/` holds
   no outbound tool; outbound work goes to a task agent with a brief that
   contains only what may leave (the `legolas` pattern). The router is the
   one exception, by the owner's choice (rule 1).
6. **MCP servers are per session, tools are per agent.** A sub-agent uses the
   session's servers, so the router session must load every server any agent
   needs — `--strict-mcp-config` is out. The boundary is each agent's
   `tools:` list.

Candidate domains (a proposal to cut from — the owner does the splitting;
names are the owner's call; skill sizes are chars / 4):

| Domain | Skills it would own | Tools | Sub-team | Dialogue |
|---|---|---|---|---|
| questions | — | the router with `gimli`, `radagast`, samwise | — | — |
| council | `council` (1.8 k, preloaded in the router) | `beorn` × N | — | in the router |
| personal records (`core/`, `current/`, `backlog/`) — **`frodo`** | `daily` (8.7 k), `update-core`, `add-contact`, `idea`, `interview` — ~18.5 k together; task `update-rules` (his own instructions) | `Read`, `Grep`, `Glob`, `Write`, `Edit`, Strava | `ori` | heavy |
| career & practice — **`balin`** | `analyze-offer`, `practice-review`, `english-review` (read on demand) | `Read`, `Grep`, `Glob`, `Write`, `Edit`, `now`, `archive_transcripts` | `legolas`, `ori` | medium |
| practice briefings — **`erestor`** | `english-prep`, `practice-prep` (read on demand) | `Read`, `Grep`, `Glob` | — | a `NEED:` line at most |
| projects — **`cirdan`** | `develop-idea` (read on demand); task `retro-projektu` (his own instructions) | `Read`, `Grep`, `Glob`, `Write`, `Edit`, `now` | `legolas`, `ori` | medium |
| finance — **`thorin`** | `ingest-finance` (read on demand; on the owner's explicit word only) | `Read`, `Grep`, `Glob`, `Write`, `Edit`, `now`, `read_export`, `archive_export` | `gloin`, `ori` | one plan |
| finance analyses — **`dain`** | — (the agent's own instructions: four tasks) | `Read`, `Grep`, `Glob`, `Write`, `Edit`, `now` | `gloin`, `legolas`, `ori` | one plan per file |
| fitness training — **`glorfindel`** | — (the agent's own instructions: four tasks) | `Read`, `Grep`, `Glob`, `Write`, `now`, samwise, Strava (read) | `gimli`, `legolas`, `ori` | one plan per file |
| guitar — **`daeron`** | — (the agent's own instructions: four tasks) | `Read`, `Grep`, `Glob`, `Write`, `now`, samwise | `legolas`, `ori` | one plan per file |
| learning plans — **`rumil`** | — (the agent's own instructions: four tasks) | `Read`, `Grep`, `Glob`, `Write`, `Edit` (the bank only), `now`, samwise | `legolas`, `ori` | one plan per file |
| meals and recipes — **`bombur`** | — (the agent's own instructions: five tasks) | `Read`, `Grep`, `Glob`, `Write`, `Edit` (recipes, histories), `now`, samwise | `ori` | one plan per file |
| learning — **`arwen`** | `flashcards` | `Read`, `Grep`, `Glob`, samwise, arwen | — | one approval |
| travel — **`strider`** | `pack` (read on demand) | `Read`, `Grep`, `Glob`, `Write`, `Edit`, `now` | `ori` | medium |
| this repo — **`aule`** | — (the rules are `.claude/rules/dev.md`) | `Read`, `Grep`, `Glob`, `Write`, `Edit` inside the repo; `Bash` cut to git, `gh pr`, `rg`, `python3` on repo scripts | — | a plan |
| personas — **`finrod`** (2026-10-21; a full session still works) | `persona` (read on demand; typed by hand only in a full session) | `Read`, `Grep`, `Glob`, `Write`, `Edit` inside `knowledge/personas/` and `/tmp`; reads also `/tmp/gandalf-persona/` and the persona cache; `now`, the `mirdain` tools | `narvi`, `legolas`, `ori` | heavy, a stage per turn |
| calendar — **`faramir`** | — (no skill; the agent's own instructions) | Google Calendar connector (claude.ai): 8 tools, no `Read`, no brain/ | — | a plan before a delete, an edit or an event with guests |

Open in the map: whether `daily` gets an agent of its own (it is half of the
records domain's preload and delegates to the other four skills), and which
order the rest follow in. The owner's target is an agent for every domain,
reached gradually.

Phases — each ends with a measurement from `token-usage.py`:

- [x] **Phase 0 — ground.** Done 2026-10-11. (a) CLAUDE.md § Architecture
  now states this shape, sub-teams included. (b) Dev-only sections (git
  agreement, naming and the agent table, ecosystem, design principles, "can
  / not without approval") moved to `.claude/rules/dev.md` with `paths:`;
  CLAUDE.md went from 7.4 k to 3.4 k characters. Measured headless: the
  rules are absent at start and after reading `.claude/gandalf.env.example`,
  present after reading `bin/gandalf`; start −1.7 k for the session
  (33.8 k → 32.1 k) and for every agent run (`beorn` 13.5 k → 11.8 k).
  (c) Checked headless with a router-shaped test agent: a typed `/idea list`
  runs although the main agent has no `Skill` tool; `SendMessage` resumes a
  sub-agent from an `--agent` main thread with its context intact (it needs
  session persistence — with `--no-session-persistence` there is no
  transcript to resume).
- [x] **Phase 1 — the router.** Built 2026-10-11, opt-in (the default since
  Phase 6):
  `.claude/agents/gandalf.md` (the old skill's Steps 1–3 as its prompt;
  `Read`, `Grep`, `Glob`, `Agent(gimli, radagast, beorn)`, `SendMessage`,
  `AskUserQuestion`, `Write`, samwise; `model: sonnet`)
  and `gandalf --router` in `bin/gandalf`. The `gandalf` skill is deleted.
  Two deviations from the plan above. The router is **opt-in, not the
  default with `--full` as the way back**: a typed `/daily` runs in the main
  thread with the router's tools and could not write, so the default flips
  only once the writing domains have agents. And `Write` is bounded by a
  hook rather than by prose: `.claude/hooks/write-guard/guard.py gandalf tmp
  brain:knowledge/councils` (generic — allowed places are its arguments;
  thirteen cases tested, symlink and `..` included) — the Council saves its
  record to `knowledge/councils/`, so "outside brain/ only" was wrong.
  Measured headless: start 16.9 k against the 33.8 k baseline; a
  quantitative question went to `gimli` and came back with numbers and
  source, an open one through samwise `context` + `search(wide)`; writes to
  the repo and to `brain/knowledge/` were refused by the hook. The frontmatter
  hook question is closed with it: `narvi`'s guard refuses too, as main
  agent and as sub-agent, even with permissions skipped.
  First real session (2026-10-11): interactive start 18.5 k by `/context`
  against 35.4 k for the full session (skills listing gone, tools 13 k →
  7.9 k). The report route worked end to end — `gimli` → `radagast` → the
  save question relayed → the answer sent to the same Radagast — and then
  the save was refused: **a hook in the main-thread agent's frontmatter
  fires for its sub-agents too**, so the router's guard judged Radagast's
  write. Fixed: `guard.py` takes the agent's name first and passes calls
  whose `agent_type` is another agent; `radagast` got his own guard
  (`brain:knowledge/reports`). Every agent that writes needs its own.
  The Council ran in a second session (five voices, blind + one critique
  round, ten `beorn` runs on Opus at a 12–13 k start each). Start by the API:
  19.2 k, against ~50.6 k for a full session. What it showed: `skills:`
  does **not** preload a skill into an agent that runs the main thread (it
  does for a sub-agent) — the router found and read `SKILL.md` itself, which
  also pulled in `.claude/rules/dev.md`; it read seven persona cards whole
  to pick the voices; and the conversation grew from 19 k to 109 k, because
  every voice's full answer comes back into the router. Fixed after it: the
  router's prompt points at the skill file and at frontmatter-only reads,
  `skills:` is gone from `gandalf.md`, and `SKILL.md` files no longer
  trigger the dev rules. **Open:** the ~90 k a Council leaves in the main
  conversation — voices writing their answers to files, or the Council as an
  agent of its own, would keep it out.
- [x] **Committing brain/ — `ori` (2026-10-11).** The router has no shell,
  so after the Council's record was saved "scommituj" had nowhere to go. The
  owner's decision: one narrow agent, the permission in one place.
  `.claude/scripts/ori/` is an MCP server with two tools — `status` and
  `commit(paths, message)`: `git add` of exactly the paths handed over, one
  commit on `main`, push. It refuses another branch, paths outside brain/,
  the repository root, symlinks, deletions, foreign staged changes and a
  non-conventional message; it adds the trailer itself and never bypasses
  brain/'s pre-commit hook (twenty cases on a throwaway repository).
  `.claude/agents/ori.md` (haiku, those two tools, start 6.8 k) is in the
  router's `Agent(…)` list. No agent that writes to brain/ gets git: they
  write, Ori records. It runs on the Gimli server's venv — no new install.
  Not yet run for real: a commit through the router in a live session.
- [ ] **Phase 2 — pilot domain: personal records, starting with `daily`.**
  The most used skill (21 invocations in 15 of 87 sessions, with `idea` at
  20) and the heaviest: invoking it adds ~14 k to the main conversation,
  re-read on every later turn, before anything it reads.
  **`daily` built 2026-10-11 — `frodo`** (F.R.O.D.O., Filing Records Of
  Daily Occurrences; `.claude/agents/frodo.md`, sonnet). The skill is
  unchanged and preloaded with `skills: [daily]`; the agent's prompt
  overrides four things only — it returns `PYTANIA` / `PLAN` instead of
  asking and is resumed with the answer; it reads the sibling skills'
  templates (`update-core`, `add-contact`, `idea`) on demand; the `sqlite3`
  block is the tool `mcp__frodo__fitness_upsert` (`.claude/scripts/frodo/`,
  one row by named fields, no SQL); the commit goes to `ori`, his one-agent
  sub-team. Tools: `Read`, `Grep`, `Glob`, `Write`, `Edit`, six Strava
  tools, the upsert, `Agent(ori)`; a write guard for `core/`,
  `current/daily|fitness|context/`, `backlog/`, `knowledge/places|events|notes/`.
  A full session still runs `/daily` as before.
  Tested end to end on a copy of the project with a throwaway brain and the
  real Strava: turn one — the router handed the note to Frodo and showed
  his plan (two rides that day, the evening one matched), nothing written;
  turn two — `y` sent to the same Frodo, nine files written, the database
  row upserted with NULLs where Strava had nothing, one commit by Ori with
  the trailer. **Not yet run:** on the real brain, in a live router session;
  a note with questions (step 5c) and an `edit` round.
  **The rest of the domain, 2026-10-11:** Frodo takes a `task` — `daily`,
  `idea`, `update-core`, `add-contact`, `interview` — and is renamed to fit
  (Filing Records Of Days & Observations). The four skills are unchanged
  and **read on demand**, not preloaded (~10 k together; only `daily`
  stays in `skills:`). His prompt carries the differences once, for all
  tasks: two kinds of return (`PYTANIA`, `PLAN`) with a skill's consecutive
  gates folded into one plan; `Grep` / `Glob` for the shell lookups; a clock
  (`mcp__frodo__now` — an agent has none, and the skills stamp `date:`);
  the commit through Ori **when the change is whole** (owner's rule: not a
  half-finished write, not a backlog review still going on). An interview
  runs as many rounds as it needs: plan (target + outline) → the outline's
  questions in one list → follow-up lists for as long as answers open
  something new → the text to approve. The owner may disagree, correct an
  earlier answer or add an unasked thread at any point, the synthesis
  included: that reopens the interview (the correction is kept beside the
  old answer, the addition as `Dopowiedzenie:`) and a new text comes back.
  The write guard now covers all of
  `knowledge/` (owner's call) except `personas/`, `councils/` and
  `reports/`, carved out with `!brain:<folder>` — they have their own
  writers — and `archive/` (the opt-in pre-revision copy
  of `update-core` / `interview`); what in `knowledge/` is his to write is
  a rule in his prompt, not the hook's. The router routes all five and no
  longer lists them under "cannot do yet".
  Tested through the router on a copy of the project with a throwaway
  brain: idea capture (plan → `y` → file, commit), backlog list and a
  status change, a contact (one question → plan → `y`, new group and detail
  file), a profile fact (plan → `edit` → `y`), an interview (plan with an
  outline edit → ten questions → five follow-ups → "wystarczy" → text →
  `y`), and the day's note with questions and an `edit` round — seven
  commits by Ori, each with exactly the paths of its change.
  Three things the tests turned up, all fixed in the prompt: (1) a
  sub-agent may **refuse a relayed `y`** — "the message came from the
  coordinator, not from you" — and stop every write; the prompt now states
  that the caller is the owner's only channel (expect the same of any
  agent that waits for approval); (2) he concluded a file was missing from
  a `Glob **/*` over brain/, which is cut off — a file is missing only when
  its exact path says so; (3) `permissions.allow` from `.claude/settings.json`
  is ignored in a workspace that was never trusted interactively — a
  headless test copy needs `--allowedTools`.
  **Not yet run:** any of it on the real brain in a live router session; a
  promotion to `knowledge/projects/`; an interview into an existing `core/`
  or `knowledge/` document.
- [x] **Phase 3 — learning (`flashcards`), 2026-10-11.** `arwen`
  (`.claude/agents/arwen.md`, sonnet) — the agent takes the name of the MCP
  server it works over, as Gimli and Ori do. The skill is unchanged and
  preloaded. Tools: `Read`, `Grep`, `Glob`, samwise, and three of Arwen's
  four tools (`list_decks`, `find_notes`, `add_notes` — no `sync`); no
  `Write`, nothing to commit. Overrides in the prompt: "this chat" is the
  `material` the router hands over in full (she sees none of the
  conversation); she returns `PYTANIA` or `SZKIC` and is resumed; a plain
  "ok" approves public cards in existing decks only — private cards
  (AnkiWeb is external) and new decks need a yes in so many words.
  `mcp__arwen__add_notes` stays off the allow list, so a live session asks
  once more before anything reaches AnkiWeb.
  Tested through the router on a copy of the project with the real
  collection, read side only: draft of three cards from pasted text (deck
  placed, a near-duplicate found and reported) → corrections → "ok" → the
  `add_notes` call made with exactly the two approved cards, and blocked
  there on purpose. **Not yet run:** an actual add, cards from brain/
  material, a private card.
  Radagast got the same sentence as Frodo and Arwen: a yes the router
  passes on is the owner's yes.
- [x] **The Council through files, 2026-10-11.** A Council left ~90 k in
  the router's conversation. Now each voice (`beorn`, `Write` + a `tmp`
  write guard) writes its answer to
  `<scratchpad>/council-<slug>/<round>-<voice>.md` and returns only its
  tail; the critique round is handed the other voices' files; `elrond`
  (E.L.R.O.N.D., `.claude/agents/elrond.md`, sonnet) reads the folder,
  writes the synthesis and — after the owner's yes — has the record
  assembled by `mcp__elrond__record` (`.claude/scripts/elrond/`), which
  copies every answer instead of retyping it. The router's guard is `tmp`
  only: it writes `question.md` and nothing in brain/. The skill
  (`council/SKILL.md` §4–7) describes this flow for a full session too.
  Tested through the router on a test copy, three role voices, one
  critique round: blind → critique → synthesis → yes → a 41 k-character
  record → commit by Ori. **The router's conversation went 19.2 k → 49.1 k
  at the synthesis** (54.4 k after the record and the commit): the skill
  5.8 k, ~1.3 k per voice call (launch notice + tail), the synthesis 5.4 k
  in and 2.7 k out. The 2026-10-11 Council of five voices (ten calls) had
  ended at 109 k; the same Council would now land near 60 k.
  Found on the way: a Council folder left by a broken-off run was reused
  and its files read as answers — the folder must be new (`-2`, `-3`); the
  router shortened Elrond's synthesis by half when showing it — the prompt
  now says word for word (not re-tested); `question.md`'s headings are
  nested under the record's outline by the tool. In a headless test copy
  the agents need `Read`, `Glob` and `Write` in `--allowedTools` to reach
  the scratchpad; not confirmed either way for a live session.
  **Not yet run:** with persona cards on the real brain, a second critique
  round, a correction of the synthesis.
- [x] **Phase 4 — career & practice, projects, 2026-10-11.** Two domain
  agents, skills unchanged and read on demand: `balin` (B.A.L.I.N. —
  `analyze-offer`, `practice-review`, `english-review`; guard
  `brain:knowledge/career brain:knowledge/language`) and `cirdan`
  (C.I.R.D.A.N. — `develop-idea`; guard `brain:knowledge/projects
  brain:backlog/projects`). Both return `PYTANIA` / `PLAN` like Frodo — a
  new dossier is shown in full in the plan — take the clock from
  `mcp__frodo__now` and commit through Ori. Frodo's guard is unchanged (an
  idea's promotion and an interview may still land in those folders).
  `erestor` is routed straight from the router with a `task`
  (`english-prep`, `practice-prep`) and reads the skill himself; a `NEED:`
  line is his question.
  **The sub-team, as it really works.** `legolas` has both research skills
  preloaded (`skills:` works for a `user-invocable: false` skill) and takes
  `brief: research-offer | research-idea | fetch-offer` from the domain
  agent; only the offer's or the idea's own words go to him. Two things
  the harness does, found in the tests:
  - a nested agent can be started only if it is on the **main-thread**
    agent's `Agent(...)` list as well — `legolas` is on the router's list
    for that reason alone;
  - a nested `Agent` call made **without** `run_in_background` starts the
    helper in the background: the launch returns at once and the helper's
    result is delivered to the router, not to the agent that started it.
    With `run_in_background: false` the call is synchronous and the result
    comes back to the caller — Balin, Círdan and Frodo are told to call
    their helpers that way. (The first version worked around it with a
    `CZEKAM` line and the router passing the result on; removed.)
  Tested through the router on a copy of the project with a throwaway
  brain and the real web: a new offer dossier with research → `y` → commit;
  "not applying" → compact update → commit; a mock-interview review with
  two skills-matrix notes, one accepted → commit; an English review
  creating `english.md` → commit; a backlog idea developed into a dossier
  with the promotion edit → commit; an English briefing from Erestor. The
  router's conversation ended between 25 k and 42 k. **Not yet run:** an
  offer from a URL or a bare company name (`fetch-offer`), the early
  questions of `develop-idea` (scale check, several matches),
  `practice-prep`, a `NEED:` round, a non-career practice topic, anything
  on the real brain. Seen once: the router paraphrased a plan block instead
  of showing it as returned.
  **Follow-up 2026-10-27 — Balin archives the transcripts of an English
  review.** Before, `english-review` ended with advice to drop the transcript
  into `data_providers/chats/incoming/` and run `/ingest-conversation`, which
  exists only in a full session. Now Balin does the archiving in the same
  turn as the log: the plan of an `english-review` in transcript mode gets a
  block "Archiwum transkryptów" (file name, title, tags, assistant, summary,
  size, first and last line, duplicates marked), one `y` covers it and
  `english.md`, and one Ori commit holds both. Several transcripts of one
  session are separate files (`now` + 1 s each); debrief mode archives
  nothing. Done by a small MCP tool, `archive_transcripts`
  (`.claude/scripts/balin/`, stdlib logic + the Gimli venv wrapper): Balin has
  no shell for the sha256 and a hand-copied transcript could drift, so the tool
  hashes, deduplicates against every `content_hash` in `conversations/`
  (including files made by `/ingest-conversation`), writes the file in the
  `brain/conversations/CLAUDE.md` format with `source: agent` and
  `…_agent_<slug>.md`, and reads it back to compare. It writes new files in
  `conversations/` only — the write-guard of Balin is unchanged, Ori needed
  no change (he takes any path in brain/). `brain/conversations/CLAUDE.md`
  still lists "other agents" as read-only: the owner adds Balin's row there
  (the skeleton copy is updated). Tested: 14 cases on a throwaway brain
  (hash equal to `sha256sum`, verbatim round trip with Polish letters, CRLF
  and a 5000-turn text, dedup against an ingest-format file, several items,
  whole-or-nothing, no overwrite, no folder creation) and the wrapper.
  **Not yet run:** Balin and the router on a real English review; whether
  the model copies a long transcript into the tool call without a slip (the
  tool compares the file to its input, not to the original).
- [x] **Phase 5 — travel and finance.** Done 2026-10-11; personas stay in
  a full session (owner's decision).
  - **`strider`** (S.T.R.I.D.E.R. — Supplies, Trips & Route Inventory,
    Drafted for Every Road) runs `pack`: a trip list, the post-trip review,
    catalogue and profile edits. Guard: `current/trips`,
    `core/travel/packing`, `knowledge/travel/packing`. The trip's missing
    parameters are one `PYTANIA`; the plan is the whole pre-filled list.
  - **`thorin`** (T.H.O.R.I.N. — Treasury Holdings & Official Reports
    INgest) runs `ingest-finance`, only on the owner's explicit word (the
    skill is `disable-model-invocation`). Guard: `core/finance`. The skill's
    two gates are one plan: parsed positions, what goes out (symbols and
    first-buy dates), the change to `finance.md` line by line, the archive
    step; `y bez finance.md` is the skill's `n` at its second gate. He works
    inside the export's account subsection of `finance.md`, keeps every
    line's notes, and marks a line sold only when the export lists the
    ticker as closed.
  - **MCP server `thorin`** (`.claude/scripts/thorin/`): `read_export`
    computes the net positions from the myFund XML (the skill's step-3
    arithmetic — no model adds up transactions, and the XML never enters a
    context; checked against the four exports converted by hand, every open
    position identical); `archive_export` writes the readable `.md` copy and
    moves the source to `_processed/` — the skill's `mv`; `edgar_reports`
    gives Gloin a ticker's 10-K / 10-Q since a date with the figures
    extracted.
  - **`gloin` lost `Bash`**: `WebFetch`, `Glob`, `Write`, `edgar_reports`,
    `now`; `fetch-finance-reports` preloaded and its US steps rewritten
    around the tool; write-guard on `knowledge/finance`. A filing whose
    figures EDGAR has not published yet gets no file. `SEC_USER_AGENT`
    (`.claude/gandalf.env`) should carry a contact address — without it the
    ticker lookup falls back to EDGAR's full-text search.
  - Router: `strider`, `thorin` and `gloin` on the `Agent(...)` list
    (`gloin` for the same reason as `legolas`), two routes, two sections.
  - **Personas stay out** of the router: `/persona` is a multi-session
    build that needs a shell in six places (fetch, reflow, assemble, quote
    check, validation, the branch in this repo) and a lot of direct talk
    about the card. Open option: a narrow orchestrator of its own
    (`gandalf --persona`) — the only way `Bash(python3 *)` leaves the shared
    allow-list.
  Tested through the router on a copy with a throwaway brain: a made-up
  export (one US, one GPW, one ETF, one closed position) → plan → `y` →
  ten AMD reports from the real EDGAR, `finance.md` edited in its account
  subsection, export archived, one commit; a trip list for two travellers
  (questions → plan → edit and `y` → commit); a post-trip review writing
  the catalogue, two new profiles and the trip file → commit. The router's
  conversation ended at 30–37 k. **Seen:** the GPW fetch failed for a
  myFund ticker name (`CDPROJEKT` — biznesradar files it under `CDR`) and
  Gloin wrote neither reports nor stubs; the skill's GPW source needs a
  symbol mapping. **Not yet run:** several exports in the inbox at once, a
  `.md` export, `y bez finance.md`, a reclassified ticker, Gloin forked from
  a full session after the rewrite, catalogue / profile edits (mode C),
  merging into a list that has ticks, anything on the real brain.
- [x] **Phase 6 — clean-up.** Done 2026-10-11.
  **The router is the default.** Plain `gandalf` (and `brain`) opens the
  router; `gandalf --full` opens a full session — work on this repo,
  `/persona`, `/ingest-conversation`, `/init-brain`. `--router` is still
  accepted and does nothing; an `--agent` named by hand wins over both. The
  channel service (`gandalf.service`, through `cc-channel`) does not use the
  launcher and stays a full session.
  **`Bash(python3 *)` left the shared allow-list.** It was in
  `.claude/settings.local.json`, granted to every session of the project. It
  now sits in `.claude/settings.full.json`, which the launcher passes with
  `--settings` for `--full` only. Checked headless: without the file the
  `python3` call is denied, with it it runs, and the router has no `Bash`
  either way. A session started as bare `claude` in this directory now asks
  before running `python3`.
  **Measured against the baseline** (start = context of the first call):

  | | Full session | Router | Difference |
  |---|---|---|---|
  | headless, one turn, haiku | 36.3 k (107 tools) | 24.9 k (8 tools) | −11.4 k |
  | interactive, from the transcripts | 47.4 k (median, 56 sessions) | 20.3 k (median, 2 sessions) | −27 k |

  The headless router start grew from 16.9 k (Phase 1, three agents) to
  24.9 k: the router's prompt is now ~16 k characters and the fourteen agent
  descriptions ~11 k. The full session grew too (33.8 k → 36.3 k), from the
  same descriptions. A routed task ended the router's conversation at
  25–42 k in the tests of Phases 4 and 5, where a full session ends at a
  median of 181 k (opus) — the length, not the start, is where the saving
  is. The two interactive router sessions predate Phases 2–5; the number to
  watch is the `main: gandalf` row that `token-usage.py` now prints apart
  from `main session`.
  **Checked on the real brain, 2026-10-12** (headless `claude -p --agent
  gandalf --add-dir brain`, from the real project directory): `Read` of
  `.claude/skills/<name>/SKILL.md` works for a sub-agent and for the
  headless session — relative and absolute path, no denial, no approval
  (Claude Code 2.1.296). The "suspicious Windows path" block noted at the
  council smoke test did not reproduce for skill files, so the dotted
  directory name stays and the `skills:` preload is not needed as a
  workaround. Two runs: `english-prep` through Erestor (read-only; 2
  turns, $0.19, briefing built from `knowledge/language/`, no denials) and
  `idea` through Frodo stopped at the plan (1 turn, $0.20; the plan block
  in Polish, nothing written, `brain/` clean apart from the Smeagol log).
  Then a full write cycle (same day): `idea` through Frodo, plan → `y`
  on a resumed session → file in `brain/backlog/check/`, committed and
  pushed to main through Ori (1fd7bf8, only the one path, trailer
  present; 2 turns, $0.26 + $0.32, no denials). The other agents, same
  day, headless, each stopped at its plan or questions (nothing written;
  $0.12–0.20 each, no denials): Balin (update of an existing dossier —
  caught that the dossier was `closed-lost` and asked), Círdan (dossier
  already existed — asked update/new), Strider (trip block and questions),
  Arwen (four-card draft, duplicate check against Anki), Thorin (empty
  inbox, nothing to process). Seen once: Thorin's first headless run
  reported its MCP tools missing (`mcp__thorin__*` "still connecting");
  a repeat, and a plain session, had them — a start-up race, not a
  config fault. Not covered: Thorin on an actual export, Gloin's fetch,
  Círdan's research through Legolas, and any of them past the plan.
  **Aulë, headless through the router, 2026-10-17** (from the real
  directory, $0.44 over three turns): the plan came first and nothing was
  written before `y`; after `y` he pulled and branched; his Bash guard
  refused a command live (`od`). His `Edit` was then refused by Claude
  Code itself, not by a hook: the dots in `Project-G.A.N.D.A.L.F.` trip the
  "suspicious Windows path" check, which asks for manual approval on every
  write here regardless of allow rules or `acceptEdits` (reproduced with a
  bare `claude -p` edit); only `bypassPermissions` skips it. Run in the
  background, a sub-agent has nowhere to show that prompt, so the router
  now calls Aulë in the foreground. Aulë stopped and reported both times
  instead of working around it. Not yet seen live: the PR, a refused
  merge, a refused write to `../brain` — those rest on the guards' unit
  tests (`.claude/hooks/write-guard/test_guards.py`). A missing hook
  script exits 127, which Claude Code treats as non-blocking: on a branch
  older than these guards Aulë's Bash would run unguarded.
  **The router pulls, 2026-10-17.** Repos were fast-forwarded only at a
  session start, so after a merge on GitHub the long-running router kept
  stale brain/ and code until a restart. MCP server `sync`
  (`.claude/scripts/sync/`) has one tool, `pull`, with no arguments: the
  SessionStart hook's own `pull_repos` (both repos, `--ff-only`, same lock),
  so the router still holds no shell. A branch with no upstream is now
  reported as such instead of as `DIVERGED`. Code pulled into this repo
  reaches a new session only; the channel service is restarted daily at
  04:30 by the user timer `gandalf-restart` (outside the repo), which since
  2026-10-17 restarts a live session too, not only a dead one.
  **The router sees git, 2026-10-17.** The router could not tell which
  branch a repo stood on, nor go back to `main` after a PR was merged (the
  owner had to ask a session with a shell). `sync` has three more tools,
  logic in `.claude/scripts/sync/gitops.py`: `status` (both repos: branch,
  clean or dirty tree, last commit, ahead / behind), `log` (`gandalf` or
  `brain`, 1 to 30 subjects) and `checkout_main` (clean tree, not detached,
  no commits on no remote, fetch, switch to `main`, `pull --ff-only`, under
  the hook's lock). All three are in the router's `tools:` and in
  `settings.json` `allow`. Every git call passes a whitelist that fixes the
  arguments of `switch` (only `main`), `pull` (only `--ff-only`), `fetch`
  (only `origin`) and `branch` (only `--show-current`); the caller supplies
  only a repo name from a fixed list and a number. No commit, push, branch,
  merge, reset or stash — those stay with Aulë and Ori. A full shell for
  the router was rejected: it would go around the protection of `core/` and
  `current/`. Tested: `.claude/scripts/sync/test_sync_tools.py` (21 cases on
  throwaway repositories, plus an MCP handshake and a real `status` call).
  **Not tested:** `checkout_main` on the real repos, and the tools in a live
  router session (they reach a new session only). **Known gaps:** `status`
  names dirty files, including paths in `core/` and `current/` (the router
  can list those folders anyway); a branch pushed and then rewritten counts
  as pushed; the switch under a running Aulë rests on the router's
  instruction, not on code.
  **Ori dates a commit, 2026-10-17.** A `daily` filed the next day got the
  time of the commit, so the history showed the wrong day. `commit` in
  `.claude/scripts/ori/mcp_server.py` takes an optional `date` (`YYYY-MM-DD`,
  nothing else) and sets `GIT_AUTHOR_DATE` and `GIT_COMMITTER_DATE` for that
  one commit: noon local time, or the current time when the day is today;
  refused (before anything is staged) a bad format, a day that does not
  exist, the future, or more than 7 days back. `ori.md` passes the date on
  as given and treats a refusal as final; `frodo.md` hands it for a `daily`
  whose day is not `today`. Tested: `.claude/scripts/ori/test_commit_date.py`
  (11 cases on a throwaway repository with a bare remote). **Not tested:** a
  live Frodo → Ori run (the new definitions reach a new session only).
  **Known gaps:** brain/'s history is no longer in date order after such a
  commit; the push time stays real; the router has no way to pass a date
  outside Frodo's `daily`.
  **Ori's date limit raised to 31 days, 2026-12-20.** A `daily` for 12.12 and
  one for 10.12 were refused by the 7-day limit (`MAX_BACKDATE_DAYS`) when
  filed on 20.12. The limit is now 31 in `mcp_server.py`; `ori.md`,
  `frodo.md`, the Ori README and the agent table of `dev.md` say the same,
  and `test_commit_date.py` checks 31 passes and 32 is refused. **Not
  tested:** a live Frodo -> Ori run (new definitions reach a new session
  only). **Known gap:** the further back, the less brain/'s history is in
  date order; a one-month typo in a date now passes.
  On 2026-10-17 the service stopped being a full session with the Telegram
  channel (`cc-channel`): it now runs the router, `gandalf --no-sync --yolo
  --remote-control gandalf-router`, in tmux session `gandalf`. One session
  instead of two; a full session is `gandalf --full` by hand.
  **`faramir`, the calendar, 2026-10-17.** First slice of Step 4: only the
  calendar (reminders and delegation are not built). The calendar is a
  claude.ai connector, not an entry in `.mcp.json`, so the router session
  must not be `--strict-mcp-config`. Main calendar read and write, shared
  ones read only. Reading and adding an event for the owner alone need no
  yes; deleting, moving, editing and events with guests come back as a
  plan. No brain/ access: the router matches backlog items itself and hands
  him the event's content only. A hook in his frontmatter
  (`.claude/hooks/faramir-guard/guard.py`) refuses `delete_event` and
  `update_event` — and `create_event` with guests, whose invitations go out
  by mail — without a one-use consent token: a `.md` file in
  `/tmp/faramir-consent/` that the router writes after the owner's `y` (its
  `tmp` write-guard allows it; Faramir has no `Write`). A new event has no
  id, so for `create` the token is tied to a fingerprint (SHA-256, 16 hex
  characters) of title, start, end and the sorted guests: the hook's refusal
  prints it, Faramir puts it in his plan, the router copies it into the
  token, Faramir repeats the call unchanged. Anything else under the
  connector that is not a read is refused. Tested:
  `.claude/hooks/faramir-guard/test_guard.py` (17 cases, the router's
  write-guard included). **Not tested:** a live run — tool names other than
  `list_events`, `update_event`, `delete_event` are guesses to verify with
  `/mcp`; that a frontmatter hook fires on connector tools of a sub-agent;
  whether the connector's own "ask each time" shows under `--yolo`.
  **Title mark, 2026-10-27.** Every event Faramir creates gets the prefix
  `[Gandalf] ` in its title, so the owner tells it from their own (a prefix,
  not a suffix: month and phone views cut the end). Edits keep it where it
  is and do not add it to the owner's events; existing events are not
  renamed. The hook is unchanged — the fingerprint is taken from the title
  with the prefix.
  **Known gaps:** the guest field's name in `create_event` is a guess
  (`attendees`, `guests`, …, or any key with attend / guest / invit /
  particip in it; a non-list shape counts as guests) — a field named
  otherwise passes as "no guests"; description, place and reminders are not
  in the fingerprint; the delete and update tokens bind the event id and
  action, not the content of the change. `respond_to_event` is not on his
  tools.
  **`dain`, finance analyses, 2026-10-18.** Four tasks in his own file, no
  skill: `earnings-review` (results against the thesis of the latest
  pre-investment analysis, in the layout of the ASML review of 2026-10-14),
  `pre-investment`, `calendar` (a list, nothing written) and `rebalance` (a
  report, no file; the thesis' triggers are quoted word for word, a missing
  one is "brak progu w tezie"). Boundaries: Thorin keeps the portfolio record
  (Dáin only reads `finance.md`), Gloin fetches company reports (Dáin calls
  him), Gimli counts. Writes only `knowledge/finance/analyses/`, only after
  the owner's yes to a plan holding the whole file, commit through Ori;
  `privacy: private` by default, `public` only for a file with no position or
  decision. Gloin gets a ticker, class and first-buy date; Legolas public
  names; nothing else leaves. Router: the `Agent(...)` list, a route and a
  section, plus a row declining "advise what to buy". Tested: write-guard
  cases (`test_guards.py`: analyses allowed; `<TICKER>/`, `core/finance/`,
  non-`.md`, the repo refused). **Not tested:** a live run, TSMC Q3 (the first
  real case; a foreign filer's report may not come through Gloin). Needs a
  change in brain/: the Writers row of `knowledge/finance/CLAUDE.md` still
  says "Agents: read-only". E7 stays open: its item 2 (pre-investment) and 3
  (portfolio report ≈ `rebalance`) are now Dáin's.
  **`glorfindel`, the trainer, 2026-10-19.** Four tasks in his own file, no
  skill: `cycle`, `week`, `retro`, `adjust`. Reads the goal, body, health and
  gear records, `current/fitness/`, earlier plans, Strava (read-only, six
  tools) and `fitness.db` through Gimli (called by him, not by the router;
  PRIVATE, the MVP exception). Writes only
  `current/fitness/plans/YYYY-MM-DD.md` (`-<type>` suffix when the name is
  taken), append-only (no `Edit`), after the owner's yes to a full plan;
  commit through Ori. Planning inputs (days, minutes, restrictions on the scale
  ignoruj / uważaj / omijaj, football) are asked each time. Web through Legolas
  with the problem anonymised and five rounded fields (sex, age, weight, height,
  level) — the owner's explicit yes. The calendar is not his: the report's
  `WYDARZENIA` block goes through the router to Faramir; the Sunday 19:00
  "Planowanie tygodnia" is a reminder, nothing starts him by itself. Facts for
  `core/` go out as `DO ZAPISANIA PRZEZ FRODO`. Tested: write-guard cases
  (`test_guards.py`). **Not tested:** a live run; the Strava tools from a
  sub-agent; Gimli called from him; recurrence in Faramir's `create_event`.
  **Strava hour rule (investigation 2026-10-19), in `glorfindel.md`:** local
  time from `start_date_local` of `get-activity-laps` (the `Z` is Poznań
  wall-clock, CEST until 2026-10-25, then CET — not UTC); the true start is the
  laps' `start_date` (UTC); the time of `get-activity-details` (`Date`) is 2 h
  too late (probably a double zone conversion) and is not used; an activity
  without laps gets no hour or an uncertain one; the log and `fitness_upsert`
  take the date only, from `get-all-activities` or `start_date_local`. Evidence:
  runs 20558714823 and 20546542340. Limit: the raw `start_date` / `timezone`
  of details were never seen — an inference from the difference. **Open:**
  `db/fitness.db` unchecked for the same shift (a Gimli query, separately).
  **`daeron`, the guitar trainer, 2026-10-27.** Four tasks in his own file, no
  skill: `cycle`, `sprint` (two weeks, a menu to pick from, never a duty),
  `retro`, `adjust`. Guitar is a hobby: light tone, no counted missed days,
  about 15 minutes a day as an orientation. The programme is the whole of the
  technique, with muting in every sprint, and techniques are combined in
  played fragments, not only drilled. Reads `core/identity/guitar.md` and the
  guitar goal, `current/daily/` (free text), notes through Samwise and earlier
  plans; Rocksmith 2014 has no API, so only what the owner reports counts, and
  he assumes neither a game library nor tabs. Writes only
  `current/guitar/plans/YYYY-MM-DD.md` (`-<type>` suffix when taken), no
  `Edit`, after the owner's yes to a full plan; commit through Ori. There is no
  list of bands in his file: the taste is read from the section Gust of
  `core/identity/guitar.md`, general (public) knowledge of styles and
  techniques from the notes in `knowledge/guitar/` (Glob and Samwise, not
  tied to a file name). The taste is a starting point, not a limit: he
  recommends pieces and artists from outside it, marks them "spoza gustu"
  with a reason, and the owner rejects or approves them in the sprint's
  `PLAN`. Gaps in `knowledge/guitar/` (playing by ear, theory, a band not
  described) he fills through Legolas with public terms and the musical
  direction, nothing private; he does not invent, and says plainly when
  unsure of a technique or difficulty. (The first version of the file, commit
  `e88b066`, held the list; it was moved to brain/ in a later commit, the
  history was not rewritten.) The calendar is not his: the
  `WYDARZENIA` block (review Sunday 09:00–09:30 every second week, first
  sprint 2026-11-02 to 2026-11-15) goes through the router to Faramir.
  Tested: write-guard cases (`test_guards.py`). **Not tested:** a live run;
  Legolas with a musical direction; a first sprint after the section Gust and
  the notes in `knowledge/guitar/` are written; whether recommendations from
  outside the taste hit it and the owner's level; recurrence in Faramir's
  `create_event`. **Open in brain/ (the owner's or Frodo's):** the section
  Gust in `core/identity/guitar.md` and the style note in `knowledge/guitar/`
  (Frodo, in progress); the Writers row
  of `current/CLAUDE.md` still says other agents are read-only (as for
  Glorfindel); `current/guitar/CLAUDE.md` does not exist; the backlog entry
  `plan-nauki-i-gitary-sprinty` is to move to "in progress (guitar)", the plan
  for learning other interests stays open there.
  **Frodo and `current/guitar/`, 2026-10-27.** So that Frodo can file
  `current/guitar/CLAUDE.md` and add Daeron to `current/CLAUDE.md`, the
  write-guard got a new place kind, `brainfile:<path>` — exactly one file, not
  the folder around it, nothing beside or below it; no other agent uses it, so
  nothing else is opened (tests: Glorfindel's and Daeron's guards still refuse
  `current/CLAUDE.md`). Frodo's hook now allows `current/guitar/` except
  `plans/` (Daeron's) and the one file `current/CLAUDE.md`, to be changed only
  with `Edit`, only the Writers table and the Subfolders list, with the
  owner's approval of the change. Frodo has to be started anew to load it.
  **`rumil`, the learning teacher, 2026-11-02.** Four tasks in his own file, no
  skill: `topics` (the bank of topics), `week` (seven sessions of about 30
  minutes, Monday to Sunday), `retro`, `adjust`. Every session is a concrete
  task with a "done when"; the default shape (recall, task, one line of
  result) gives way to `current/learning/method.md` if it exists (a Frodo
  `interview`, optional, to come). Priorities are asked in the first `PYTANIA`
  of each `week`, none are kept. Reads the bank, the method, the learning
  lines of `current/daily/` (free text; sessions are reported through `daily`),
  the source notes in `knowledge/` and `backlog/`, earlier plans. Writes
  `current/learning/plans/YYYY-MM-DD[-type].md` (append-only), edits
  `current/learning/topics.md` in place (the one place he has `Edit` for) and
  writes `current/learning/CLAUDE.md` once, in his first plan; after the
  owner's yes, commit through Ori. The write-guard names exactly those files
  (`brainfile:` for the two), so `method.md` stays Frodo's (his hook got that
  one file) and Glorfindel's and Daeron's folders stay closed. The bank's
  format (blocks with status `[ ]` / `[~]` / `[x]`, area, source, time,
  "done when", task, tags) is described in `rumil.md`; the first
  `topics.md` is the next step, after this PR is merged and in a new session,
  built from the source files, not from a summary. Retro and planning are
  Sunday 20:00–20:30 (`WYDARZENIA` through the router to Faramir; Glorfindel
  19:00, Daeron 09:00 every second week); flashcard material goes out as
  `FISZKI` to Arwen on the owner's yes. Out of scope: English, guitar,
  training, the calendar; Danish only as a parked topic. Tested: write-guard
  cases (`test_guards.py`, 17 tests). **Not tested:** a live run; recurrence in
  Faramir's `create_event`; whether `daily` notes about learning are found.
  **Open in brain/:** the Writers row of `current/CLAUDE.md` (Frodo, with the
  owner's approval); the backlog entry `plan-nauki-i-gitary-sprinty` — mark
  its learning part as done (the owner or `DO ZAPISANIA PRZEZ FRODO`). Rúmil
  and Frodo have to be started anew to load the changes.
  **`bombur`, the cook, 2026-12-07.** Five tasks in his own file, no skill:
  `suggest` (what to cook, the protein gap; the only task that asks about the
  pantry), `week` (the menu after the Sunday retro, a shopping list as text
  in the answer, macros summed from the recipes), `recipe`, `proba`,
  `review`. Reads the health records and `eating-sensory-profile.md`, the
  training plan's nutrition part, the daily log, `knowledge/recipes/` and
  both histories. Macros are his estimate (`kcal`, `protein_g` per portion,
  `macros: estimate` in the recipe's frontmatter): no database, no web, no
  Legolas, no Fitatu (the owner reports weekly averages in words at the
  retro). Two append-only histories in one entry format (date, what, result,
  conclusion, next time; shared with the project log planned for Círdan): a
  sibling `knowledge/recipes/<slug>.log.md` per recipe (the recipe file shows
  the current version) and the PRIVATE `current/meals/proby.md` of trials
  outside own recipes too; `suggest`, `week` and `recipe` read both before
  proposing. Entries come from the daily note (the router offers `proba`
  after Frodo's `daily`; `frodo.md` unchanged), the weekly `review` and
  "zapisz, że…". Writes `knowledge/recipes/`, `current/meals/plans/`,
  `proby.md` and `current/meals/CLAUDE.md` (his first plan, as Rúmil's);
  after the owner's yes, commit through Ori. The write-guard names the
  folders and `brainfile:` for the two files; Frodo's hook got
  `!brain:knowledge/recipes` so that Bombur is the only writer of recipes
  (the owner: if it gets in the way, back it out). Tested: write-guard cases
  (`test_guards.py`, 20 tests). **Not tested:** a live run; whether Bilbo's
  index of the `.log.md` files crowds out recipes in Samwise's results.
  Out of scope: the shopping list in the calendar (router to Faramir, later),
  the Círdan project-assistant extension (a separate request). **Open in
  brain/ (the owner's, Frodo's or Círdan's):** `knowledge/CLAUDE.md` and the
  recipes' rules still say only the owner writes there; the Writers row and
  Subfolders list of `current/CLAUDE.md` (`meals/`); merging the backlog
  items (Bombur, the dinner planner, the recipe book with variants) into one
  project and correcting the dossier (Foodvisor → Fitatu since 2026-08-01).
  Bombur and Frodo have to be started anew to load the hooks.
  **`cirdan` as the project assistant, `retro-projektu`, 2026-12-07.** No new
  agent: one new task in his own file. After a project's stage he interviews
  the owner (what worked, what went wrong, what to change in the template or
  `CLAUDE.md`, what was tried, decisions with alternatives, missing skills)
  and composes entries shown verbatim in a `PLAN`; on the owner's yes he
  appends them to `knowledge/projects/<slug>.log.md` (`type: project-log`,
  `privacy: private`; the dossier stays stable) and, for a lesson that holds
  across projects, to one shared `knowledge/projects/lessons.md`. Entry
  format shared with Bombur's histories (`## date — decyzja|eksperyment:`,
  Wynik, Wniosek, Następnym razem; a decision also Alternatywy and Wrócić do
  tego); append-only. The owner keeps no diary by hand. Skill gaps go out as
  `DO ZAPISANIA PRZEZ RÚMIL` (the router offers `topics`; Círdan does not
  write `current/learning/`), template changes as `DO ZMIANY W PROJEKCIE`
  (text only). After a Frodo `daily` the router offers `retro-projektu` only
  when the note names a project or stage. The write-guard needed no change
  (`brain:knowledge/projects` already covers logs and `lessons.md`; it cannot
  tell a log from a page of the owner's, so that line is drawn in the
  instructions); `test_guards.py` got the Círdan case (28 tests together
  with Frodo's `update-rules` ones).
  **Not built:** `decyzja` (log one decision on the spot) and `przed-pracą`
  ("did I already try this?"), both after the Planszówki pilot; collecting
  entries before a merge (a PR-template point). **Not tested:** a live run;
  that Bilbo indexes a log with the per-file privacy of its frontmatter.
  **Open in brain/:** `knowledge/projects/CLAUDE.md` says the dossier is
  written by `develop-idea` only — to add the logs and `lessons.md` (Círdan,
  `retro-projektu`, append-only), now a job for Frodo's `update-rules`, one of
  the three first uses; the backlog item
  `asystent-projektu-decyzje-i-eksperymenty` to mark as built.
  **`frodo`, `update-rules`, the writer of folder rules, 2026-12-07.** The
  `CLAUDE.md` rule files of brain/ folders had no sanctioned writer, and the
  owner does not edit brain/ by hand. No new agent and no per-agent
  self-edit: one new task of Frodo's, in his own file. Every change is a
  `PLAN` with the exact diff (old and new text) and the owner's `y`; a change
  that widens a writer's zone or lowers a privacy level is flagged **"to
  zmienia uprawnienia"**; rules are never deleted (appended, or the old line
  marked superseded; history in git); a change that would widen Frodo's own
  zone is not made by him but handed back for the owner's manual edit; the
  commit goes through Ori. Scope: every folder's `CLAUDE.md` except `core/`
  and the root `brain/CLAUDE.md`, which stay manual or in a full session.
  Write-guard: a new place `rulefiles` — a file named `CLAUDE.md` anywhere
  under brain/ (allowed also inside a carved-out folder, since carve-outs
  protect content), refused under `core/` (even though Frodo's `brain:core`
  allowed it before) and at the root; an existing file only with `Edit`
  (`Write` over it refused; creating a new folder's file with `Write` is
  fine); an `Edit` whose new text is shorter than the old is refused — a
  tripwire, not a proof (a same-length replacement passes; the plan's diff
  and git are the rest). Only Frodo's line has it; Rúmil's and Bombur's
  `brainfile:` entries for their own `CLAUDE.md` are unchanged, so those two
  can still rewrite theirs. `brain-instruction-sync` needed no change: it
  injects the rule chain at the first `Read` / `Edit` / `Glob` / `Grep` in a
  session, so a changed rule reaches a new session. The bootstrap copies in
  `.claude/brain-skeleton/` cover only some folders and are not touched; Frodo
  reports whether a copy exists and that it was left as it was. Tested:
  `test_guards.py` (27 tests, the rule-file cases on a throwaway brain/).
  **Not tested:** a live run. **First uses, after merge (owner's words, one
  run each):** `knowledge/CLAUDE.md` (Writers row for Bombur),
  `knowledge/recipes/CLAUDE.md` (writers and the `<slug>.log.md` history
  rules), `knowledge/projects/CLAUDE.md` (project logs and `lessons.md`,
  written by Círdan's `retro-projektu`) — each shows its diff and each widens
  a writer, so each is flagged. Frodo has to be started anew to load the hook.
  **`finrod`, the persona builder, 2026-10-21.** Runs the `persona` skill
  from the router, one stage per turn (scope, catalogue, one digest batch,
  card, validation); the stage is read from disk (`status`), so a new session
  resumes with "kontynuuj <kto>". A sub-agent has no shell, so the scripts of
  `.claude/scripts/personas/` are wrapped in the `mirdain` MCP server (nine
  tools; refuses bad slugs, ids and paths). Writes `.md` files under
  `knowledge/personas/` and `/tmp` only (folder-level: the guard cannot pin a
  slug, so another persona's folder is closed by his instructions, `CLAUDE.md`
  by the guard); reads `knowledge/personas/` and the repo, never `core/` or
  `current/`. Digests: `narvi` (Claude) — the `agy` path stays off since
  2026-10-10 and the skill says so. Web through Legolas (public names), commits
  through Ori. `validation_start` only on the owner's word (quota). The
  IMPLEMENTATION.md entry for a built persona is Aulë's, on the owner's word.
  Tested: `test_guards.py` (write and read cases), `test_mcp_server.py`
  (refusals). **Not tested:** a live run, `fetch` from the network, a
  detached `validate.py`, the card step at 300+ digests (first run: Will
  Larson). Decision: the owner shortens the catalogue gate only after the
  first built persona.
  Needs a change in brain/: an exception in `current/fitness/CLAUDE.md` for
  `plans/` (the router orders it).
  **Left open:** the rest of the new agents on the real brain (the lists
  under each phase above); the GPW report fetch (Phase 5); the
  claude.ai-synced skills in a full session (Stage 2); trimming the router's
  prompt and the agent descriptions if the start matters.

Expected: a router start near the 16 k measured below for the router-shaped
agent without `Skill` (headless; interactive will be higher), and a main
conversation that grows by results instead of by every file read. Each
domain-agent run costs CLAUDE.md + memory (4.9 k today) plus its preloaded
skills.

**Checks before Stage 3 — done 2026-10-11.**

`/context` in a fresh session (twice, identical): 35.4 k — system tools 13 k,
skills 10 k (project ~3.0 k, built-in ~2.5 k, claude.ai sync ~4.5 k),
CLAUDE.md + MEMORY.md 4.9 k, system prompt 3.5 k, custom agents 1.4 k, MCP
instructions 1.1 k, MCP tools 0.6 k. MCP tool schemas are deferred (32.1 k
outside the context). The API counts ~50.6 k on the first call of the same
kind of session, so `/context` under-reports by ~15 k; the prefix read from
cache on every fresh start is ~24.2 k where `/context` shows 16.5 k for
prompt + tools, so about half of the gap is probably there (inferred from
the cache numbers, not measured directly).

Headless runs (`claude -p … --model haiku --output-format stream-json`, one
turn each, session not persisted). Headless loads fewer built-in tools than
an interactive session (27; no `AskUserQuestion`, `Artifact`, …), so its
baseline is 33.8 k against the interactive ~50.6 k: read the rows as
differences, not as what the router will cost interactively.

| Run | First call | vs baseline |
|---|---|---|
| baseline (`--add-dir brain`) | 33.8 k | — |
| `--strict-mcp-config` + samwise, gimli | 31.2 k | −2.6 k |
| `--disable-slash-commands` (no skills, no `Skill` tool) | 22.8 k | −11.0 k |
| `--setting-sources project,local` | 28.7 k | −5.1 k |
| `--agent beorn` (3 tools + samwise) | 13.5 k | −20.3 k |
| `--agent beorn` + strict | 12.6 k | −21.2 k |
| router-shaped agent (`Read`, `Grep`, `Glob`, `Skill`, `Agent`, `SendMessage`, `Write`, samwise, gimli) + strict | 27.0 k | −6.8 k |
| the same + `--setting-sources project,local` | 21.9 k | −11.9 k |
| the same without `Skill` | 16.0 k | −17.8 k |

1. Breakdown of the start — above.
2. `--strict-mcp-config` drops the claude.ai connectors too: only the servers
   from `--mcp-config` remain. They are account connectors, not entries a
   JSON file can list, so a session that needs Calendar cannot be strict.
   Token effect is small (−2.6 k):
   strict is a privacy boundary, not a saving.
3. `--agent <name>` limits the tools to the agent's `tools:` (3 built-in +
   samwise for `beorn`; `Agent(gimli, radagast, beorn)` is accepted and
   shows up as the agent tool) and cuts the start to 13.5 k. The session
   still loads CLAUDE.md and memory.
4. Custom sub-agents do load CLAUDE.md and MEMORY.md: `erestor`, told to use
   no tools, quoted the commit trailer, the chat language and the first
   memory entry. Its start is 9.6 k, about half of it those two files — so
   slimming CLAUDE.md pays off per agent run as well as per session.
5. `--setting-sources project,local` hides the 32 claude.ai-synced skills
   (67 → 35 listed, −5.1 k); memory still loads. It also drops
   `~/.claude/settings.json` (`model`, `remoteControlAtStartup`, `tui`, …),
   so a launcher using it must pass what it needs on the command line. No
   per-project switch for the synced skills alone was found.

6. A sub-agent can spawn its own sub-agent: a test agent with
   `Agent(inner)` in its `tools:`, itself spawned by the main session,
   called `inner` and got its reply.
7. `skills:` in an agent definition preloads the full skill body (a test
   agent with only `Read` quoted a heading of `idea`); a sub-agent given the
   `Skill` tool instead sees the whole listing (62 entries).

What this means for Stage 3:
- `Skill` is the expensive tool of the router: 11 k with every skill listed,
  ~5.9 k with the synced ones hidden — hence rule 2.
- `--strict-mcp-config` cannot be used in a session whose agents need the
  connectors — hence rule 6.
- Slimming CLAUDE.md pays per agent run — hence Phase 0 (b).

Seen after the restart: `gimli`, `legolas`, `erestor`, `gloin`, `narvi` are
listed with their narrowed tools, the `gimli` server connects, and the four
`disable-model-invocation` skills are out of the model's listing.

---

## I.O.R.E.T.H. — medical examinations (2026-11-26)

UC-3 had no place for lab results. `ioreth` (`.claude/agents/ioreth.md`) keeps
them and reads them back: tasks `import` and `interpret`, the store and its
MCP server in `.claude/scripts/ioreth/`.

Decided with the owner:
- Files are attached in the conversation; the router passes their paths. Seen
  in a router session: an image lands under the session's temp directory, a PDF
  under `~/.claude/uploads/`, and the router could `Read` both. Neither layout
  is relied on by code — only the agent opens the file.
- **No originals are stored.** Each examination is a transcription
  (`core/health/labs/reports/`) and, for tabular results, rows in
  `db/labs.db` linking to it. Both come from one reading of the document, so
  the owner's check of the table before `y` is the only verification.
- The source is kept (provider, collection point, order and exam numbers,
  dates) so the original can be asked for. PESEL, address and anything else
  identifying the owner is not.
- Interpretation: out of range, change over time, what to take to a doctor. No
  diagnosis, no treatment advice. Blood first; urine alike; descriptive
  examinations are transcribed and not interpreted from images.
- Web (through Legolas): generic parameter names only.

In code, not in the instructions: status and change are computed from the
printed strings; `save` refuses a report that differs from the previewed one,
a duplicate, and a PESEL; nothing is deleted (`superseded_by` on the row, the
new file names the old one).

The `ioreth` tools are not on the allow list of `.claude/settings.json`; adding
them there is the owner's call.

For the owner in brain/: the `labs.db` row in `db/CLAUDE.md`, and Ioreth in the
writers table of `core/CLAUDE.md`, which still says other agents only read.

---

## GitHub access — G.W.A.I.H.I.R. (planned 2026-12-24, built 2026-12-25)

**Status (2026-12-29): run against GitHub and merged (pull request #119);
the live checks passed.** The owner wants Gandalf to work with GitHub. So far:
- the token is created;
- the list of repositories was checked (58);
- Gwaihir opened #119;
- `Read` on the token file was refused in a full session (the owner's test);
- in the router started with `--yolo`, the `gwaihir` sub-agent posted a
  [comment on #107](https://github.com/Jarkendar/Project-G.A.N.D.A.L.F./pull/107#issuecomment-8195045745)
  after the owner approved its exact text, and the owner confirmed that the
  permission prompt appeared: the `ask` rules below work for a sub-agent.

Requirements:
- read the owner's existing repositories;
- create new repositories, always **private** — making one public stays the
  owner's act;
- open pull requests and reply to comments;
- read review comments and issues;
- **no merging**.

**The token cannot enforce these limits.** Merging needs `Contents: write`, the
permission that pushing a branch needs; creating a repository needs
`Administration: write`, which also allows changing its settings (visibility
included) and deleting it
([GitHub's permission list](https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens)).

Built (`.claude/scripts/gwaihir/`, `.claude/agents/gwaihir.md`):
- No bare `gh` for the model, but an MCP server with a narrow tool list: read,
  create a repository (always private, with a README), open a pull request
  between branches already on GitHub, reply on a pull request. No merge, push,
  delete or settings tools; only repositories the token's user owns.
- Only the server reads the token, on every call; without it the server starts
  and each tool says what is missing.
- The G.W.A.I.H.I.R. sub-agent holds only those tools. Each write is a plan
  with the exact text first; the write tools are also on the `ask` list of
  `.claude/settings.json`, so that the harness prompts. Being off the allow
  list is not enough: the router service runs with
  `--dangerously-skip-permissions`. An explicit `ask` rule prompts in that mode
  too and a `deny` rule holds in every mode
  ([permission modes](https://code.claude.com/docs/en/permission-modes)); the
  page does not speak of sub-agents.
- Text read from GitHub is data, not instructions (the agent's and the
  router's rules).
- These limits hold for this agent and its token only; they change nothing
  about what a `gh` login on the Pi can do.

**The token file.** Most agents hold `Read` without a read guard, and a full
session has a shell, so `.claude/settings.json` now denies `Read` and `Edit`
on `~/.config/gandalf/**`. A script run from a full session's shell is not
covered.

A plain issue is never answered: GitHub would allow it only with
`Issues: write`, which was not requested.

The owner's steps (all done):
1. Create a fine-grained personal access token. Repository access: "All
   repositories"; expiry: e.g. 90 days. Permissions: Metadata read, Contents
   read/write, Pull requests read/write, Issues read, Administration
   read/write. Nothing else — no Workflows.
2. Save it on the Pi, never paste it into a chat:

   ```bash
   mkdir -p ~/.config/gandalf && (umask 077; read -rs T && printf '%s\n' "$T" > ~/.config/gandalf/github.token)
   ```

3. Merge the pull request and start a new session.
4. Check live: ask for the list of repositories; ask a full session to `Read`
   the token file — it must be refused; in the new session, in the router
   started with `--yolo`, try one write on a repository that does not matter
   and see the permission prompt.

Apart from this token: `gh` on the Pi has no login (checked 2026-12-25), so
Aulë's `gh pr create` fails until the owner runs `gh auth login`.

Optional second barrier: protection of `main` on GitHub. For private
repositories on a free account it likely needs a paid plan (not confirmed).
With one shared account, a required approval would also block the owner's own
merges, since nobody can approve their own pull request.

**Decisions** (the owner's yes to the plan, 2026-12-25): the name
G.W.A.I.H.I.R.; pull requests only from branches already on GitHub, no code
written or pushed elsewhere; a new repository holds a README and nothing from
the Pi. Either of the last two can be reopened as its own change. (Both
reopened for a new project repository — see "Project kickoff" below.)

---

## Project kickoff (approved 2026-12-29, built 2026-12-30)

**Status: built and tested offline; nothing run live.** From an approved MVP
description to a new private repository, seeded with a contract and a team of
agents that builds it on another computer. The plan:
[PROJECT-KICKOFF.md](PROJECT-KICKOFF.md).

Built:
- `templates/execution/` — agents `lead`, `implementer`, `tester`, `reviewer`,
  `scribe`; team rules and limits; settings, guard hook, pre-push hook;
  `start.sh`, `doctor.sh`, `board.py`; the `builder` user's setup (required for
  the pilot, the owner's decision of 2026-12-30).
- Gwaihir: `preview_seed` (allowed) and `push_seed` (asks).
- Círdan: task `start-projektu`; Gandalf: the route to him and then Gwaihir.

Choices the plan left open:
- The seeded settings allow Bash and file edits, narrowed by `deny`, `ask` and
  the hooks, so that the coordinator can build and merge on its own.
- `doctor.sh` compares the protective files with the seed commit (the one that
  added `.claude/settings.json`; the repository's very first commit holds only
  the README). `team/limits.json` is left out, so the owner can tune it.
- The pre-push hook finds a task merge by its subject, `merge(T<n>): …`, and
  refuses other merge commits on `main`. A fast-forward of code onto `main` is
  not seen; `start.sh` sets `merge.ff false`.

Two decisions of 2026-12-25 (GitHub access, below) are reversed for new project
repositories only: such a repository gets more than a README, and code (the
template) is pushed there from the Pi.

To check live: `push_seed` against GitHub (after the merge — it reads the
template from `main`), Círdan's write into `/tmp/gandalf-kickoff/`, the hooks
and permission rules in the new repository, resume (interrupt a pilot session
on purpose once), the `builder` user.

Deferred to later projects: protection of `main` (needs GitHub Pro), a sandbox,
Docker, issues as input, analysis of the journals.

---

## Long-term (condensed)

Steps 4–11 from the README roadmap, condensed for orientation. Detailed tasks will
be written here as each step becomes near-term. **Order is a guess; Smeagol's logs
reshuffle it.**

- [ ] **Step 4 — F.A.R.A.M.I.R.** — calendar integration, reminders, delegation
  to `agentic-sdlc-forge` for dev tasks via n8n / HTTP. Calendar built
  2026-10-17 (`faramir`, awaiting a live check); reminders and delegation left.
- [ ] **Step 5 — L.E.G.O.L.A.S.** — outbound web search (DuckDuckGo first,
  self-hosted SearXNG later). Only agent with external network access.
  A first narrow version exists since 2026-10-10 (`.claude/agents/legolas.md`,
  `WebSearch` + `WebFetch`, target of the forked research helpers). The
  Gandalf route is done (2026-10-18: the router calls him for research and
  does quick public checks itself); the search backend is still this step.
- [x] **Step 6 — First skill: White Council** — multi-perspective deliberation
  over a hard question; validates the agent/skill split in practice.
  Design agreed 2026-09-28 (one card-driven agent, persona and role cards) —
  see the detailed section above. Built and in use: `beorn`, `elrond`,
  `finrod`, `narvi` and the `council` and `persona` skills; the roster keeps
  growing (smoke test 2026-10-05; Polish voices and career advisers still
  open in the detailed section).
- [ ] **Step 7 — Ollama + engine abstraction** — model-agnostic interface; agents
  become portable across Claude API, local Ollama, and hosted OSS. This is the
  point at which the system actually becomes local-first.
- [ ] **Step 8 — Migrate to RPi 5** — observe what breaks under ARM + memory
  constraints, optimise model choices.
- [x] **Step 9 — B.I.L.B.O. + vector DB** — indexer over `brain/`, pulled forward
  ahead of Samwise (see detailed section above, right after Step 3). Reader
  side (Samwise, Step 3) is now built and consuming this index. Running on the
  Pi since 2026-09-22. Still open, now split into three tracks: automatic
  triggering (commit hook), chunking v2, and the Qdrant + reranker RAG —
  see the parking lot.
- [ ] **Step 10 — T.R.E.E.B.E.A.R.D.** — nightly compression pass, supersession
  resolution, archive retrieval. Meaningful once 6–12 months of data accumulate.
  Brings the retrieval filters deferred from Stage 3 (Q5b): default search skips
  `superseded_by` files (payload already indexed in Qdrant), history on request.
- [ ] **Step 11 — Optional voice layer** — Whisper.cpp (STT) + Piper TTS —
  only if real usage proves it's wanted.

---

## Capability extensions (beyond the current roadmap)

These capabilities complement steps 1–11 without replacing them. They are
sequenced separately because they cut across multiple steps or depend on
capabilities that do not exist yet. Detailed tasks will be written when the
relevant prerequisites are in place. **Order is still a guess — Smeagol's logs
reshuffle it.**

- [ ] **E1 — Conversational gateway (multi-channel + voice in).** Two-way
  interface: hold a conversation with Gandalf via Telegram, Signal, email, or
  voice — one conversation thread that follows you across channels. Builds on the
  existing n8n ingestion layer by adding a response path. Gateway dispatch is a
  natural fit for a new agent (posłaniec/dispatcher role). Prerequisites: Step 2
  (Smeagol, for per-session correlation) and a deployed n8n flow in `pi-automate`.
- [ ] **E2 — Proactive scheduler (extends F.A.R.A.M.I.R.).** Natural-language
  recurring tasks initiated by the system rather than the user — morning briefings,
  weekly retros, bill-due reminders — delivered through the gateway (E1). Shifts
  the system from purely reactive Q&A to an assistant that shows up unprompted.
  Substrate: systemd timers and n8n already in `pi-automate`; scheduling logic
  extends Step 4 (Faramir).
- [ ] **E3 — Session and log retrieval (FTS5).** Concrete implementation for the
  unassigned "log-analysis" role in the step table: SQLite FTS5 index over
  Smeagol's logs and `brain/conversations/` enables natural-language queries over
  past sessions (*"what did we discuss about X?"*, *"when did I last work on Y?"*).
  Tightly coupled to Steps 2 and 3; inexpensive to add once the log format is
  stable.
- [ ] **E4 — Self-improving skills loop.** After a successful multi-agent workflow,
  a reflection step asks whether the sequence generalises; if yes, it writes a
  reusable skill file and exports it to `prompt-vault`. The fellowship's playbook
  grows with use rather than requiring manual authoring. Requires a triggering
  heuristic and a human-review gate to prevent skill noise. Logically dependent on
  Step 6 (White Council validates the pattern first).
- [ ] **E5 — Evolving user profile.** Manual foundation in place (2026-06-10):
  living documents in `core/identity/` (`profile.md`, `goals.md`, `contacts.md`),
  `/update-core` skill for curated human-confirmed writes. Next: agent-curated
  updates (G.A.L.A.D.R.I.E.L.'s model), append-only with `superseded_by` pointers.
  Profile data stays in private `core/`; auto-update logic must not bypass the
  privacy gate. See parking lot: "Profile self-update guardrails".
- [ ] **E6 — Programmatic tool calling (RPC).** Phase 2+ addition under the engine
  abstraction layer (Step 7): the agent writes a short script that calls tools
  procedurally, collapsing multi-step pipelines into a single inference turn.
  Reduces per-query token cost on a Pi budget. Requires an execution sandbox. Not
  meaningful before the engine abstraction exists.
- [ ] **E7 — Finance layer (3 skills).** Structure in place (2026-06-12):
  `core/finance/finance.md` (positions, accounts, strategy) +
  `knowledge/finance/<TICKER>/` (dated report files) +
  `knowledge/finance/analyses/` (pre-decision deliberations).
  Three skills to build when the structure is populated:
  1. **Report ingestion** — processes automated report summary from `current/inbox/`
     → appends to `knowledge/finance/<TICKER>/YYYY-QQ.md` (or annual).
  2. **Pre-investment analysis** — guided deliberation before a new position;
     writes to `knowledge/finance/analyses/YYYY-MM-DD_<TICKER>_pre-investment.md`.
  3. **Portfolio report** — periodic snapshot across all positions in `finance.md`
     cross-referenced with latest reports; output to `analyses/` or `conversations/`.
  Prerequisites: `finance.md` populated (personal data session), at least one
  company folder with a report.
- [ ] **E9 — Fitness DB sync (Strava → brain/db/fitness.db via /daily).**
  Schema: `activities(strava_id PK, date, sport_type, name, distance_m,
  moving_time_s, elapsed_time_s, elevation_m, average_hr, max_hr,
  average_cadence, average_speed, average_watts, calories, suffer_score,
  kilojoules, workout_type, synced_at)`. Written by `/daily` skill on every
  Strava activity match (INSERT OR REPLACE — idempotent on strava_id).
  Analysed exclusively through G.I.M.L.I. (owner/analytical access model,
  documented in `brain/db/CLAUDE.md`). Auto-discovered by Gimli via `brain/db/*.db` glob —
  no configuration change needed. Enables: monthly/yearly distance totals,
  HR-zone trends, sport-type breakdowns, cross-period comparisons.
  Privacy: PRIVATE (same restriction as `smeagol.db`).

- [ ] **E8 — Cold storage offload (Google Drive) for `knowledge/` binaries.**
  Large binary files in `knowledge/` (PDFs, reference docs — never `core/`/`current/`,
  which stay local per the privacy split) move to Google Drive; a DB row holds the
  link, with a short summary/manifest kept in `brain/` as the always-available
  fallback. Indexing splits along the existing Bilbo/Samwise boundary: **Bilbo**
  (background, non-reactive — see README) builds and maintains two index tiers —
  a lightweight pointer/manifest index over the full files and a full embedding
  index over the summaries; **Samwise** (reactive, query-time) compares the
  incoming query against both tiers and decides whether the summary answers it or
  whether to resolve the stored link and fetch the full file on demand. Keeps cold
  blobs off the Pi's disk without losing them to opaque storage. Prerequisites:
  Step 3 (Samwise Mode 1 — extend to query both tiers) and Step 9 (Bilbo + vector
  DB — extend the write path to populate both tiers and store Drive links).

- [x] **E10 — `develop-idea` skill (2026-09-13).** Turns one raw project idea
  (pasted text, or a `backlog/projects/<slug>.md` reference) into a researched
  dossier at `knowledge/projects/<slug>.md`: feasibility assessment, web
  research on existing solutions/prior art, a proposed execution scenario,
  future expansion ideas, and a skill-growth assessment personalized against
  `core/identity/profile.md`/`goals.md`. Formalises and supersedes the
  raw-copy "promote" action in `/idea list` for ideas worth researching before
  starting; that raw-copy path still exists for trivial items. Structural
  precedent: `analyze-offer` (multi-section dossier, Stage/Decision lifecycle,
  update-in-place, compact-on-abandon). One new wrinkle worth noting: the real
  `brain/knowledge/projects/` already held 10 hand-written reference pages for
  shipped repos before this skill existed — a different, simpler content type
  (no `kind` field, typically `privacy: public`) now sharing the folder with
  this skill's dossiers (`kind: idea-dossier`, always `privacy: private`).
  Resolved with a `kind` field plus a hard-stop collision check rather than
  reshuffling the folder. → `.claude/skills/develop-idea/SKILL.md`,
  `.claude/brain-skeleton/knowledge/projects/CLAUDE.md`.

- [x] **E11 — `practice-prep` / `practice-review` skills (2026-09-18).** A
  prep/review loop for role-play practice with an external assistant (Gemini
  Live): mock interviews, explain-to-a-junior and explain-to-business drills.
  `practice-prep` (read-only) emits a paste-ready evaluator prompt — how to
  judge and how to summarize — personalized from `knowledge/career/`
  (`mock-interviews/`, `skills-matrix.md`, `interview-log.md`); the user
  writes the role and goal. `practice-review` re-checks the transcript
  independently (the sparring assistant's verdict is input, not ground truth),
  writes a record to `knowledge/career/mock-interviews/` and gated row notes
  to `skills-matrix.md` (never changes levels). Motivated by a session where
  an unprompted Gemini praised answers containing factual errors. Structural
  precedent: `english-prep` / `english-review`; language errors stay with
  those. → `.claude/skills/practice-prep/SKILL.md`,
  `.claude/skills/practice-review/SKILL.md`.
- [x] **E12 — A.R.W.E.N. + `flashcards` skill (2026-09-26).** Flashcards from
  what the owner learned (the chat, brain/ notes, `conversations/`, pasted
  text) into Anki, reviewed on AnkiDroid. A.R.W.E.N. is an MCP server on the
  official `anki` library: the Pi keeps a copy of the collection and syncs it
  with AnkiWeb around every write — incremental always, a full download only
  with nothing unsynced on the Pi, a full upload never (it would overwrite
  the phone's reviews). Ready-made servers were weighed and dropped: the
  AnkiConnect-based ones (ankimcp, the most used) need Anki desktop running,
  i.e. Qt under a virtual display on the Pi; the headless `anki-sync-mcp` had
  no users and would hold the AnkiWeb password. `flashcards` drafts atomic
  cards, places them in existing decks, drops duplicates, and adds only after
  the owner approves. **Privacy:** AnkiWeb is an external service — cards
  from PRIVATE folders need the owner's explicit yes per batch (the owner's
  choice, 2026-09-26). Knowledge, not speaking: the 2023 retro showed cards
  do not fix spoken English. → `.claude/scripts/arwen/`,
  `.claude/skills/flashcards/SKILL.md`.

- [x] **E13 — Forked skills: research split out (2026-10-07).** `context: fork`
  runs a skill in its own sub-agent context: no conversation history, no
  questions to the user mid-run, only the final result comes back. That fits
  skills with no confirmation gate and a lot of intermediate output, and does
  not fit the gated writers (privacy gate) or the orchestrators (a sub-agent
  cannot spawn further agents). Audit of all 19 skills: only `english-prep`
  and `practice-prep` (read-only, no gate) qualified outright — both now
  `context: fork`; where they used to ask the user they return `NEED: <what>`
  and the caller asks. The web-heavy phases of three gated skills were split
  into forked helpers, leaving every gate and every private read in the
  caller: `research-offer` (company, product, interview questions →
  `/analyze-offer` step 5), `research-idea` (prior art → `/develop-idea`
  step 7), `fetch-finance-reports` (EDGAR / GPW fetch **and** write of the
  public report files → `/ingest-finance` step 5; EDGAR `companyfacts` JSON is
  the biggest single payload any skill pulls). **Privacy:** the research
  helpers are web-only and receive just the offer's or idea's own words — never
  `core/`, `profile.md` or `goals.md`; `fetch-finance-reports` may write only
  under `knowledge/finance/<TICKER>/` and gets tickers and first-buy dates,
  nothing else. The helpers are `user-invocable: false` (no slash entry).
  Not forked, deliberately: `english-review`, `practice-review` (the
  transcript lives in the chat, and both gate their writes). Known gap:
  `english-prep` still creates `english-scenarios.md` when it is missing,
  against its own "writes nothing". → `.claude/skills/research-offer/`,
  `.claude/skills/research-idea/`, `.claude/skills/fetch-finance-reports/`.

---

## Open decisions / parking lot

These points need a decision before or during the relevant step. Documented here
so they don't get lost.

| Decision | Relevant at | Options / notes |
|---|---|---|
| ~~**SQLite for MVP**~~ | ~~Step 1~~ | **RESOLVED 2026-06-26.** Real `dev_tracker.db` from `dev_activity_deamon` repo as smoke-test fixture; GIMLI is source-agnostic (registry: `brain/db/*.db` ∪ `GIMLI_EXTRA_DBS`). Postgres deferred to Phase 2 / Step 8. |
| ~~**Smeagol log destination**~~ | ~~Step 2~~ | **RESOLVED 2026-06-24.** JSONL, one file per day, in `brain/current/smeagol/`, written by a Stop hook. See Step 2 above. |
| ~~**Samwise Mode 1 → Mode 2 threshold**~~ | ~~Step 3 / Step 9~~ | **RESOLVED 2026-07-03 — moot.** Mode 2 (semantic, via Bilbo's index) shipped directly since Bilbo already existed; there was no Mode-1-first phase to graduate from. Mode 1 (grep) survives only as Samwise's fallback when the index is unavailable. |
| ~~**`brain/db/` access contract**~~ | ~~Step 4~~ | **RESOLVED 2026-09-18.** Gimli's "sole reader" monopoly was unworkable for operational databases (Faramir's dispatcher must ask "what is due now" of its own DB). Replaced by an owner model: each DB has one owner that writes (INSERT, idempotent upsert, state-column UPDATE; never DELETE) and runs fixed, pre-defined operational reads on its own DB; G.I.M.L.I. keeps the monopoly on analytical / ad-hoc SQL. External systems (n8n) never write — they notify the owner, which applies the change. → `brain/db/CLAUDE.md`, `.claude/agents/gimli.md`. |
| ~~**brain/ rules — single source**~~ | ~~Step 0~~ | **RESOLVED 2026-09-18.** Rule files were kept in two places (`.claude/brain-skeleton/` and brain/) and had drifted: 17 of them differed or existed on one side only. Root cause: Claude Code does not load `CLAUDE.md` from brain/ (a sibling directory, not part of the project tree — verified: nothing loads without `--add-dir` + `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1`, and nested folder rules never load; an `@` import of a path outside the project does not load in headless `claude -p`), so skills pointed at the skeleton copy instead. Fix: brain/ is the single source (it describes itself, also for other tools); the skeleton keeps only data templates; `.claude/hooks/brain-instruction-sync/sync.py` injects brain/'s root rules at `SessionStart` and each folder's rules on the first Read/Edit/Glob/Grep there (Write: `PreToolUse`, whose context arrives together with the write result, not before it). Access via Bash does not trigger it. How it works, limits, and what to do when adding folders or debugging: `.claude/hooks/brain-instruction-sync/README.md`. |
| ~~**brain/ rules — scaffolding a new brain/**~~ | ~~Step 0~~ | **RESOLVED 2026-09-20.** Making brain/ the sole author of its rules broke the second supported setup path: `/init-brain` creation mode built a bare structure with no `CLAUDE.md` at all, so a new brain/ had no privacy levels, no frontmatter schema and no writer rules. Fix: the skeleton carries **bootstrap copies** of all 24 rule files — generic (personal examples and installation-specific databases stripped), copied only when a folder is created (`/init-brain` creation mode; `/daily`, `/idea`, `/english-review` for folders they create later), never read afterwards. Drift between the two copies no longer affects a live brain/ — it only makes a *newly created* brain/ slightly stale, and the hook always serves the brain/ version. Validation mode checks rule files for existence only and never restores them from the skeleton. Rejected alternative: exporting the snapshot from brain/ with a script + gitignored deny-list of private terms (built, then rolled back as premature — see git history of this branch if it is ever wanted). |
| ~~**Gimli's tools: read-only MCP server vs. a wider role**~~ | ~~Least privilege, Stage 1~~ | **RESOLVED 2026-10-10.** The question was whether Gimli should also manage (write) the databases. The 2026-09-18 contract above stands: each database's owner writes, Gimli holds only analytical reads — so his `Bash` is replaced by a read-only MCP server. → `.claude/scripts/gimli/README.md`. |
| **Skill / agent registry in Qdrant** | Step 7 | Owner's idea, 2026-10-10: index skill and agent descriptions as another collection and hand the router only the top 5 instead of the full listing. Under Claude Code the listing of the 22 project skills is ~2.7 k of a ~48 k start, and deferred tool loading already does this for MCP tools — small gain now. It is the right shape for the engine-agnostic router, where no harness builds the listing. |
| **Phase 2 orchestration framework** | Step 7 | LangGraph vs LlamaIndex vs custom thin wrapper. Decided when the engine abstraction layer is built. |
| **Log-analysis role** | Step 2+ | **Partially resolved 2026-07-01.** R.A.D.A.G.A.S.T. (Step 2.5) covers the *reporting/analysis* half generically (trends, anomalies, comparisons over any data handed to it) — it could analyze Smeagol's logs like any other input, once something feeds them to it. Still open: whether a dedicated FTS5 retrieval layer over Smeagol's logs (E3) is needed before that's useful, or Radagast + ad-hoc `brain/current/smeagol/` reads suffice. |
| ~~**`brain/` privacy in MVP**~~ | ~~Step 1–3~~ | **RESOLVED 2026-06-09.** Private content may enter the Claude API context window in MVP. See § "Privacy in the Claude-API MVP". Tightened in Phase 2 (Step 7). |
| **Gateway transport & channels** | E1 | Which messaging platforms to support first; how to correlate a conversation thread across channels; where session context is held between messages. |
| **Skill-authoring heuristic** | E4 | What conditions trigger "this workflow should become a skill" — what qualifies, minimum reuse threshold, and who reviews before it is promoted to `prompt-vault`. |
| **Profile self-update guardrails** | E5 | What the automated system is allowed to write or overwrite in `core/profile.md`; append-only vs field-specific rules; how proposed updates are surfaced for human review before committing. |
| **Summary-sufficiency heuristic** | E8 | Bilbo/Samwise split is settled (matches README: Bilbo non-reactive indexer, Samwise reactive retriever). Step 3 established a precedent worth reusing here: a fixed similarity threshold (0.5047, F1-calibrated) works for point-lookup queries but measurably fails broad/enumerative ones (0/3 recall on two golden-set queries even ungated) — so E8's "summary vs. fetch full file" rule should not be a bare score cutoff either. Still open: the actual decision rule (threshold + query-intent classification, most likely) and whether it needs the same point-lookup/broad-query judgment split Samwise now does. Decided when E8 is implemented. |
| ~~**Bilbo trigger mechanism**~~ | ~~Step 9~~ | **RESOLVED 2026-09-24.** `post-commit` + `post-merge` hooks in `.claude/hooks/brain/` (brain/'s existing `core.hooksPath`, so the hooks are version-controlled here — no systemd units, nothing in `pi-automate`). Each starts `index.py --if-new-commits` detached, guarded by `flock -n`; `meta.last_indexed_commit` records the indexed HEAD. The 2026-09-22 direction included a debounce; dropped for now as premature — added only if bursts of commits prove costly. → `.claude/scripts/bilbo/README.md` § Automatic reindex on commit. |
| ~~**Chunking v2**~~ | ~~Step 9~~ | **SUPERSEDED 2026-09-24 by Index v2** — the word-limit fixes it listed (token-based limits, heading breadcrumbs, table-aware splitting, merging tiny sections) are folded into a hierarchical index with a model swap, enrichment and a reranker. See Step 9 § Index v2. |
| **Vector store: Qdrant** | Step 9 | **Direction set 2026-09-22: Qdrant.** (The reranker moved into Index v2, 2026-09-24.) Stated motivation is explicitly testing and portfolio ("a RAG on an RPi"), not throughput — at ~1.8 k chunks a numpy brute-force scan is already ~1 ms, so performance is not an argument. Real technical gains: payload filtering (privacy level, `superseded_by`, folder), the `kb_*` collections from README, native hybrid (dense + sparse) search, and a service n8n can reach. Open: **ChromaDB** — named in README as the Phase-2 store — has not been weighed against Qdrant yet; `kb_<folder>` collections vs. a single collection with a `folder` payload. Checked 2026-09-25: `qdrant/qdrant` 1.19.1 (arm64, 300 MB image) **runs on this Pi's 16 KB-page kernel** — the production index's 1,540 blocks (768-d) upserted in 1.5 s, top-10 identical to the numpy scan on 50 queries, median 3.1 ms per search over HTTP, payload filter on `folder` works, ~134 MB RSS. |
| ~~**Private golden set for eval**~~ | ~~Step 9~~ | **RESOLVED 2026-09-22.** The golden set paired real questions with the real files that answer them — together a description of brain/'s contents, in a public repo. It had been rewritten once to strip personal content, which left 6 of its 20 entries pointing at targets that no longer resolved, silently dragging every metric down and making the 2026-09-22 run incomparable with 2026-07-03's. Fix: the set lives in **brain/`_meta/eval/samwise-golden.jsonl`** (private by folder), resolved by `run_eval.py` via `$BRAIN_PATH` or a `SAMWISE_GOLDEN` override, with a synthetic `golden.example.jsonl` kept here purely to document the format. Note: earlier revisions of the set remain in this repo's git history — rewriting that history is a separate decision. |
