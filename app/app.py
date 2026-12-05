import os
import psycopg2
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Pizza API")


class PizzaIn(BaseModel):
    name: str
    price: float


class PriceIn(BaseModel):
    price: float


class CustomerIn(BaseModel):
    name: str
    phone: str
    address: str


def get_conn():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        user="postgres",
        password=os.environ["DB_PASSWORD"],
        dbname="postgres",
    )


@app.get("/health")
def health():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT count(*) FROM pizzas")
    n = cur.fetchone()[0]
    conn.close()
    return {"status": "ok", "pizzas_in_db": n}


@app.get("/pizzas")
def list_pizzas():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT pizza_id, name, price FROM pizzas ORDER BY pizza_id")
    rows = cur.fetchall()
    conn.close()
    return [{"pizza_id": r[0], "name": r[1], "price": float(r[2])} for r in rows]


@app.post("/pizzas")
def add_pizza(p: PizzaIn):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO pizzas (name, price) VALUES (%s, %s) RETURNING pizza_id",
        (p.name, p.price),
    )
    new_id = cur.fetchone()[0]
    conn.commit()
    conn.close()
    return {"pizza_id": new_id, "name": p.name, "price": p.price}


@app.put("/pizzas/{pizza_id}/price")
def update_price(pizza_id: int, body: PriceIn):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "UPDATE pizzas SET price = %s WHERE pizza_id = %s",
        (body.price, pizza_id),
    )
    updated = cur.rowcount
    conn.commit()
    conn.close()
    if updated == 0:
        raise HTTPException(status_code=404, detail="Pizza not found")
    return {"pizza_id": pizza_id, "price": body.price}


@app.get("/customers")
def list_customers():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT customer_id, name, phone, address FROM customers ORDER BY customer_id")
    rows = cur.fetchall()
    conn.close()
    return [{"customer_id": r[0], "name": r[1], "phone": r[2], "address": r[3]} for r in rows]


@app.post("/customers")
def add_customer(c: CustomerIn):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO customers (name, phone, address) VALUES (%s, %s, %s) RETURNING customer_id",
        (c.name, c.phone, c.address),
    )
    new_id = cur.fetchone()[0]
    conn.commit()
    conn.close()
    return {"customer_id": new_id, "name": c.name, "phone": c.phone, "address": c.address}


@app.get("/orders")
def list_orders(status: str | None = None):
    sql = """
        SELECT o.order_id, c.name, o.status, o.courier, o.created_at,
               COALESCE(SUM(oi.quantity * oi.price), 0) AS total
        FROM orders o
        JOIN customers c ON c.customer_id = o.customer_id
        LEFT JOIN order_items oi ON oi.order_id = o.order_id
    """
    params = []
    if status:
        sql += " WHERE o.status = %s"
        params.append(status)
    sql += """
        GROUP BY o.order_id, c.name, o.status, o.courier, o.created_at
        ORDER BY o.order_id
    """
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(sql, params)
    rows = cur.fetchall()
    conn.close()
    return [
        {
            "order_id": r[0],
            "customer": r[1],
            "status": r[2],
            "courier": r[3],
            "created_at": str(r[4]),
            "total": float(r[5]),
        }
        for r in rows
    ]


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT o.order_id, c.name, o.status, o.courier, o.created_at
        FROM orders o
        JOIN customers c ON c.customer_id = o.customer_id
        WHERE o.order_id = %s
        """,
        (order_id,),
    )
    head = cur.fetchone()
    if head is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Order not found")
    cur.execute(
        """
        SELECT p.name, oi.quantity, oi.price
        FROM order_items oi
        JOIN pizzas p ON p.pizza_id = oi.pizza_id
        WHERE oi.order_id = %s
        ORDER BY oi.item_id
        """,
        (order_id,),
    )
    items = cur.fetchall()
    conn.close()
    total = sum(r[1] * float(r[2]) for r in items)
    return {
        "order_id": head[0],
        "customer": head[1],
        "status": head[2],
        "courier": head[3],
        "created_at": str(head[4]),
        "items": [
            {"pizza": r[0], "quantity": r[1], "price": float(r[2])} for r in items
        ],
        "total": total,
    }