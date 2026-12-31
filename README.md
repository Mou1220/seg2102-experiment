# SEG2102: MongoDB vs CockroachDB

E-commerce benchmark comparing MongoDB (NoSQL) and CockroachDB (NewSQL) on throughput, p95/p99 latency, data integrity, and access control.

## Usage

Requires Docker Desktop (at least 8 GB RAM) and Python 3.

```bash
python run.py --quick   # quick test run -> results_quick/
python run.py           # full benchmark (~2+ hours) -> results/
```

## Setup

| Item | Value |
|---|---|
| Databases | MongoDB 8.0 (replica set), CockroachDB v26.3.6 (versions logged in `results/environment.csv`) |
| Topologies | 1 node and 3 nodes on one machine; 1536 MB RAM limit per node |
| Configs | `mongodb` (`w=majority, j=true`), `mongodb_w1` (`w=1, j=false`, 3 nodes), `cockroachdb` (`SERIALIZABLE`) |
| Data | seed 2102; 1,000 products; 10,000 and 100,000 orders |
| Workloads | read, write, mixed 80/20, txn (stock decrement + order insert) |
| Load | 1, 8, 32 client processes; 3s warm-up, 15s measured, 3 repeats |
| Integrity | 500 buy attempts, 100 items, 32 threads (`no_txn`, `conditional`, `txn`), rollback, constraints |
| Access control | auth-enabled single nodes; `analyst`, `clerk`, `nobody`; wrong/missing password |

## Notes

- Single-machine setup: 1 vs 3 nodes shows replication overhead, not real horizontal scaling.
- MongoDB is a replica set (not sharded), so all writes go to the primary.
- MongoDB clients hit the primary; CockroachDB clients spread across all nodes.
- Default Docker storage; CockroachDB runs without a license (3-node clusters have a 7-day grace period).
## Notebooks
    pip install notebook pandas matplotlib
    jupyter notebook
- `notebooks/01_run_experiment.ipynb` runs the pipeline as a quick demonstration (Docker needed).
- `notebooks/02_results_analysis.ipynb` rebuilds the reported tables and figures from `results/`.
