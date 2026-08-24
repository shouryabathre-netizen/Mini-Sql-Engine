-- Basic SELECT
SELECT * FROM users;

-- WHERE
SELECT name, age
FROM users
WHERE age >= 18;

-- Multiple conditions
SELECT name, city
FROM users
WHERE age >= 18 AND city = 'Delhi';

-- JOIN
SELECT users.name, orders.product, orders.amount
FROM users
JOIN orders ON users.id = orders.user_id
WHERE orders.amount > 1000;

-- Aliases
SELECT u.name, o.amount
FROM users AS u
JOIN orders AS o ON u.id = o.user_id
WHERE o.amount >= 3000;
