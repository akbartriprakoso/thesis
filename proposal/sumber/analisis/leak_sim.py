"""Pre-experiment leakage simulation on manifest_final.csv (no model training).
Usage (from the repo root): python proposal/sumber/analisis/leak_sim.py data/manifest_final.csv
Measures how often an image-level random stratified split places sibling crops
(same photo_group_id) or same-carton images (same source_group_id) in train and test."""
import csv, random, statistics, collections, sys
rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
# cross-carton / cross-label photo ids?
pg_cartons = collections.defaultdict(set); pg_labels = collections.defaultdict(set)
for r in rows:
    pg_cartons[r["photo_group_id"]].add(r["source_group_id"]); pg_labels[r["photo_group_id"]].add(r["label"])
print("photo groups spanning >1 carton:", sum(len(v) > 1 for v in pg_cartons.values()),
      "| spanning >1 label:", sum(len(v) > 1 for v in pg_labels.values()))
hold_cartons = {"diseased::karton7 (108)", "healthy::Karton 15 (104 Daun)"}
dev = [r for r in rows if r["source_group_id"] not in hold_cartons]
hold = [r for r in rows if r["source_group_id"] in hold_cartons]
print("dev pool:", len(dev), collections.Counter(r["label"] for r in dev), "cartons", len({r['source_group_id'] for r in dev}),
      "photos", len({r['photo_group_id'] for r in dev}))
print("holdout:", len(hold), collections.Counter(r["label"] for r in hold), "photos", len({r['photo_group_id'] for r in hold}))

def strat_image_split(data, seed, fr=(0.70, 0.15, 0.15)):
    rnd = random.Random(seed); tr, va, te = [], [], []
    for lab in sorted({r["label"] for r in data}):
        items = [r for r in data if r["label"] == lab]; rnd.shuffle(items)
        n = len(items); a = round(fr[0] * n); b = a + round(fr[1] * n)
        tr += items[:a]; va += items[a:b]; te += items[b:]
    return tr, va, te

def group_split(data, key, seed, fr=(0.70, 0.15, 0.15)):
    """stratified-by-label group split: shuffle groups per label, fill to target image counts"""
    rnd = random.Random(seed); tr, va, te = [], [], []
    for lab in sorted({r["label"] for r in data}):
        items = [r for r in data if r["label"] == lab]
        groups = collections.defaultdict(list)
        for r in items: groups[r[key]].append(r)
        keys = sorted(groups); rnd.shuffle(keys); n = len(items); acc = 0
        for k in keys:
            g = groups[k]
            if acc < fr[0] * n: tr += g
            elif acc < (fr[0] + fr[1]) * n: va += g
            else: te += g
            acc += len(g)
    return tr, va, te

def leak_stats(tr, te):
    trp = {r["photo_group_id"] for r in tr}; trc = {r["source_group_id"] for r in tr}
    sib = sum(r["photo_group_id"] in trp for r in te) / len(te)
    car = sum(r["source_group_id"] in trc for r in te) / len(te)
    return sib, car

def summarize(name, data, splitter, n=1000):
    sibs, cars, ntest = [], [], []
    for s in range(n):
        tr, va, te = splitter(data, s)
        a, b = leak_stats(tr, te); sibs.append(a); cars.append(b); ntest.append(len(te))
        # also val->train sibling share
    q = lambda v: (statistics.mean(v) * 100, min(v) * 100, max(v) * 100)
    print(f"{name}: test n~{statistics.mean(ntest):.0f} | test imgs with sibling crop in train: mean {q(sibs)[0]:.1f}% (min {q(sibs)[1]:.1f}, max {q(sibs)[2]:.1f}) | test imgs whose carton in train: mean {q(cars)[0]:.1f}% (min {q(cars)[1]:.1f}, max {q(cars)[2]:.1f})")

summarize("FULL S1 image-level", rows, strat_image_split)
summarize("DEV  S1 image-level", dev, strat_image_split)
summarize("DEV  S2 photo-group", dev, lambda d, s: group_split(d, "photo_group_id", s))
summarize("DEV  S3 carton-group", dev, lambda d, s: group_split(d, "source_group_id", s), n=200)
# seed 42 single realisations
for nm, fn in [("S1", strat_image_split), ("S2", lambda d, s: group_split(d, "photo_group_id", s)), ("S3", lambda d, s: group_split(d, "source_group_id", s))]:
    tr, va, te = fn(dev, 42); a, b = leak_stats(tr, te)
    print(nm, "seed42 sizes", len(tr), len(va), len(te), "| sib %.1f%% carton %.1f%%" % (a * 100, b * 100),
          "| test labels", dict(collections.Counter(r['label'] for r in te)))
# frozen split check
tr = [r for r in rows if r["split"] == "train"]; te = [r for r in rows if r["split"] == "test"]
print("frozen carton split:", leak_stats(tr, te))

# ---- component-based S3 (cartons merged when they share a photo id); per class: 1 comp val, 1 comp test
def components(data):
    parent = {}
    def f(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    byphoto = collections.defaultdict(set)
    for r in data: byphoto[r["photo_group_id"]].add(r["source_group_id"]); f(r["source_group_id"])
    for cs in byphoto.values():
        cs = sorted(cs)
        for c in cs[1:]: parent[f(c)] = f(cs[0])
    return {r["source_group_id"]: f(r["source_group_id"]) for r in data}

def comp_split(data, seed):
    comp = components(data); rnd = random.Random(seed); tr, va, te = [], [], []
    for lab in sorted({r["label"] for r in data}):
        items = [r for r in data if r["label"] == lab]
        keys = sorted({comp[r["source_group_id"]] for r in items}); rnd.shuffle(keys)
        vk, tk = keys[0], keys[1]
        for r in items:
            c = comp[r["source_group_id"]]
            (va if c == vk else te if c == tk else tr).append(r)
    return tr, va, te

print("\n=== 1000 draws on dev pool ===")
summarize("DEV  S3a naive carton", dev, lambda d, s: group_split(d, "source_group_id", s), n=1000)
summarize("DEV  S3 component", dev, comp_split, n=1000)
sz = collections.Counter()
tes, vas, trs = [], [], []
for s in range(1000):
    tr, va, te = comp_split(dev, s); tes.append(len(te)); vas.append(len(va)); trs.append(len(tr))
print("S3 comp sizes: train %d-%d, val %d-%d, test %d-%d (mean test %.0f)" % (min(trs), max(trs), min(vas), max(vas), min(tes), max(tes), statistics.mean(tes)))
print("n components dev:", len(set(components(dev).values())))
# validation contamination (selection leakage) for S1/S2
for nm, fn in [("S1", strat_image_split), ("S2", lambda d, s: group_split(d, "photo_group_id", s))]:
    v = []
    for s in range(1000):
        tr, va, te = fn(dev, s); trp = {r["photo_group_id"] for r in tr}
        v.append(sum(r["photo_group_id"] in trp for r in va) / len(va))
    print(nm, "val imgs with sibling in train: mean %.1f%%" % (statistics.mean(v) * 100))
for s in (42, 123, 2026):
    for nm, fn in [("S1", strat_image_split), ("S2", lambda d, s: group_split(d, "photo_group_id", s)), ("S3", comp_split)]:
        tr, va, te = fn(dev, s)
        print(s, nm, len(tr), len(va), len(te), dict(collections.Counter(r['label'] for r in te)))
