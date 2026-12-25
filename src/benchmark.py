import multiprocessing as mp, random, statistics, time
from common import save
from db import connect

def pct(sorted_vals, p):
    """Nearest-rank percentile."""
    k = max(0, -(-len(sorted_vals) * p // 100) - 1)
    return sorted_vals[int(k)]

def worker(config, nodes, workload, n, wid, run_id, warmup, duration, barrier, out):
    db = connect(config, nodes, wid)
    rnd = random.Random(1000 * run_id + wid)
    oid = 1_000_000_000 + run_id * 100_000_000 + wid * 1_000_000
    lat, errors = [], 0
    barrier.wait()
    t0 = time.perf_counter()
    while (now := time.perf_counter()) - t0 < warmup + duration:
        oid += 1
        op = workload
        if workload == "mixed_80_20":
            op = "read" if rnd.random() < 0.8 else "write"
        try:
            getattr(db, op)(rnd, n if op == "read" else oid)
            ok = True
        except Exception as e:
            ok = False
            if errors == 0:
                print(f"  first error ({config}/{workload}): {e!r}"[:300], flush=True)
        if now - t0 >= warmup:
            if ok:
                lat.append((time.perf_counter() - now) * 1000)
            else:
                errors += 1
    db.close()
    out.put((lat, errors))

def run(config, nodes, n, concurrencies, repeats, warmup, duration, run_base):
    run_id = run_base
    for workload in ["read", "write", "mixed_80_20", "txn"]:
        for c in concurrencies:
            for rep in range(1, repeats + 1):
                run_id += 1
                barrier, out = mp.Barrier(c), mp.Queue()
                ps = [mp.Process(target=worker, args=(config, nodes, workload, n, w, run_id,
                                                      warmup, duration, barrier, out)) for w in range(c)]
                for p in ps:
                    p.start()
                got = [out.get(timeout=warmup + duration + 300) for _ in ps]
                for p in ps:
                    p.join()
                lat = sorted(x for l, _ in got for x in l)
                if not lat:
                    raise RuntimeError(f"no successful operations: {config} {workload}")
                row = dict(config=config, nodes=nodes, dataset=n, workload=workload, clients=c, repeat=rep,
                           ops=len(lat), errors=sum(e for _, e in got),
                           throughput=round(len(lat) / duration, 1),
                           mean_ms=round(statistics.fmean(lat), 3), p50_ms=round(pct(lat, 50), 3),
                           p95_ms=round(pct(lat, 95), 3), p99_ms=round(pct(lat, 99), 3))
                save("benchmark.csv", [row])
                print(row, flush=True)
