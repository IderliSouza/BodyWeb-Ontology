"""Print actual SPARQL competency-question results for each SAMOD scenario.

Run from repository root:
    python scripts/show_results.py
    python scripts/show_results.py --scenario 2
"""
import argparse
import json
from pathlib import Path

from rdflib import Graph

ROOT = Path(__file__).resolve().parents[1]
EX = "https://example.org/warehouse/"


def short_name(value):
    """Format warehouse IRIs using the ex: prefix."""
    return "ex:" + value[len(EX):] if value.startswith(EX) else value


def display(scenario):
    dataset = Graph().parse(ROOT / "examples/warehouse.ttl", format="turtle")
    folder = ROOT / "samod" / f"scenario-{scenario:02d}"
    queries = sorted((folder / "queries").glob("*.rq"))
    print(f"\n=== SCENARIO {scenario} — {len(queries)} competency questions ===")
    for path in queries:
        result = json.loads(dataset.query(path.read_text(encoding="utf-8")).serialize(format="json"))
        expected_path = folder / "expected-results" / (path.stem + ".json")
        expected = json.loads(expected_path.read_text(encoding="utf-8"))
        variables = result["head"]["vars"]
        rows = result["results"]["bindings"]
        expected_rows = expected["results"]["bindings"]
        passed = (
            variables == expected["head"]["vars"]
            and sorted(json.dumps(r, sort_keys=True) for r in rows)
            == sorted(json.dumps(r, sort_keys=True) for r in expected_rows)
        )
        print(f"\n{path.stem.upper()} | {len(rows)} result(s) | {'PASS' if passed else 'MISMATCH'}")
        print(" | ".join(variables))
        print("-" * 60)
        if not rows:
            print("(no results)")
        for row in rows:
            print(" | ".join(short_name(row[v]["value"]) if v in row else "—" for v in variables))
        if not passed:
            print("WARNING: actual results differ from expected-results JSON.")


def main():
    parser = argparse.ArgumentParser(description="Show BodyWeb competency-question SPARQL results")
    parser.add_argument("--scenario", type=int, choices=[1, 2, 3],
                        help="Show only scenario 1, 2 or 3 (default: all)")
    args = parser.parse_args()
    for scenario in ([args.scenario] if args.scenario else [1, 2, 3]):
        display(scenario)


if __name__ == "__main__":
    main()
