CREATE TABLE customers (
    customer_id  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name         VARCHAR(100) NOT NULL,
    phone        VARCHAR(20),
    address      VARCHAR(200)
);

CREATE TABLE pizzas (
    pizza_id  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name      VARCHAR(50) NOT NULL,
    price     NUMERIC(6,2) NOT NULL
);

CREATE TABLE orders (
    order_id     INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id  INTEGER NOT NULL REFERENCES customers(customer_id),
    status       VARCHAR(20) NOT NULL DEFAULT 'noua',
    courier      VARCHAR(50),
    created_at   TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE order_items (
    item_id   INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id  INTEGER NOT NULL REFERENCES orders(order_id),
    pizza_id  INTEGER NOT NULL REFERENCES pizzas(pizza_id),
    quantity  INTEGER NOT NULL,
    price     NUMERIC(6,2) NOT NULL
);

INSERT INTO customers (name, phone, address) VALUES
('Ana',  '0711111111', 'Brăila, Str. Florilor 1'),
('Dan',  '0722222222', 'Brăila, Str. Plopilor 5'),
('Mara', '0733333333', 'Galați, Str. Mării 9');

INSERT INTO pizzas (name, price) VALUES
('Margherita',   30.00),
('Quattro Formaggi', 38.00),
('Diavola',      35.00),
('Prosciutto',   36.00),
('Vegetariana',  33.00);

INSERT INTO orders (customer_id, status, courier) VALUES
(1, 'livrata',    'Vlad'),
(2, 'in livrare', 'Vlad'),
(3, 'noua',       NULL);

INSERT INTO order_items (order_id, pizza_id, quantity, price) VALUES
(1, 1, 2, 30.00),
(1, 3, 1, 35.00),
(2, 2, 1, 38.00),
(3, 5, 2, 33.00),
(3, 1, 1, 30.00);
