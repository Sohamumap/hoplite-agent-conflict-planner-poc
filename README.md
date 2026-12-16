# Conflict-aware planner for parallel coding agents

**An independent proof of concept for Hoplite, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Hoplite. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Hoplite runs coding agents in isolated cloud sandboxes, with an orchestrator that can split a large job across many agents working in parallel and open pull requests, including automatic PR fixes.

## The problem I think you face

Running agents in parallel is only faster if their pull requests merge. When two agents in separate sandboxes both edit the same file, add a database migration with the same number, or regenerate the lockfile, the second PR conflicts and someone has to untangle it by hand. The more agents an orchestrator fans out, the more of these collisions it creates.

## What this proof of concept does

- Takes the planned file footprint of each task (globs allowed) and builds a conflict graph between tasks.
- Treats known hot spots such as lockfiles and migrations as conflicts even when the exact file names differ.
- Schedules tasks into waves with greedy graph colouring, most-constrained first, so no two tasks in a wave touch the same file.
- Explains every predicted conflict with the file names, and respects a cap on how many sandboxes run at once.

## How it works

```mermaid
flowchart TD
    A[Big job: list of tasks] --> B[Quick planning pass: files each task will touch]
    B --> C[Expand globs against the repo tree]
    C --> D{Pairs share a file or a hot spot like lockfile / migrations?}
    D -->|yes| E[Add edge to conflict graph with reason]
    D -->|no| F[No edge]
    E & F --> G[Greedy colouring, most-constrained task first]
    G --> H[Wave 1: run in parallel sandboxes]
    H --> I[Merge PRs]
    I --> J[Wave 2 on the updated main]
    J --> K[... until all tasks merged]
```

## Architecture

```mermaid
flowchart LR
    ORCH[Orchestrator] --> PL[planner.waves]
    PL --> CG[conflicts: graph + reasons]
    PL --> W[Waves]
    W --> S1[Sandbox agent 1]
    W --> S2[Sandbox agent 2]
    W --> S3[Sandbox agent n]
    S1 & S2 & S3 --> PR[Pull requests]
    PR --> MAIN[main]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (5 passed)
```

## Demo output

```text
Predicted conflicts if all 7 agents ran at once:
  add-2fa x user-avatars: db/migrations/*, db/migrations/001.sql, db/migrations/002.sql
  audit-log x rate-limit: api/routes.py
  audit-log x user-avatars: api/models.py
  dark-mode x upgrade-react: web/src/App.tsx
  dark-mode x user-avatars: web/src/Settings.tsx

Safe plan:
  Wave 1: docs-refresh, rate-limit, upgrade-react, user-avatars
  Wave 2: add-2fa, audit-log, dark-mode

7 tasks in 2 waves, 0 predicted merge conflicts inside a wave
```

## What's in the repo

| File | What it does |
|---|---|
| `planner.py` | Conflict graph and wave scheduling |
| `data/job.json` | A made-up seven-task job on a small repo |
| `demo.py` | Prints predicted conflicts and the safe plan |
| `tests/` | Tests for splitting, globs, hot files and the parallel cap |

## What I inferred, and the limits

I inferred this from Hoplite's public description of orchestrators that split jobs across sandboxed agents. I don't know how your orchestrator plans today. The file footprints here are given up front; in practice they would come from a cheap planning call, and the planner would re-run after each wave merges.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
