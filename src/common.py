import csv, os, random, time
from datetime import datetime, timezone

SEED = 2102
N_PRODUCTS = 1000
CATEGORIES = ["electronics", "books", "fashion", "home", "sports"]
RESULTS = os.environ.get("RESULTS_DIR", "results")

def products():
    r = random.Random(SEED)
    for i in range(N_PRODUCTS):
        yield (i, f"product-{i}", r.choice(CATEGORIES), round(r.uniform(5, 500), 2), 10_000_000)

def orders(n):
    """Deterministic: both databases receive exactly the same rows."""
    r = random.Random(SEED + 1)
    for i in range(n):
        yield (i, r.randrange(max(n // 10, 1)), r.randrange(N_PRODUCTS),
               r.randint(1, 3), round(r.uniform(5, 1500), 2))

def batches(it, size=1000):
    out = []
    for x in it:
        out.append(x)
        if len(out) == size:
            yield out
            out = []
    if out:
        yield out

def save(name, rows):
    os.makedirs(RESULTS, exist_ok=True)
    path = os.path.join(RESULTS, name)
    new = not os.path.exists(path)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["timestamp", *rows[0]])
        if new:
            w.writeheader()
        w.writerows({"timestamp": stamp, **r} for r in rows)

def retry_connect(fn, seconds=120):
    end = time.time() + seconds
    while True:
        try:
            return fn()
        except Exception:
            if time.time() > end:
                raise
            time.sleep(2)
