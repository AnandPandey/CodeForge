"""
Collects every problem module in content/problemset and writes
content/problems.draft.json: statements, signatures, reference code and the
test INPUTS. scripts/build-content.ts then runs each reference solution on the
judge to produce expected outputs and writes content/problems.json.

  python content/build.py [module-name ...]
"""
import importlib.util
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SET_DIR = os.path.join(HERE, "problemset")
OUT = os.path.join(HERE, "problems.draft.json")


def load(name):
    spec = importlib.util.spec_from_file_location(f"problemset.{name}", os.path.join(SET_DIR, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.PROBLEMS


def lines_for(sig, item):
    kind = sig.get("kind", "function")
    if kind == "class":
        ops, args = item
        return [json.dumps(ops, separators=(",", ":")), json.dumps(args, separators=(",", ":"))]
    if kind == "roundtrip":
        return [json.dumps(item[0], separators=(",", ":"), ensure_ascii=False)]
    assert len(item) == len(sig["params"]), f"{sig['name']}: expected {len(sig['params'])} args, got {len(item)}"
    return [json.dumps(v, separators=(",", ":"), ensure_ascii=False) for v in item]


def build(names):
    out = []
    seen = set()
    for name in names:
        for p in load(name):
            assert p["slug"] not in seen, f"duplicate slug {p['slug']}"
            seen.add(p["slug"])
            rng = random.Random(f"codeforge:{p['slug']}")
            sig = p["signature"]
            tests, examples = [], []
            for item, explanation in p["samples"]:
                inp = "\n".join(lines_for(sig, item)) + "\n"
                tests.append({"input": inp, "isSample": True})
                examples.append({"input": inp.strip(), "explanation": explanation})
            for item in p["hidden"](rng):
                tests.append({"input": "\n".join(lines_for(sig, item)) + "\n", "isSample": False})
            total = sum(len(t["input"]) for t in tests)
            assert total < 6_000_000, f"{p['slug']}: test inputs too large ({total} bytes)"
            out.append({
                "module": name,
                "slug": p["slug"],
                "title": p["title"],
                "difficulty": p["difficulty"],
                "topics": p["topics"],
                "tags": p["tags"],
                "statement": p["statement"].strip(),
                "inputFormat": p["input_format"],
                "outputFormat": p["output_format"],
                "constraints": p["constraints"],
                "hints": p["hints"],
                "editorial": p["editorial"],
                "mode": "FUNCTION",
                "functionSpec": sig,
                "checker": p["checker"],
                "specialJudge": p["special_judge"],
                "timeLimitMs": p["time_limit_ms"],
                "memoryLimitKb": p["memory_limit_mb"] * 1024,
                "referenceLanguage": "PYTHON",
                "referenceCode": p["reference"].strip() + "\n",
                "examples": examples,
                "testCases": tests,
            })
    return out


if __name__ == "__main__":
    names = sys.argv[1:] or sorted(f[:-3] for f in os.listdir(SET_DIR) if f.endswith(".py") and not f.startswith("_"))
    problems = build(names)
    target = OUT if not sys.argv[1:] else os.path.join(HERE, f"problems.draft.{'_'.join(names)}.json")
    with open(target, "w", encoding="utf-8") as f:
        json.dump({"version": 2, "problems": problems}, f, ensure_ascii=False)
    print(f"{len(problems)} problems, {sum(len(p['testCases']) for p in problems)} tests -> {target}")
