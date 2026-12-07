-- Week 2 - Task 1: SQL Analysis
-- Database: week2_assessment

-- 1. Tables Create pannurom
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL
);

CREATE TABLE orders (
    id INT PRIMARY KEY,
    customer_id INT REFERENCES customers(id),
    amount INT NOT NULL CHECK (amount > 0),
    ordered_at DATE NOT NULL
);

CREATE TABLE products (
    id INT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    attrs JSONB
);

-- 2. Data Insert pannurom
INSERT INTO customers VALUES
(1, 'Arun', 'Chennai'),
(2, 'Priya', 'Mumbai'),
(3, 'Rahul', 'Chennai'),
(4, 'Divya', 'Bangalore'),
(5, 'Karthik', 'Chennai'); -- Order pannadha customer

INSERT INTO orders VALUES
(101, 1, 700, '2026-01-05'),
(102, 1, 600, '2026-02-10'),
(103, 2, 300, '2026-01-20'),
-- Naan add panna 6 pudhu orders
(104, 3, 500, '2026-01-12'),
(105, 3, 800, '2026-02-05'),
(106, 2, 900, '2026-02-15'),
(107, 1, 400, '2026-03-01'),
(108, 2, 200, '2026-03-05'),
(109, 3, 300, '2026-03-10');

INSERT INTO products VALUES
(1, 'Laptop A', '{"brand": "Dell", "ram": 16}'),
(2, 'Laptop B', '{"brand": "HP", "ram": 8}');

-- 3. Query 1: Total sales per customer, 1000 ku mela irukura vangala mattum
SELECT c.id, c.name, c.city, SUM(o.amount) AS total_sales
FROM customers c
JOIN orders o ON c.id = o.customer_id
GROUP BY c.id, c.name, c.city
HAVING SUM(o.amount) > 1000
ORDER BY total_sales DESC;

-- 4. Query 2: Order ye pannadha customers (LEFT JOIN)
SELECT c.id, c.name, c.city
FROM customers c
LEFT JOIN orders o ON c.id = o.customer_id
WHERE o.id IS NULL;

-- 5. Query 3: CTE - Ovoru city la Top Customer
WITH city_totals AS (
    SELECT c.city, c.name, SUM(o.amount) AS total_sales,
           RANK() OVER (PARTITION BY c.city ORDER BY SUM(o.amount) DESC) AS rnk
    FROM customers c
    JOIN orders o ON c.id = o.customer_id
    GROUP BY c.city, c.name
)
SELECT city, name, total_sales
FROM city_totals
WHERE rnk = 1;

-- 6. Query 4: ROW_NUMBER + LAG - Order rank + previous order amount
SELECT c.name, o.id AS order_id, o.amount,
       ROW_NUMBER() OVER (PARTITION BY o.customer_id ORDER BY o.amount DESC) AS rank_by_amount,
       LAG(o.amount) OVER (PARTITION BY o.customer_id ORDER BY o.ordered_at) AS prev_amount
FROM orders o
JOIN customers c ON c.id = o.customer_id
ORDER BY c.name, o.ordered_at;

-- 7. Query 5: JSONB - Dell products + RAM extract
SELECT id, name, attrs ->> 'ram' AS ram
FROM products
WHERE attrs @> '{"brand": "Dell"}';