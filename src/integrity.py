"""Oversell / lost-update, atomicity and constraint tests."""
import threading
from common import save

STOCK, BUYERS, THREADS = 100, 500, 32

def sell(make, mode):
    """mode: no_txn (read, then write) | conditional (one atomic update) | txn (read, then write, in a txn)"""
    lock, sold, errors, attempts, next_i = threading.Lock(), [0], [0], [0], [0]
    def run():
        db = make()
        while True:
            with lock:
                if next_i[0] >= BUYERS:
                    break
                next_i[0] += 1
            try:
                if db.name == "mongodb":
                    ok = mongo_buy(db, mode, attempts)
                else:
                    ok = crdb_buy(db, mode, attempts)
                with lock:
                    sold[0] += ok
            except Exception as e:
                with lock:
                    errors[0] += 1
                print("  integrity error:", repr(e)[:200])
        db.close()
    ts = [threading.Thread(target=run) for _ in range(THREADS)]
    for t in ts: t.start()
    for t in ts: t.join()
    return sold[0], errors[0], max(0, attempts[0] - BUYERS) if mode == "txn" else 0

def mongo_buy(db, mode, attempts):
    p = db.db.products
    if mode == "conditional":
        return p.update_one({"_id": 0, "stock": {"$gte": 1}}, {"$inc": {"stock": -1}}).modified_count
    def work(s=None):
        attempts[0] += 1
        stock = p.find_one({"_id": 0}, session=s)["stock"]
        if stock < 1:
            return 0
        p.update_one({"_id": 0}, {"$set": {"stock": stock - 1}}, session=s)
        return 1
    if mode == "no_txn":
        return work()
    with db.client.start_session() as s:
        return s.with_transaction(work, write_concern=db.wc, read_concern=db.rc_txn())

def crdb_buy(db, mode, attempts):
    c = db.conn
    if mode == "conditional":
        return c.execute("UPDATE products SET stock=stock-1 WHERE id=0 AND stock>=1").rowcount
    def work():
        attempts[0] += 1
        stock = c.execute("SELECT stock FROM products WHERE id=0").fetchone()[0]
        if stock < 1:
            return 0
        c.execute("UPDATE products SET stock=%s WHERE id=0", (stock - 1,))
        return 1
    return work() if mode == "no_txn" else db.in_txn(work)

def set_stock(db, v):
    if db.name == "mongodb":
        db.db.products.update_one({"_id": 0}, {"$set": {"stock": v}})
    else:
        db.conn.execute("UPDATE products SET stock=%s WHERE id=0", (v,))

def get_stock(db):
    if db.name == "mongodb":
        return db.db.products.find_one({"_id": 0})["stock"]
    return db.conn.execute("SELECT stock FROM products WHERE id=0").fetchone()[0]

class Crash(Exception):
    pass

def atomicity(db):
    """Fail half way through a two-record transaction; nothing may remain."""
    set_stock(db, STOCK)
    oid = 999_999_999_999
    try:
        if db.name == "mongodb":
            with db.client.start_session() as s, s.start_transaction():
                db.db.products.update_one({"_id": 0}, {"$inc": {"stock": -1}}, session=s)
                db.db.orders.insert_one({"_id": oid, "customer_id": 1, "product_id": 0,
                                         "qty": 1, "total": 1.0}, session=s)
                raise Crash
        else:
            with db.conn.transaction():
                db.conn.execute("UPDATE products SET stock=stock-1 WHERE id=0")
                db.conn.execute("INSERT INTO orders VALUES (%s,1,0,1,1.0)", (oid,))
                raise Crash
    except Crash:
        pass
    if db.name == "mongodb":
        leftover = db.db.orders.count_documents({"_id": oid})
    else:
        leftover = db.conn.execute("SELECT count(*) FROM orders WHERE id=%s", (oid,)).fetchone()[0]
    return get_stock(db) == STOCK and leftover == 0

def constraints(db):
    """Invalid data that the schema should reject."""
    if db.name == "mongodb":
        cases = {
            "negative_stock": lambda: db.db.products.update_one({"_id": 0}, {"$set": {"stock": -5}}),
            "missing_field": lambda: db.db.orders.insert_one({"_id": -1, "qty": 1}),
            "unknown_product": lambda: db.db.orders.insert_one(
                {"_id": -2, "customer_id": 1, "product_id": 999999, "qty": 1, "total": 1.0})}
    else:
        q = db.conn.execute
        cases = {
            "negative_stock": lambda: q("UPDATE products SET stock=-5 WHERE id=0"),
            "missing_field": lambda: q("INSERT INTO orders (id,qty) VALUES (-1,1)"),
            "unknown_product": lambda: q("INSERT INTO orders VALUES (-2,1,999999,1,1.0)")}
    for name, fn in cases.items():
        try:
            fn()
            yield name, False
        except Exception:
            yield name, True

def run(make, config, nodes, repeats=3):
    for mode in ["no_txn", "conditional", "txn"]:
        for rep in range(1, repeats + 1):
            db = make()
            set_stock(db, STOCK)
            sold, errors, retries = sell(make, mode)
            final = get_stock(db)
            row = dict(config=config, nodes=nodes, mode=mode, repeat=rep, initial_stock=STOCK,
                       buyers=BUYERS, confirmed_sales=sold, final_stock=final,
                       oversold=max(0, sold - STOCK), lost_updates=sold - (STOCK - final),
                       retries=retries, errors=errors)
            save("integrity.csv", [row])
            print(row, flush=True)
            db.close()
    db = make()
    rows = [dict(config=config, test="atomic_rollback", passed=atomicity(db))]
    rows += [dict(config=config, test=t, passed=ok) for t, ok in constraints(db)]
    save("constraints.csv", rows)
    print(rows)
    db.close()
