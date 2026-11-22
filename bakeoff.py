"""Search bake-off: grep (same words) vs. embeddings (same meaning), on the same questions.

    uv run python bakeoff.py --download              # once: download the search model
    uv run python bakeoff.py                         # corpus/ + queries.yaml
    uv run python bakeoff.py --queries my-questions.yaml   # your own question file
    uv run python bakeoff.py --show 3                # what each searcher found for question 3
    uv run python bakeoff.py --grep-only             # no model needed

Your own documents (homework):
    uv run python bakeoff.py --corpus ~/my-project/docs --queries ~/my-project/docs/queries.yaml

A question file is a YAML list. "answer" is the file that holds the answer,
relative to the corpus folder:

    - q: E-417
      kind: exact
      answer: machine-errors.md

A hit = the FIRST file the searcher returns is the right one: the file the agent opens first.
"""
import argparse
import json
import pathlib
import re
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent
MODEL = "BAAI/bge-small-en-v1.5"
CACHE = HERE / ".models"
RESULTS = HERE / ".bakeoff"
TOP = 1      # a hit = the FIRST file the searcher returns is the right one
SHOW = 3     # --show prints the first 3

STOP = set("""a an the is are was were be been to of in on at for and or but with by from it its this that
these those i you we my your our me do does did can could should would will how what when where which who
why there here as if so not no than then into about up out over just very too also get got any some
""".split())


# ------------------------------------------------------------------ the two searchers
def words(text):
    """Lower-case words. Names like E-417, K_COOL or 12.27 stay one word."""
    return re.findall(r"[a-z0-9]+(?:[-_.][a-z0-9]+)*", text.lower())


def grep_search(question, docs, top=TOP):
    """grep: rank the files by how many of the question's words they contain."""
    q = set(words(question)) - STOP
    scored = []
    for name, text in docs.items():
        score = len(q & set(words(text)))
        if score > 0:
            scored.append((score, name))
    scored.sort(key=lambda s: (-s[0], s[1]))
    return [(name, score) for score, name in scored[:top]]


class Embeddings:
    """embeddings: rank the files by how close their meaning is to the question."""

    def __init__(self, docs):
        import numpy as np
        from fastembed import TextEmbedding

        self.np = np
        self.model = TextEmbedding(MODEL, cache_dir=str(CACHE))
        self.names = list(docs)
        self.vecs = self._norm(np.array(list(self.model.passage_embed(list(docs.values())))))

    def _norm(self, v):
        return v / self.np.linalg.norm(v, axis=-1, keepdims=True)

    def search(self, question, top=TOP):
        q = self._norm(self.np.array(list(self.model.query_embed([question])))[0])
        sims = self.vecs @ q
        order = sims.argsort()[::-1][:top]
        return [(self.names[i], float(sims[i])) for i in order]


# ------------------------------------------------------------------ helpers
def load_docs(folder):
    docs = {}
    for p in sorted(folder.rglob("*")):
        if p.suffix.lower() in (".md", ".txt") and p.is_file():
            docs[p.relative_to(folder).as_posix()] = p.read_text(encoding="utf-8", errors="replace")
    return docs


def load_questions(path):
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    out = []
    for i, item in enumerate(data, 1):
        if not isinstance(item, dict) or not item.get("q") or not item.get("answer"):
            sys.exit(f"{path}: question {i} needs a 'q' and an 'answer' line")
        out.append({"q": str(item["q"]), "kind": str(item.get("kind", "-")), "answer": str(item["answer"])})
    return out


def mark(hit):
    return "✅" if hit else "❌"


def first_line(text):
    for line in text.splitlines():
        line = line.strip("# ").strip()
        if line:
            return line[:60]
    return ""


