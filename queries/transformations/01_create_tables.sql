-- Tables for the sales database, with primary and foreign keys (MySQL 8.0+)
-- The tables are also created and loaded by scripts/pipeline.py when DB_PASSWORD is set.
CREATE DATABASE IF NOT EXISTS Sales_pipeline;
USE Sales_pipeline;

-- To rebuild from scratch (this deletes the loaded data), run this first:
-- DROP TABLE IF EXISTS sales, stock, customers, products;

-- Parents first, then the tables that depend on them
CREATE TABLE products (
  product_code VARCHAR(10) PRIMARY KEY,
  product_name VARCHAR(60) NOT NULL,
  category VARCHAR(30),
  units_per_case INT,
  list_price_per_case_ngn DECIMAL(12,2),
  unit_cost_per_case_ngn DECIMAL(12,2)
);

CREATE TABLE customers (
  customer_id VARCHAR(10) PRIMARY KEY,
  customer_name VARCHAR(60),
  customer_type VARCHAR(30),
  branch VARCHAR(20),
  area VARCHAR(30)
);

CREATE TABLE sales (
  order_id VARCHAR(15),
  product_code VARCHAR(10),
  customer_id VARCHAR(10) NOT NULL,
  branch VARCHAR(20) NOT NULL,
  order_date DATE NOT NULL,
  qty_cases INT NOT NULL,
  unit_price DECIMAL(12,2) NOT NULL,
  discount DECIMAL(5,4) NOT NULL,
  PRIMARY KEY (order_id, product_code),
  FOREIGN KEY (product_code) REFERENCES products(product_code),
  FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE stock (
  branch VARCHAR(20),
  product_code VARCHAR(10),
  cases_on_hand INT,
  supplier_lead_time_days INT,
  PRIMARY KEY (branch, product_code),
  FOREIGN KEY (product_code) REFERENCES products(product_code)
);

