import json, re, sys

path = sys.argv[1] if len(sys.argv) > 1 else "samples/k25_journal.jsonl"
neg = sat = refuted = survived = 0
masks = set()
for line in open(path, encoding="utf-8"):
    line = line.strip()
    if not line:
        continue
    r = json.loads(line)
    kind = r["key"].split("/")[2].split(":")[0]
    v = r["node"]["verdict"]
    if kind == "neg":
        neg += 1
        refuted += (v == 0)
        survived += (v == 1)
    elif kind == "sat_run":
        sat += 1
    m = re.search(r"mask=(\w+)", r["node"].get("reason", ""))
    if m:
        masks.add(m.group(1))
print(f"entries={neg+sat+len([1 for l in open(path,encoding='utf-8') if 'batch' in l])} neg={neg} sat_runs={sat} distinct_masks={len(masks)} refuted={refuted} survived={survived}")