def download():
    from fastembed import TextEmbedding

    print(f"Downloading {MODEL} (about 70 MB, once) ...")
    list(TextEmbedding(MODEL, cache_dir=str(CACHE)).embed(["hello"]))
    print(f"Model ready: {MODEL} (saved in .models/)")


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description="grep vs. embeddings on the same questions")
    ap.add_argument("--corpus", default=str(HERE / "corpus"), help="folder with .md / .txt files")
    ap.add_argument("--queries", default=str(HERE / "queries.yaml"), help="YAML list of questions")
    ap.add_argument("--show", type=int, metavar="N", help="show what each searcher found for question N")
    ap.add_argument("--grep-only", action="store_true", help="skip embeddings (no model needed)")
    ap.add_argument("--download", action="store_true", help="download the model, then stop")
    args = ap.parse_args()

    if args.download:
        download()
        return 0

    corpus, qpath = pathlib.Path(args.corpus).expanduser(), pathlib.Path(args.queries).expanduser()
    docs = load_docs(corpus)
    if not docs:
        sys.exit(f"No .md or .txt files in {corpus}")
    questions = load_questions(qpath)
    if not questions:
        sys.exit(f"No questions in {qpath} yet. Add some, then run again.")
    for q in questions:
        if q["answer"] not in docs:
            sys.exit(f"Answer file '{q['answer']}' is not in {corpus}/ (question: {q['q']})")

    emb = None if args.grep_only else Embeddings(docs)

    print(f"Corpus:    {corpus.name}/ · {len(docs)} files")
    print(f"Questions: {qpath.name} · {len(questions)}")
    print("Hit = the first file it returns is the right one.\n")

    if args.show:
        q = questions[args.show - 1]
        print(f"Question {args.show}: {q['q']}   (answer: {q['answer']})\n")
        searchers = [("grep", grep_search(q["q"], docs, SHOW), "words matched")]
        if emb:
            searchers.append(("embeddings", emb.search(q["q"], SHOW), "closeness"))
        for label, found, unit in searchers:
            print(f"{label}, first {SHOW}:")
            if not found:
                print("   (nothing: no file has these words)")
            for rank, (name, score) in enumerate(found, 1):
                star = "  ◀ the answer" if name == q["answer"] else ""
                s = f"{score}" if isinstance(score, int) else f"{score:.2f}"
                print(f"   {rank}. {name:<24} {unit}: {s:<5} {first_line(docs[name])}{star}")
            print()
        return 0

    rows, summary = [], {}
    w = max(len(q["q"]) for q in questions)
    w = min(max(w, 8), 44)
    print(f" #  {'kind':<11} {'question':<{w}}  grep   embeddings   who found it")
    for i, q in enumerate(questions, 1):
        g = any(n == q["answer"] for n, _ in grep_search(q["q"], docs))
        e = any(n == q["answer"] for n, _ in emb.search(q["q"])) if emb else None
        who = ("both" if g and e else "grep only" if g else "embeddings only" if e else "neither") if emb else ""
        rows.append({"q": q["q"], "kind": q["kind"], "grep": g, "embeddings": e, "who": who})
        k = summary.setdefault(q["kind"], [0, 0, 0])
        k[0] += 1
        k[1] += g
        k[2] += bool(e)
        e_txt = mark(e) if emb else "-"
        qtxt = q["q"] if len(q["q"]) <= w else q["q"][: w - 1] + "…"
        print(f"{i:>2}  {q['kind']:<11} {qtxt:<{w}}  {mark(g)}     {e_txt}           {who}")

    print(f"\n{'kind':<12} {'grep':<7} embeddings")
    tg = te = tn = 0
    for kind, (n, g, e) in summary.items():
        print(f"{kind:<12} {g}/{n:<5} {(f'{e}/{n}' if emb else '-')}")
        tn, tg, te = tn + n, tg + g, te + e
    print(f"{'total':<12} {tg}/{tn:<5} {(f'{te}/{tn}' if emb else '-')}")

    if emb:
        go = sum(r["who"] == "grep only" for r in rows)
        eo = sum(r["who"] == "embeddings only" for r in rows)
        print(f"\nOnly grep found it: {go}   ·   Only embeddings found it: {eo}")
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / f"{qpath.stem}.json").write_text(json.dumps({"corpus": str(corpus), "rows": rows}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
