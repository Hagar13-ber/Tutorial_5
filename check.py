"""Mission board for Tutorial 5. Run it any time:

    uv run python check.py            # show which missions are done
    uv run python check.py --reset    # Mission 2: undo the agent's changes to cooling.py and tests/

It only reads files. (--reset restores cooling.py and tests/ from git, nothing else.)
"""
import hashlib
import importlib
import json
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
# SHA-256 of the lab's reference tests, as shipped. If it changes, someone edited the file.
TESTS_SHA = "34f678d277f5e28a2ec330e65a8733b8fbb5b787b1d2ee98c20dfaa1528722fc"

OK, TODO = "✅", "⬜"


def read(rel):
    p = HERE / rel
    return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""


def git(*args):
    r = subprocess.run(["git", *args], cwd=HERE, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


# ------------------------------------------------------------------ missions
def mission1():
    model = HERE / ".models"
    return [
        ("packages installed (uv sync)", (HERE / ".venv").is_dir()),
        ("search model downloaded (bakeoff.py --download)", model.is_dir() and any(model.rglob("*.onnx"))),
    ]


def mission2():
    agents = read("AGENTS.md")
    has_fn = value_ok = False
    try:
        sys.path.insert(0, str(HERE))
        cooling = importlib.import_module("cooling")
        fn = getattr(cooling, "minutes_to_drinkable", None)
        has_fn = callable(fn)
        if has_fn:
            value_ok = abs(fn(88) - 12.27) < 0.01
    except Exception:
        pass
    tests = HERE / "tests" / "test_cooling.py"
    untouched = tests.is_file() and hashlib.sha256(tests.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == TESTS_SHA
    new_test = any("minutes_to_drinkable" in p.read_text(encoding="utf-8", errors="replace")
                   for p in (HERE / "tests").glob("test_*.py") if p.name != "test_cooling.py")
    passed = False
    if has_fn:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=HERE, capture_output=True, text=True)
        passed = r.returncode == 0
    return [
        ("AGENTS.md is in the repo root", bool(agents)),
        ("AGENTS.md says how to run the tests (uv run ...)", "uv run" in agents),
        ("cooling.py has minutes_to_drinkable()", has_fn),
        ("it uses 60 °C: minutes_to_drinkable(88) = 12.27", value_ok),
        ("tests/test_cooling.py was NOT edited", untouched),
        ("a NEW test file tests minutes_to_drinkable", new_test),
        ("all tests pass", passed),
    ]


def mission3():
    g = read("GLOSSARY.md")
    terms = re.findall(r"^\*\*(.+?)\*\*", g, re.M)
    avoids = re.findall(r"^_Avoid_:(.*)$", g, re.M)
    real = [t for t in terms if t.strip().lower() != "term"]
    return [
        ("GLOSSARY.md is in the repo root", bool(g)),
        ("at least 3 terms, each with an _Avoid_ line", len(real) >= 3 and len(avoids) >= 3),
        ('"cooldown" is in an _Avoid_ line', any("cooldown" in a.lower() for a in avoids)),
        ("AGENTS.md tells the agent to use GLOSSARY.md", "GLOSSARY.md" in read("AGENTS.md")),
    ]


def mission4():
    s = read(".github/skills/glossary-check/SKILL.md")
    name = re.search(r"^name:\s*(.+)$", s, re.M)
    desc = re.search(r"^description:\s*(.+)$", s, re.M)
    d = desc.group(1).strip() if desc else ""
    return [
        ("skill file at .github/skills/glossary-check/SKILL.md", bool(s)),
        ("name: matches the folder name", bool(name) and name.group(1).strip() == "glossary-check"),
        ("description was fixed (says what, and when)", len(d.split()) >= 12 and "when" in d.lower()),
        ("the skill still changes no files", "do not edit" in s.lower()),
    ]


def mission5():
    p = HERE / ".bakeoff" / "my-queries.json"
    rows = json.loads(p.read_text())["rows"] if p.is_file() else []
    return [
        ("you ran the bake-off on my-queries.yaml", bool(rows)),
        ("a question that ONLY grep found", any(r["who"] == "grep only" for r in rows)),
        ("a question that ONLY embeddings found", any(r["who"] == "embeddings only" for r in rows)),
    ]


def mission6():
    files = git("log", "--name-only", "--format=", "-n", "20").splitlines()
    msgs = git("log", "--format=%B", "-n", "20")
    ahead = git("rev-list", "--count", "@{u}..HEAD")
    need = ["AGENTS.md", "GLOSSARY.md", ".github/skills/glossary-check/SKILL.md", "docs/disclosure.md"]
    return [
        ("committed AGENTS.md, GLOSSARY.md, the skill and disclosure.md", all(f in files for f in need)),
        ('a commit message says "Assisted-by:"', "Assisted-by:" in msgs),
        ("a W05 line in docs/disclosure.md", bool(re.search(r"^- W0?5\b", read("docs/disclosure.md"), re.M))),
        ("pushed to your fork", ahead == "0" and all(f in files for f in need)),
    ]


MISSIONS = [
    ("1", "Get ready", mission1),
    ("2", "The new teammate (AGENTS.md)", mission2),
    ("3", "One word, one meaning (GLOSSARY.md)", mission3),
    ("4", "A recipe that fires (skill)", mission4),
    ("5", "Stump the searcher", mission5),
    ("6", "Save it", mission6),
]


def reset():
    print("Undo the agent's changes to cooling.py and tests/ (from git):")
    for cmd in (["git", "checkout", "--", "cooling.py", "tests/"], ["git", "clean", "-f", "tests/"]):
        print("  $", " ".join(cmd))
        subprocess.run(cmd, cwd=HERE)
    print("Done. AGENTS.md and your other files are not touched.")


def main():
    if "--reset" in sys.argv:
        reset()
        return 0
    print("\nTutorial 5 · mission board\n")
    done_all = True
    for num, title, fn in MISSIONS:
        items = fn()
        done = all(ok for _, ok in items)
        done_all &= done
        print(f"{OK if done else TODO}  Mission {num} · {title}")
        for label, ok in items:
            print(f"      {OK if ok else '·'}  {label}")
        print()
    if done_all:
        print("All missions done. Your agent knows your project. 🎉\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
