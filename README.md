# Tutorial 5: Teach the agent your project

Practice repository for the Week 5 exercise of *AI Fluency and Agentic Methods for Engineers* (00560413, Technion).
Fork it, clone your fork to `~/Tutorial_5`, and follow the slides on the course tutorials page. Everything you do in
the exercise happens in this repository, and you push it to your fork.

## Start

```bash
cd ~/Tutorial_5
uv sync                                  # install the packages
uv run python bakeoff.py --download      # download the search model (about 70 MB, once)
uv run python check.py                   # your mission board
```

Run `uv run python check.py` whenever you want: it shows which missions are done.

## What is here

| Path | What it is for |
| --- | --- |
| `cooling.py`, `tests/` | The coffee cooling model from Tutorial 3, and its tests. |
| `docs/` | The team's notes. `docs/day-one.md` is what your teammate Dana told you on day one. |
| `templates/` | Starting points for `AGENTS.md`, `GLOSSARY.md` and the skill. Copy, then fill in. |
| `skill-prompts.md` | Mission 4: the 5 prompts that test your skill. |
| `corpus/`, `queries.yaml` | Mission 5: 35 short documents of Café Technion, and 10 test questions. |
| `my-queries.yaml` | Mission 5: your own questions. |
| `bakeoff.py` | Mission 5: grep vs. embeddings on the same questions. |
| `check.py` | The mission board. |

## Missions

1. **Get ready**: fork, clone, `uv sync`, and check that Copilot says `sandbox enabled`.
2. **The new teammate**: write `AGENTS.md`, so the agent works by the team's rules.
3. **One word, one meaning**: write `GLOSSARY.md`.
4. **A recipe that fires**: write a skill, test when it fires, fix it.
5. **Stump the searcher**: find a question only grep finds, and one only embeddings find.
6. **Save it**: the agent commits, you check, you push.

## Is this repository safe?

Yes. Nothing here sends anything off your machine. The search model runs on your laptop.
