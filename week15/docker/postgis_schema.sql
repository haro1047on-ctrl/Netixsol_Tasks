-- PostgreSQL + PostGIS Schema for RaftarExpress (Lahore)
CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE IF NOT EXISTS hubs (
    hub_id VARCHAR(32) PRIMARY KEY,
    name VARCHAR(128) NOT NULL,
    area VARCHAR(64) NOT NULL,
    geom GEOMETRY(Point, 4326) NOT NULL,
    h3_res8 VARCHAR(20) NOT NULL
);

CREATE TABLE IF NOT EXISTS riders (
    rider_id VARCHAR(32) PRIMARY KEY,
    home_hub_id VARCHAR(32) REFERENCES hubs(hub_id),
    vehicle_type VARCHAR(32) DEFAULT 'motorbike',
    capacity_kg NUMERIC(5,2) DEFAULT 25.00,
    rating NUMERIC(3,2),
    shift_start_hour INT,
    shift_end_hour INT,
    geom GEOMETRY(Point, 4326),
    h3_res8 VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS orders (
    order_id VARCHAR(40) PRIMARY KEY,
    created_at TIMESTAMP NOT NULL,
    day_index INT NOT NULL,
    hour_of_day INT NOT NULL,
    hub_id VARCHAR(32) REFERENCES hubs(hub_id),
    pickup_geom GEOMETRY(Point, 4326) NOT NULL,
    dropoff_geom GEOMETRY(Point, 4326) NOT NULL,
    dropoff_h3_res8 VARCHAR(20) NOT NULL,
    area VARCHAR(64) NOT NULL,
    raw_address TEXT NOT NULL,
    geocode_confidence NUMERIC(4,3),
    payment_method VARCHAR(16) NOT NULL, -- 'COD' or 'PREPAID'
    order_value_pkr NUMERIC(10,2) NOT NULL,
    weight_kg NUMERIC(5,2) NOT NULL,
    is_ramadan BOOLEAN DEFAULT FALSE,
    is_rain BOOLEAN DEFAULT FALSE,
    is_sale_day BOOLEAN DEFAULT FALSE,
    is_express BOOLEAN DEFAULT FALSE,
    prep_time_min NUMERIC(5,2),
    delivery_time_min NUMERIC(5,2),
    is_late BOOLEAN DEFAULT FALSE,
    cod_refused BOOLEAN DEFAULT FALSE
);

CREATE INDEX IF NOT EXISTS idx_orders_dropoff_geom ON orders USING GIST (dropoff_geom);
CREATE INDEX IF NOT EXISTS idx_orders_h3 ON orders (dropoff_h3_res8);
CREATE INDEX IF NOT EXISTS idx_riders_geom ON riders USING GIST (geom);
