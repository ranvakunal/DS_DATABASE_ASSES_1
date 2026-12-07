-- Assessment M4-A1: Working with Databases
-- Section B - Task 4: Restaurant Performance Report SQL Script

CREATE TABLE IF NOT EXISTS restaurants (
    restaurant_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    city TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS orders (
    order_id INTEGER PRIMARY KEY,
    restaurant_id INTEGER NOT NULL,
    order_value REAL NOT NULL,
    delivery_time_mins REAL NOT NULL,
    rating REAL NOT NULL,
    FOREIGN KEY (restaurant_id) REFERENCES restaurants (restaurant_id)
);

INSERT OR REPLACE INTO restaurants VALUES
    (1, 'Spice Hub', 'Indian', 'Ahmedabad'),
    (2, 'Burger Barn', 'Fast Food', 'Ahmedabad'),
    (3, 'Pizza Palace', 'Italian', 'Surat'),
    (4, 'Green Bowl', 'Healthy', 'Vadodara'),
    (5, 'Sushi Zen', 'Japanese', 'Ahmedabad'),
    (6, 'Taco Fiesta', 'Mexican', 'Surat'),
    (7, 'Curry Leaf', 'Indian', 'Rajkot'),
    (8, 'Pasta Point', 'Italian', 'Vadodara'),
    (9, 'Wok Express', 'Asian', 'Ahmedabad');

INSERT OR REPLACE INTO orders VALUES
    (1, 1, 450.0, 28.0, 4.6), (2, 1, 520.0, 31.0, 4.5), (3, 1, 610.0, 29.0, 4.7), (4, 1, 480.0, 30.0, 4.4),
    (5, 2, 320.0, 22.0, 4.1), (6, 2, 350.0, 25.0, 4.2), (7, 2, 290.0, 24.0, 3.9), (8, 2, 380.0, 26.0, 4.3),
    (9, 3, 650.0, 35.0, 4.5), (10, 3, 720.0, 38.0, 4.6), (11, 3, 590.0, 33.0, 4.4),
    (12, 4, 280.0, 20.0, 4.8), (13, 4, 310.0, 21.0, 4.7), (14, 4, 295.0, 19.0, 4.9),
    (15, 5, 950.0, 40.0, 4.7), (16, 5, 1100.0, 42.0, 4.8), (17, 5, 890.0, 39.0, 4.6),
    (18, 6, 420.0, 27.0, 4.0), (19, 6, 460.0, 29.0, 4.2), (20, 6, 410.0, 26.0, 4.1),
    (21, 7, 530.0, 32.0, 4.3), (22, 7, 575.0, 34.0, 4.4),
    (23, 8, 490.0, 28.0, 4.2), (24, 8, 510.0, 30.0, 4.1),
    (25, 9, 640.0, 31.0, 4.5), (26, 9, 680.0, 33.0, 4.6);

SELECT
    r.restaurant_id,
    r.name AS restaurant_name,
    r.category,
    r.city,
    COUNT(o.order_id) AS total_orders,
    COALESCE(SUM(o.order_value), 0.0) AS total_revenue,
    ROUND(AVG(o.rating), 2) AS avg_rating
FROM restaurants r
LEFT JOIN orders o ON r.restaurant_id = o.restaurant_id
GROUP BY r.restaurant_id, r.name, r.category, r.city
ORDER BY total_revenue DESC;
