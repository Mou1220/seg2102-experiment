#!/usr/bin/env python3
"""Run on the host:  python run.py --quick   (rehearsal)   or   python run.py   (final data)"""
import argparse, csv, os, platform, shutil, subprocess, threading, time

a = argparse.ArgumentParser()
a.add_argument("--quick", action="store_true")
quick = a.parse_args().quick
out = "results_quick" if quick else "results"
if os.path.exists(out):
    shutil.move(out, f"{out}_old_{int(time.time())}")
os.makedirs(out)
env = dict(os.environ)
PROFILES = ["mongo", "crdb", "security", "run"]

def dc(*args, check=True):
    flags = [x for p in PROFILES for x in ("--profile", p)]
    return subprocess.run(["docker", "compose", *flags, *args], check=check, env=env)

def sample(stop, label):
    path = f"{out}/resources.csv"
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["time", "config", "container", "cpu", "memory"])
        while not stop.wait(5):
            r = subprocess.run(["docker", "stats", "--no-stream", "--format",
                                "{{.Name}},{{.CPUPerc}},{{.MemUsage}}"], capture_output=True, text=True)
            for line in r.stdout.split():
                if ("mongo" in line or "crdb" in line) and "," in line:
                    w.writerow([int(time.time()), label, *line.split(",")[:3]])

def runner(*cmd):
    dc("run", "--rm", "--no-deps", "-v", f"{os.path.abspath(out)}:/app/results", "runner", "python", *cmd)

with open(f"{out}/machine.txt", "w") as f:
    f.write(f"{platform.platform()}\n{platform.processor()}\n")
    for c in (["docker", "version"], ["docker", "info"], ["git", "rev-parse", "HEAD"]):
        try:
            f.write(subprocess.run(c, capture_output=True, text=True).stdout)
        except FileNotFoundError:
            pass

dc("build", "runner")
dc("down", "-v", "--remove-orphans")
extra = ["--sizes", "1000", "--clients", "1", "4", "--repeats", "1", "--warmup", "1",
         "--duration", "3"] if quick else []
for config, nodes in [("mongodb", 1), ("mongodb", 3), ("mongodb_w1", 3),
                      ("cockroachdb", 1), ("cockroachdb", 3)]:
    crdb = config == "cockroachdb"
    services = [f"{'crdb' if crdb else 'mongo'}{i}" for i in range(1, nodes + 1)]
    print(f"\n=== {config}, {nodes} node(s)")
    dc("up", "-d", *services)
    if crdb:
        for _ in range(60):
            r = subprocess.run(["docker", "compose", "--profile", "crdb", "exec", "-T", "crdb1",
                                "cockroach", "init", "--insecure"], capture_output=True, text=True)
            if r.returncode == 0 or "already been initialized" in r.stderr:
                break
            time.sleep(2)
    stop = threading.Event()
    t = threading.Thread(target=sample, args=(stop, f"{config}-{nodes}")); t.start()
    try:
        runner("src/main.py", "--config", config, "--nodes", str(nodes), *extra)
    finally:
        stop.set(); t.join()
        dc("down", "-v")

print("\n=== access control")
dc("up", "-d", "mongo-auth", "crdb-auth")
runner("src/rbac.py")
dc("down", "-v")
runner("src/report.py")
print(f"Done. Open {out}/tables.md")
