import json
from collections import Counter

with open("data/eval_english_nested_exceptions.jsonl") as f:
    cases = [json.loads(l) for l in f if l.strip()]

print(f"Total cases: {len(cases)}")
print(f"Verdicts: {Counter(c['gold_verdict'] for c in cases)}")
print(f"Depths: {Counter(c['exception_depth'] for c in cases if c['exception_depth'])}")
print(f"Anchors: {Counter(c['anchor'] for c in cases)}")
print(f"Kinds: {Counter(c['kind'] for c in cases)}")

req = {"id", "anchor", "exception_depth", "question", "facts", "gold_verdict", "kind", "pair_id", "note"}
for c in cases:
    assert req.issubset(c.keys()), f"Missing fields in {c['id']}: {req - c.keys()}"
print("All cases have required fields")

verdicts = {"Concluded", "Refuted", "Insufficient Basis", "Quarantined/Out-of-Scope"}
assert all(c["gold_verdict"] in verdicts for c in cases), "Invalid verdict"
print("All verdicts valid")

# Check depth range
depths = [c["exception_depth"] for c in cases if c["exception_depth"] is not None]
assert all(1 <= d <= 3 for d in depths), "Depth out of range"
print("All depths in range 1-3")

# Check counterfactual pairs
pairs = {}
for c in cases:
    if c["pair_id"]:
        pairs.setdefault(c["pair_id"], []).append(c)
for pid, members in pairs.items():
    assert len(members) == 2, f"Pair {pid} has {len(members)} members"
    assert members[0]["gold_verdict"] != members[1]["gold_verdict"], f"Pair {pid} verdicts same"
print(f"Counterfactual pairs: {len(pairs)}, all consistent")
print("ALL CHECKS PASSED")
