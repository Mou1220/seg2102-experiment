"""One class per database with the same operations, so the workloads are identical."""
import os
from common import N_PRODUCTS, batches, orders, products, retry_connect

class Mongo:
    name = "mongodb"

    def __init__(self, nodes=3, weak=False, uri=None):
        from pymongo import MongoClient, ReadPreference
        from pymongo.read_concern import ReadConcern
        from pymongo.write_concern import WriteConcern
        hosts = ",".join(f"mongo{i}:27017" for i in range(1, nodes + 1))
        self.uri = uri or os.environ.get("MONGO_URI") or f"mongodb://{hosts}/?replicaSet=rs0"
        self.wc = WriteConcern(w=1, j=False) if weak else WriteConcern(w="majority", j=True)
        self.rc = ReadConcern("local" if weak else "majority")
        self.client = MongoClient(self.uri, maxPoolSize=100)
        self.db = self.client.get_database("shop", write_concern=self.wc, read_concern=self.rc,
                                           read_preference=ReadPreference.PRIMARY)

    @staticmethod
    def init_cluster(nodes):
        from pymongo import MongoClient
        from pymongo.errors import OperationFailure
        c = MongoClient(os.environ.get("MONGO_INIT", "mongodb://mongo1:27017"), directConnection=True)
        retry_connect(lambda: c.admin.command("ping"))
        cfg = {"_id": "rs0", "members": [{"_id": i, "host": f"mongo{i+1}:27017",
                                          "priority": 2 if i == 0 else 1} for i in range(nodes)]}
        if os.environ.get("MONGO_URI"):
            return
        try:
            c.admin.command("replSetInitiate", cfg)
        except OperationFailure as e:
            if e.code != 23:  # already initialised
                raise
        def ready():
            states = [m["stateStr"] for m in c.admin.command("replSetGetStatus")["members"]]
            assert states.count("PRIMARY") == 1 and states.count("SECONDARY") == nodes - 1
        retry_connect(ready)

    def version(self):
        return self.client.server_info()["version"]

    def load(self, n):
        self.client.drop_database("shop")
        number = {"bsonType": ["int", "long", "double"], "minimum": 0}
        self.db.create_collection("products", validator={"$jsonSchema": {
            "required": ["name", "price", "stock"],
            "properties": {"price": number, "stock": {"bsonType": ["int", "long"], "minimum": 0}}}})
        self.db.create_collection("orders", validator={"$jsonSchema": {
            "required": ["customer_id", "product_id", "qty", "total"],
            "properties": {"qty": {"bsonType": ["int", "long"], "minimum": 1}, "total": number}}})
        keys = ("_id", "name", "category", "price", "stock")
        self.db.products.insert_many([dict(zip(keys, p)) for p in products()])
        keys = ("_id", "customer_id", "product_id", "qty", "total")
        for b in batches(orders(n)):
            self.db.orders.insert_many([dict(zip(keys, o)) for o in b], ordered=False)
        self.db.orders.create_index("customer_id")

    # workload operations -------------------------------------------------
    def read(self, rnd, n):
        assert self.db.orders.find_one({"_id": rnd.randrange(n)}) is not None

    def write(self, rnd, oid):
        self.db.orders.insert_one({"_id": oid, "customer_id": rnd.randrange(1000),
                                   "product_id": rnd.randrange(N_PRODUCTS), "qty": 1, "total": 10.0})

    def txn(self, rnd, oid):
        pid = rnd.randrange(N_PRODUCTS)
        def work(s):
            r = self.db.products.update_one({"_id": pid, "stock": {"$gte": 1}},
                                            {"$inc": {"stock": -1}}, session=s)
            assert r.modified_count == 1
            self.db.orders.insert_one({"_id": oid, "customer_id": 1, "product_id": pid,
                                       "qty": 1, "total": 10.0}, session=s)
        with self.client.start_session() as s:
            s.with_transaction(work, write_concern=self.wc, read_concern=self.rc_txn())

    def rc_txn(self):
        from pymongo.read_concern import ReadConcern
        return ReadConcern("local" if self.rc.level == "local" else "snapshot")

    def close(self):
        self.client.close()


