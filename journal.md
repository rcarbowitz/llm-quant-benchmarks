# LLM Quant Benchmarks Journal

---
agent: Claude Opus 4.7
date: 2026-05-01
session_type: repo_setup
status: COMPLETE
---

## Session: LaTeX + SPOQ scaffolding

Imported the LaTeX build system and SPOQ skill suite from the pinpoint repo so this benchmarking project can produce versioned PDF reports and use the same epic/task workflow.

### Added
- `.claude/skills/`: `latex`, `lib`, `typography-{audit,composition,formatting,layout}`, `epic-planning`, `epic-validation`, `agent-execution`, `agent-validation`, `task-validation`, `team-execution`, `journal-tracker`, `skill-maker`, `bug-report`
- `documents/latex/`: shared `Makefile.template`, `README.md`, `scripts/`, `styles/`, `templates/`
- `documents/latex/projects/rtx5090-rust-llm-bench/`: full project copied over (V0.1.0 through V0.4.2 PDFs, src, document-spec.yml, Makefile). Current version per `.version` is 0.4.3.
- `spoq/`: empty `epics/{active,backlog,complete,archive}` and `maps/{active,backlog,complete}` skeletons, fresh `ROADMAP.yml`, plus `epics/README.md` from pinpoint.

### Verified
- `make status` inside `documents/latex/projects/rtx5090-rust-llm-bench` resolves the include path to `Makefile.template` and reports correct state.

### Not Imported
- Pinpoint-specific skills: `db-tunnel`, `gamification-audit`, `jira`, `site-audit`.
- Other LaTeX projects under `documents/latex/projects/`.
- Pinpoint's existing epics, maps, and historical journal entries.
- `.claude/settings.json` (pinpoint-specific permissions/hooks).

### Open Items
- No full `make quick` build attempted — LaTeX toolchain not verified on this machine.
- No CLAUDE.md authored for this repo yet; consider running `/init` if project-specific guidance is wanted.

---
agent: Claude Opus 4.7
date: 2026-05-01
session_type: reorg
status: COMPLETE
---

## Session: bench harnesses moved out of `results/` and `scripts/`

Each non-fin/paper benchmark now has its own `benches/<name>/` folder with the
harness scripts plus a README. Result logs continue to land in `results/`.

### Moved (git rename, history preserved)
- `results/run_ppl.sh`, `results/run_kld.sh` → `benches/perplexity-kld/`
- `results/run_hellaswag.sh`, `results/hs_gen_grade.py`,
  `results/test_hs_gen_grade.py` → `benches/hellaswag/`
- `results/polyglot_run.py` and the Exercism corpora
  (`results/polyglot/{cpp,go,java,javascript,python,rust}/`) →
  `benches/polyglot/`. Old `results/polyglot/README.md` → `benches/polyglot/CORPUS.md`.
- `results/run_cross_family.sh` → `benches/cross-family/`.

### Patched
- All four shell scripts: `ROOT=…/..` → `…/../..` to account for the extra
  directory level.
- `benches/cross-family/run_cross_family.sh`: `POLY` path now
  `benches/polyglot/polyglot_run.py`; `--bench-dir` arg now `benches/polyglot`.
- `benches/polyglot/polyglot_run.py`: default `--bench-dir` flipped to
  `benches/polyglot`.
- `README.md`: layout block + quick-start commands point at `benches/<name>/`.
- `scripts/fetch_datasets.sh`: comment paths updated.

### Added
- `README.md` per new bench dir (perplexity-kld, hellaswag, polyglot,
  cross-family) covering inputs, outputs, and usage.

### Verified
- `bash -n` on every moved shell script passes.
- `ast.parse` on every moved Python script passes.
- `git status` reports moves as renames (no content drift).

### Not Touched
- `results/cross-family/` and `results/speed/` output trees — unchanged.
- `results/RESULTS.md`, raw `*.log` and `*.json` artifacts — unchanged.
- `docs/journal.md` historical references to `bench-results/…` paths kept
  as-is; that file is an archival narrative, not a live index.

Confidence: 0.92. Scripts parse and rename cleanly, but no full bench was
re-run end-to-end on this machine; a regression in path handling that only
shows up at runtime is possible.
