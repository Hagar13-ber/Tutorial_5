# Tutorial 5: Teach the agent your project

Practice repository for the Week 5 exercise of *AI Fluency and Agentic Methods for Engineers* (00560413, Technion).
Fork it, clone your fork to `~/Tutorial_5`, and follow the slides on the course tutorials page. Everything you do in
the exercise happens in this repository.

## Start

```bash
cd ~/Tutorial_5
uv sync                                  # install the packages
uv run python bakeoff.py --download      # download the search model (about 70 MB, once)
```


## What is here

| Path | What it is for |
| --- | --- |
| `shipping.py`, `tests/` | The web shop's parcel-shipping model, and its tests. |
| `docs/` | The team's notes. `docs/day-one.md` is what your teammate Dana told you on day one. |
| `templates/` | Starting points for `AGENTS.md` and `GLOSSARY.md`. Copy, then fill in. |
| `corpus/`, `queries.yaml` | Mission 4: 35 short documents of Café Technion, and 10 test questions. |
| `bakeoff.py` | Mission 4: grep vs. embeddings on the same questions. |

## Missions

1. **Get ready**: fork, clone, `uv sync`, and check that Copilot says `sandbox enabled`.
2. **The new teammate**: write `AGENTS.md`, so the agent works by the team's rules.
3. **One word, one meaning**: write `GLOSSARY.md`.
4. **Two ways to search**: run the bake-off, and see when grep wins and when embeddings win.
5. **Save it**: the agent commits, you check the commit.

## Is this repository safe?

Yes. Nothing here sends anything off your machine. The search model runs on your laptop.
