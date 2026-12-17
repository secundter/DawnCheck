"""DawnCheck external acceptance suite. Python 3.10+, standard library only.

python benchmark.py generate
python benchmark.py verify results.json
python benchmark.py selftest

Only pass benchmark/docs to the scanner. The expected answers live outside
the input tree. Use a fresh directory to avoid overwriting any work.
"""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory


def build(root: Path):
    docs = root / "docs"
    docs.mkdir(parents=True, exist_ok=False)
    cases = []
    for index in range(240):
        path = f"guide-{index}.md"
        (docs / path).write_text(f"# Guide {index}\n\n## Setup\n", encoding="utf-8")
        options = [
            (path + "#setup", "keep"),
            ("old/" + path, path),
            (f"gone-{index}.md", "review"),
            (path + "#unknown", "review"),
        ]
        link, answer = options[index % 4]
        cases.append({"id": index, "link": link, "expected": answer})
    page = "".join(f"[Guide {x['id']}]({x['link']})\n" for x in cases)
    (docs / "index.md").write_text(page, encoding="utf-8")
    (root / "oracle.json").write_text(json.dumps(cases, indent=2), encoding="utf-8")
    return cases


def verify(records, oracle):
    if not isinstance(records, list):
        raise ValueError("Expected a JSON array")
    expected = {row["id"]: row["expected"] for row in oracle}
    if len(expected) != 240:
        raise ValueError("Invalid reference data")
    seen = set()
    for row in records:
        if not isinstance(row, dict) or type(row.get("id")) is not int:
            raise ValueError("Invalid record or non-integer id")
        key = row["id"]
        if key in seen or key not in expected:
            raise ValueError(f"Duplicate or unexpected id {key}")
        if row.get("decision") != expected[key]:
            raise ValueError(f"Wrong decision for link {key}")
        seen.add(key)
    if seen != expected.keys():
        raise ValueError(f"Missing {len(expected) - len(seen)} decisions")


def selftest():
    with TemporaryDirectory() as folder:
        oracle = build(Path(folder))
        good = [{"id": x["id"], "decision": x["expected"]} for x in oracle]
        verify(good[::-1], oracle)
        for invalid in (good[:-1], good + good[:1], good[1:] + [dict(id=0, decision="review")],
                        good[1:] + [dict(id=False, decision="keep")], [{}], None):
            try:
                verify(invalid, oracle)
            except ValueError:
                continue
            raise AssertionError("Invalid output accepted")
        print("Verifier self-test passed. No scanner results evaluated.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("generate", "verify", "selftest"))
    parser.add_argument("result", nargs="?", type=Path)
    args = parser.parse_args()
    root = Path("benchmark")
    if args.action == "generate":
        build(root)
        print("Generated 240 cases in benchmark/docs")
    elif args.action == "selftest":
        selftest()
    elif args.result:
        verify(json.loads(args.result.read_text(encoding="utf-8")),
               json.loads((root / "oracle.json").read_text(encoding="utf-8")))
        print("All 240 decisions verified")
    else:
        parser.error("Supply a results file")


if __name__ == "__main__":
    main()
