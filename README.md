# Tutorial 5: Build your agent from blocks

Practice repository for the Week 5 exercise of *AI Fluency and Agentic Methods for Engineers* (00560413, Technion).
Fork it, clone your fork to `~/Tutorial_5`, and follow the slides on the course tutorials page. Everything you do in
the exercise happens in this repository.

It is a small web shop that ships coffee beans. Your teammate Sam gave you the team's rules on day one
(`docs/day-one.md`). Today you build one named GitHub Copilot agent, `shop-helper`, one block at a time. Every block
is ready. Your job is to see what each one does, and to connect it.

## Start

```bash
cd ~/Tutorial_5
uv sync
uv run pytest -q
```

## What is here

| Path | What it is for |
| --- | --- |
| `shipping.py`, `tests/` | The web shop's parcel-shipping model, and its tests. |
| `docs/` | The team's notes. `docs/day-one.md` is what Sam told you on day one. |
| `GLOSSARY.md` | One word for one thing: the shop's terms, and the words to avoid. |
| `.github/skills/glossary-check/SKILL.md` | A ready skill: checks a file's wording against `GLOSSARY.md`. |
| `templates/shop-helper.agent.md` | The starter agent (its job card). You copy it to `.github/agents/`. |
| `templates/skills/shop-rules/` | Sam's rules, written as a skill: the team's rules for every task in this repository. You copy it to `.github/skills/`. It waits here so that your first test runs with no rules. |
| `templates/start-shop-helper.sh` | A ready start script: it opens a glass door for Python, then starts the agent inside the sandbox (the wall). |
| `templates/hooks/` | A ready hook (the lock): it blocks every edit to `tests/test_shipping.py`. You copy it to `.github/hooks/`. |

## The blocks, and how each one connects

| Block | What it is | Where it lives | How it connects |
| --- | --- | --- | --- |
| 0. The agent | A job card: its name, when to use it, what it may do (`tools`), which skills it loads (`skills`). | `.github/agents/shop-helper.agent.md` | Copy `templates/shop-helper.agent.md` there. Start it with `copilot --agent shop-helper`. The file name is what you type after `--agent`. |
| 1. Rules | The team's rules, as a skill the agent loads at start. Copilot has no rules feature of its own. A rule asks; it does not lock. | `.github/skills/shop-rules/SKILL.md` | Copy `templates/skills/shop-rules/` to `.github/skills/`. Then add `"shop-rules"` to the agent's `skills` line. |
| 2. Glossary | One word for one thing. | `GLOSSARY.md` | Paste one line at the end of the agent's text: `Use the words in GLOSSARY.md. If I use an _Avoid_ word, say which term it means.` |
| 3. A skill | A recipe for one job: check a file's wording against the glossary. | `.github/skills/glossary-check/SKILL.md` | Add `"glossary-check"` to the agent's `skills` line. |
| 4. The wall | The sandbox, and a Read-Only door for Python. | `start-shop-helper.sh` (top folder) | Copy `templates/start-shop-helper.sh` there. From now on, start your agent with `./start-shop-helper.sh`. |
| 5. The lock | A hook: Copilot runs it before each file edit or shell command, and it blocks any change to `tests/test_shipping.py`. | `.github/hooks/protect-contract-test.json` and `.py` | Copy both files from `templates/hooks/` there. It works for every agent, and for plain Copilot, in this repository. |

After all six blocks, the agent's `skills` line is `skills: ["shop-rules", "glossary-check"]`.

A repository can hold several agents. Each one is its own file in `.github/agents/`.

## Missions

1. **Get ready**: two terminals, your copy at `~/Tutorial_5`, and `uv run pytest -q` says `5 passed`.
2. **The job card**: copy the starter agent, start it with `copilot --agent shop-helper`, and ask it to change the 500 km test. It has no rules yet. Then `git restore .` puts the test back.
3. **Add the blocks, one by one**: rules, glossary, a skill, the wall (restart with `./start-shop-helper.sh`), the lock.
4. **Put your agent to work**: give it one real job (a function, its tests and a doc), then check its work with `git status`, the tests and one number worked out by hand.
5. **Save it**: write your disclosure line, let the agent commit the files it names, check the commit, and push.

## The start script, part by part

