import argparse
from common import save
from db import Cockroach, Mongo, connect
import benchmark, integrity

a = argparse.ArgumentParser()
a.add_argument("--config", required=True, choices=["mongodb", "mongodb_w1", "cockroachdb"])
a.add_argument("--nodes", type=int, required=True)
a.add_argument("--sizes", type=int, nargs="+", default=[10_000, 100_000])
a.add_argument("--clients", type=int, nargs="+", default=[1, 8, 32])
a.add_argument("--repeats", type=int, default=3)
a.add_argument("--warmup", type=float, default=3)
a.add_argument("--duration", type=float, default=15)
args = a.parse_args()

(Cockroach if args.config == "cockroachdb" else Mongo).init_cluster(args.nodes)
for k, n in enumerate(args.sizes):
    db = connect(args.config, args.nodes)
    print(f"loading {n} orders into {args.config} ({args.nodes} node)", flush=True)
    db.load(n)
    save("environment.csv", [dict(config=args.config, nodes=args.nodes, dataset=n, version=db.version())])
    db.close()
    benchmark.run(args.config, args.nodes, n, args.clients, args.repeats,
                  args.warmup, args.duration, run_base=k * 100)
if args.nodes == 3:
    integrity.run(lambda: connect(args.config, args.nodes), args.config, args.nodes, args.repeats)
