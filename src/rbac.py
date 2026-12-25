"""Access-control matrix on separate servers that have authentication switched on."""
import os
from common import retry_connect, save

PW = "UserPass123"
ADMIN_PW = "AdminPass123"
OPS = ["read_products", "read_orders", "insert_order", "update_stock", "delete_order", "drop_table"]
EXPECTED = {"analyst": {"read_products", "read_orders"},
            "clerk": {"read_products", "insert_order", "update_stock"},
            "nobody": set()}

def record(db, user, op, allowed, expected):
    row = dict(db=db, user=user, operation=op, expected="allow" if expected else "deny",
               actual="allow" if allowed else "deny", passed=allowed == expected)
    save("rbac.csv", [row])
    print(row)

def attempt(fn):
    """True = allowed. Only an authorisation/authentication failure counts as denied."""
    try:
        fn()
        return True
    except Exception as e:
        code = getattr(e, "code", None) or getattr(e, "sqlstate", None)
        text = str(e).lower()
        if code in (13, 18, "42501", "28P01", "28000") or "password authentication failed" in text \
                or "requires authentication" in text or "no password supplied" in text:
            return False
        raise

def mongo():
    from pymongo import MongoClient
    host = os.environ.get("MONGO_AUTH_HOST", "mongo-auth:27017")
    admin = MongoClient(f"mongodb://admin:{ADMIN_PW}@{host}/?authSource=admin")
    retry_connect(lambda: admin.admin.command("ping"))
    admin.drop_database("shop")
    d = admin.shop
    d.products.insert_one({"_id": 0, "stock": 10})
    d.orders.insert_one({"_id": 0})
    d.command("dropAllUsersFromDatabase")
    d.command("dropAllRolesFromDatabase")
    priv = lambda coll, *a: {"resource": {"db": "shop", "collection": coll}, "actions": list(a)}
    d.command("createRole", "analyst", privileges=[priv("products", "find"), priv("orders", "find")], roles=[])
    d.command("createRole", "clerk", privileges=[priv("products", "find", "update"),
                                                  priv("orders", "insert")], roles=[])
    for user, expected in EXPECTED.items():
        d.command("createUser", user, pwd=PW, roles=[] if user == "nobody" else [user])
        s = MongoClient(f"mongodb://{user}:{PW}@{host}/?authSource=shop").shop
        ops = {"read_products": lambda: s.products.find_one(),
               "read_orders": lambda: s.orders.find_one(),
               "insert_order": lambda: s.orders.insert_one({}),
               "update_stock": lambda: s.products.update_one({"_id": 0}, {"$inc": {"stock": 1}}),
               "delete_order": lambda: s.orders.delete_one({"_id": -1}),
               "drop_table": lambda: s.products.drop()}
        for op in OPS:
            record("mongodb", user, op, attempt(ops[op]), op in expected)
    bad = MongoClient(f"mongodb://analyst:wrong@{host}/?authSource=shop", serverSelectionTimeoutMS=5000)
    record("mongodb", "wrong_password", "read_products", attempt(lambda: bad.shop.products.find_one()), False)
    anon = MongoClient(f"mongodb://{host}/", serverSelectionTimeoutMS=5000)
    record("mongodb", "no_credentials", "read_products", attempt(lambda: anon.shop.products.find_one()), False)

def cockroach():
    import psycopg
    host = os.environ.get("CRDB_AUTH_HOST", "crdb-auth:26257")
    url = lambda u, p: f"postgresql://{u}:{p}@{host}/shop?sslmode=require"
    base = f"postgresql://root:{ADMIN_PW}@{host}/defaultdb?sslmode=require"
    admin = retry_connect(lambda: psycopg.connect(base, autocommit=True))
    admin.execute("DROP DATABASE IF EXISTS shop CASCADE")
    admin.execute("CREATE DATABASE shop")
    admin.close()
    admin = psycopg.connect(url("root", ADMIN_PW), autocommit=True)
    q = admin.execute
    q("CREATE TABLE products (id INT PRIMARY KEY, stock INT)")
    q("CREATE TABLE orders (id INT PRIMARY KEY)")
    q("INSERT INTO products VALUES (0,10)")
    for user in EXPECTED:
        q(f"DROP USER IF EXISTS {user}")
        q(f"CREATE USER {user} WITH PASSWORD '{PW}'")
    q("GRANT SELECT ON products, orders TO analyst")
    q("GRANT SELECT, UPDATE ON products TO clerk")
    q("GRANT INSERT ON orders TO clerk")
    for i, (user, expected) in enumerate(EXPECTED.items()):
        s = psycopg.connect(url(user, PW), autocommit=True).execute
        ops = {"read_products": lambda: s("SELECT * FROM products"),
               "read_orders": lambda: s("SELECT * FROM orders"),
               "insert_order": lambda: s("INSERT INTO orders VALUES (%s)", (i + 1,)),
               "update_stock": lambda: s("UPDATE products SET stock=stock+1 WHERE id=0"),
               "delete_order": lambda: s("DELETE FROM orders WHERE id=-1"),
               "drop_table": lambda: s("DROP TABLE products")}
        for op in OPS:
            record("cockroachdb", user, op, attempt(ops[op]), op in expected)
    record("cockroachdb", "wrong_password", "read_products",
           attempt(lambda: psycopg.connect(url("analyst", "wrong"))), False)
    record("cockroachdb", "no_credentials", "read_products",
           attempt(lambda: psycopg.connect(url("analyst", "x").replace(":x@", ":@"), password="")), False)

if __name__ == "__main__":
    mongo()
    cockroach()