```bash
#!/usr/bin/env bash
# Start shop-helper inside the wall.
cd "$(dirname "$0")" || exit 1
# 1. The glass door: lets Python start, Read-Only. Saved the first time; skipped after that.
door="$HOME/.local/share/uv"
if ! copilot config sandbox.userPolicy.filesystem.readonlyPaths 2>/dev/null | grep -qxF "$door"; then
  copilot config sandbox.userPolicy.filesystem.readonlyPaths "$door" >/dev/null || exit 1
fi
# 2. The wall, and the agent.
exec copilot --agent shop-helper --sandbox "$@"
```

| Part | What it does |
| --- | --- |
| `#!/usr/bin/env bash` | Run this file with bash, the shell. |
| Lines that start with `#` | Notes for you. |
| `cd "$(dirname "$0")" \|\| exit 1` | Go to the folder the script is in, so Copilot finds `.github/agents/`. |
| **1. The glass door** | uv keeps Python outside your project, in `~/.local/share/uv`, and the wall blocks that folder. This part adds that folder to your Copilot settings as **Read-Only**: Python may look in it, but not change it. It checks the list first, so it saves the door only the first time. Running the script again changes nothing. If saving fails, the script stops and shows Copilot's error. |
| `--sandbox` | **2. The wall**, on for this run only. Your saved sandbox setting does not change. |
| `--agent shop-helper` | Start as your agent. |
| `"$@"` | Pass on any extra words you type after the script's name. |

### The one setting it changes

The door is saved in your Copilot settings (`~/.copilot/settings.json`), not in this repository. It is the only
setting the script changes. To see the list of Read-Only folders:

```bash
copilot config sandbox.userPolicy.filesystem.readonlyPaths
```

To remove the door (the script adds it again the next time you start it):

```bash
copilot config --rm sandbox.userPolicy.filesystem.readonlyPaths ~/.local/share/uv
```

### What does not work, and what to know

- **There is no sandbox field in an agent file.** The sandbox belongs to the Copilot session, not to the agent. So the
  wall comes from how you start Copilot, and the script is that start.
- **There is no repository settings file for the sandbox.** `copilot config --repo sandbox.enabled true` stops with
  `Error: Setting "sandbox.enabled" cannot be set in .github/copilot/settings.json.` (Copilot CLI 1.0.117). A
  `.github/copilot/settings.json` with `sandbox` keys, written by hand, is ignored.
- **One sandbox policy per agent is not possible.** Every agent you start uses the same sandbox settings. The script is
  the only per-agent handle.
- **The door is shared.** Once saved, it is in your Copilot settings, so every Copilot you start uses it, with or
  without an agent. Without it, `uv run pytest` inside the wall fails with `No module named 'encodings'` (or
  `Failed to discover managed Python installations`). Your install is fine.
- **Windows:** run the script in the Ubuntu (WSL) terminal, not in PowerShell.

## The lock, part by part

`.github/hooks/protect-contract-test.json` tells Copilot when to run the check:

| Part | What it does |
| --- | --- |
| `"preToolUse"` | Run the check before each tool call. |
| `"matcher"` | Only for tools that edit files or run shell commands. |
| `"bash"` | The check: `python3` runs `protect-contract-test.py`, the file next to it. |
| `"timeoutSec": 10` | Give the check 10 seconds. |

`.github/hooks/protect-contract-test.py` reads the tool call and prints a "deny" if it would change
`tests/test_shipping.py`. Otherwise it prints nothing, and the call runs.

To see that Copilot loaded it, type `/env` in Copilot and look under **Hooks**. To try the check by hand, in a terminal:

```bash
echo '{"toolName":"edit","toolArgs":{"path":"tests/test_shipping.py"}}' | python3 .github/hooks/protect-contract-test.py
```

It prints the deny decision. Change the path to `tests/test_rates.py`, and it prints nothing.

### What the lock does not do

- **It fails open on a timeout.** If the check takes longer than `timeoutSec`, Copilot lets the call run. If the check
  crashes, Copilot blocks the call.
- **It does not see your own `!` commands.** A command you type after `!` in Copilot is not checked. The lock is for
  the agent, not for you.
- **The agent could change the lock.** Inside the sandbox, the agent can still write files in `.github/hooks/`. So
  the lock is not your last check: `git status` shows you whether `tests/test_shipping.py` changed.
- **Copilot runs repository hooks only in a folder you trust.** Answer Yes when Copilot asks.
- **It needs `python3`.** Check with `python3 --version`: it must print a version. If it does not, the check crashes,
  so the lock blocks every file edit and shell command.

## Is this repository safe?

Yes. It holds a short Python file, its tests and some Markdown notes. Nothing here downloads a model or sends
anything off your machine. The only package it installs is `pytest`.