class Cockroach:
    name = "cockroachdb"

    def __init__(self, nodes=3, worker=0, dsn=None):
        import psycopg
        self.nodes = 1 if os.environ.get("CRDB_DSN") else nodes
        self.dsn = dsn or os.environ.get("CRDB_DSN") or \
            f"postgresql://root@crdb{worker % nodes + 1}:26257/defaultdb?sslmode=disable"
        self.conn = retry_connect(lambda: psycopg.connect(self.dsn, autocommit=True))

    @staticmethod
    def init_cluster(nodes):
        import psycopg
        if os.environ.get("CRDB_DSN"):
            return
        url = "postgresql://root@crdb1:26257/defaultdb?sslmode=disable"
        def init():
            # ask the node to bootstrap through its HTTP port (same as `cockroach init`)
            import urllib.request
            urllib.request.urlopen("http://crdb1:8080/health?ready=1", timeout=3)
        retry_connect(init, 180)
        retry_connect(lambda: psycopg.connect(url).close())
    def version(self):
        return self.conn.execute("SELECT version()").fetchone()[0]

    def load(self, n):
        c = self.conn
        c.execute("DROP TABLE IF EXISTS orders")
        c.execute("DROP TABLE IF EXISTS products")
        c.execute("""CREATE TABLE products (id INT PRIMARY KEY, name TEXT NOT NULL, category TEXT,
                     price DECIMAL NOT NULL CHECK (price >= 0), stock INT NOT NULL CHECK (stock >= 0))""")
        c.execute("""CREATE TABLE orders (id BIGINT PRIMARY KEY, customer_id INT NOT NULL,
                     product_id INT NOT NULL REFERENCES products(id),
                     qty INT NOT NULL CHECK (qty >= 1), total DECIMAL NOT NULL CHECK (total >= 0))""")
        with c.cursor() as cur:
            cur.executemany("INSERT INTO products VALUES (%s,%s,%s,%s,%s)", list(products()))
            for b in batches(orders(n)):
                sql = "INSERT INTO orders VALUES " + ",".join(["(%s,%s,%s,%s,%s)"] * len(b))
                cur.execute(sql, [v for row in b for v in row])
        c.execute("CREATE INDEX ON orders (customer_id)")
        if self.nodes == 3:  # wait until every range really has 3 copies
            def replicated():
                for t in ("orders", "products"):
                    row = c.execute(f"SELECT min(array_length(replicas,1)) FROM [SHOW RANGES FROM TABLE {t}]").fetchone()
                    assert row[0] >= 3
            retry_connect(replicated, 600)

    def in_txn(self, work):
        """Run work() in a SERIALIZABLE transaction, retrying on SQLSTATE 40001."""
        import psycopg
        while True:
            try:
                with self.conn.transaction():
                    self.conn.execute("SET TRANSACTION ISOLATION LEVEL SERIALIZABLE")
                    return work()
            except psycopg.errors.SerializationFailure:
                pass

    def read(self, rnd, n):
        assert self.conn.execute("SELECT * FROM orders WHERE id=%s", (rnd.randrange(n),)).fetchone()

    def write(self, rnd, oid):
        self.conn.execute("INSERT INTO orders VALUES (%s,%s,%s,1,10.0)",
                          (oid, rnd.randrange(1000), rnd.randrange(N_PRODUCTS)))

    def txn(self, rnd, oid):
        pid = rnd.randrange(N_PRODUCTS)
        def work():
            cur = self.conn.execute("UPDATE products SET stock=stock-1 WHERE id=%s AND stock>=1", (pid,))
            assert cur.rowcount == 1
            self.conn.execute("INSERT INTO orders VALUES (%s,1,%s,1,10.0)", (oid, pid))
        self.in_txn(work)

    def close(self):
        self.conn.close()


def connect(config, nodes, worker=0):
    if config.startswith("mongodb"):
        return Mongo(nodes, weak=config == "mongodb_w1")
    return Cockroach(nodes, worker)
