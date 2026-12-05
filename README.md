# Pizza API: FastAPI + PostgreSQL + Docker

A small hands-on project: a pizzeria order tracker. A FastAPI app in its own container talks to PostgreSQL in another container (with a persistent volume). Interactive docs at `/docs` (Swagger).

    [browser: /docs] -> [api container (FastAPI)] -> [db container (Postgres)] -> [pgdata volume]

## What's inside

| Path | Description |
|---|---|
| `schema.sql` | 4 tables (customers, pizzas, orders, order_items) with primary and foreign keys, plus test data |
| `app/app.py` | FastAPI app: raw SQL via psycopg2 (no ORM) |
| `app/Dockerfile` | Image for the API |
| `app/requirements.txt` | Python dependencies |

## Endpoints

- `GET /health`: checks the database connection
- `GET /pizzas`, `POST /pizzas`, `PUT /pizzas/{pizza_id}/price`
- `GET /customers`, `POST /customers`
- `GET /orders` (optional `?status=noua`): orders with customer name and total (JOIN + GROUP BY)
- `GET /orders/{order_id}`: one order with its items

An order's total is not stored: it is computed from `order_items`. Each item keeps the price at the time of the order.

## Run it

1. Create a network

        docker network create pizza-net

2. Start PostgreSQL (data is kept in the `pgdata` volume)

        docker run -d --name db \
          --network pizza-net \
          -e POSTGRES_PASSWORD=parola123 \
          -v pgdata:/var/lib/postgresql/data \
          postgres:16

   Wait a few seconds, then check `docker logs db` for "ready to accept connections".

3. Create the tables and test data

        docker exec -i db psql -U postgres < schema.sql

4. Build and start the API

        docker build -t pizza-api ./app
        docker run -d --name api \
          --network pizza-net \
          -e DB_HOST=db -e DB_PASSWORD=parola123 \
          -p 8000:8000 \
          pizza-api

5. Test it

        curl localhost:8000/health

   Expected: `{"status":"ok","pizzas_in_db":5}`. Then open `/docs` on port 8000.

## Reset everything

    docker rm -f api db
    docker volume rm pgdata
    docker network rm pizza-net

## Notes

- The password is a demo value, for local practice only.
- Status values and test data are in Romanian (noua, in livrare, livrata).
- Not included on purpose: Docker Compose, ORM, authentication, creating orders via the API.
## Screenshots

Swagger UI at `/docs`:

![Endpoints](docs/swagger-endpoints.png)

Example response for `GET /orders/1`:

![Order response](docs/swagger-order.png)
