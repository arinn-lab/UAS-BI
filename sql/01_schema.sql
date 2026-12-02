DROP SCHEMA IF EXISTS mart CASCADE;
DROP SCHEMA IF EXISTS dw CASCADE;
DROP SCHEMA IF EXISTS audit CASCADE;
CREATE SCHEMA IF NOT EXISTS stg;
CREATE SCHEMA dw;
CREATE SCHEMA audit;
CREATE SCHEMA mart;

CREATE TABLE IF NOT EXISTS stg.stg_rejected (
    reject_id    BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id       VARCHAR(36),
    source_name  VARCHAR(100),
    record_key   VARCHAR(100),
    reason       TEXT NOT NULL,
    raw_data     TEXT,
    rejected_at  TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE dw.dim_date (
    date_key     INTEGER PRIMARY KEY,
    full_date    DATE NOT NULL UNIQUE,
    day          SMALLINT NOT NULL,
    month        SMALLINT NOT NULL,
    month_name   VARCHAR(10) NOT NULL,
    quarter      SMALLINT NOT NULL,
    year         SMALLINT NOT NULL,
    day_of_week  VARCHAR(10) NOT NULL,
    is_weekend   BOOLEAN NOT NULL,
    is_holiday   BOOLEAN NOT NULL,
    season       VARCHAR(10) NOT NULL
);

CREATE TABLE dw.dim_year (
    year_key     INTEGER PRIMARY KEY,
    year_number  SMALLINT NOT NULL UNIQUE
);

CREATE TABLE dw.dim_park (
    park_key          INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_park_id    INTEGER NOT NULL UNIQUE,
    park_name         VARCHAR(60) NOT NULL,
    source_park_name  VARCHAR(60) NOT NULL
);

CREATE TABLE dw.dim_ride (
    ride_key     INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ride_id      INTEGER NOT NULL UNIQUE,
    ride_name    VARCHAR(200) NOT NULL,
    is_archived  BOOLEAN NOT NULL
);

CREATE TABLE dw.dim_customer (
    customer_key      INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_state    VARCHAR(2) NOT NULL,
    customer_segment  VARCHAR(20) NOT NULL,
    first_time_guest  BOOLEAN NOT NULL,
    UNIQUE (customer_state, customer_segment, first_time_guest)
);

CREATE TABLE dw.dim_package (
    package_key      INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    resort_category  VARCHAR(20) NOT NULL,
    ticket_days      SMALLINT NOT NULL,
    park_hopper      BOOLEAN NOT NULL,
    lightning_lane   BOOLEAN NOT NULL,
    dining_plan      BOOLEAN NOT NULL,
    UNIQUE (resort_category, ticket_days, park_hopper, lightning_lane, dining_plan)
);

CREATE TABLE dw.dim_channel_promo (
    channel_promo_key  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    sales_channel      VARCHAR(30) NOT NULL,
    promotion          VARCHAR(30) NOT NULL,
    UNIQUE (sales_channel, promotion)
);

CREATE TABLE dw.dim_event (
    event_key   INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    event_name  VARCHAR(40) NOT NULL UNIQUE
);

CREATE TABLE dw.dim_day_condition (
    day_condition_key     INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    is_rainy              BOOLEAN NOT NULL,
    has_special_event     BOOLEAN NOT NULL,
    has_early_entry       BOOLEAN NOT NULL,
    has_extended_evening  BOOLEAN NOT NULL,
    UNIQUE (is_rainy, has_special_event, has_early_entry, has_extended_evening)
);

CREATE TABLE dw.fact_booking (
    booking_id         VARCHAR(10) PRIMARY KEY,
    arrival_date_key   INTEGER NOT NULL REFERENCES dw.dim_date(date_key),
    purchase_date_key  INTEGER NOT NULL REFERENCES dw.dim_date(date_key),
    customer_key       INTEGER NOT NULL REFERENCES dw.dim_customer(customer_key),
    package_key        INTEGER NOT NULL REFERENCES dw.dim_package(package_key),
    channel_promo_key  INTEGER NOT NULL REFERENCES dw.dim_channel_promo(channel_promo_key),
    event_key          INTEGER NOT NULL REFERENCES dw.dim_event(event_key),
    adult_guests       SMALLINT NOT NULL,
    child_guests       SMALLINT NOT NULL,
    total_guests       SMALLINT NOT NULL,
    trip_length        SMALLINT NOT NULL,
    lead_time_days     INTEGER NOT NULL,
    ticket_revenue     NUMERIC(12,2) NOT NULL,
    hotel_revenue      NUMERIC(12,2) NOT NULL,
    addon_revenue      NUMERIC(12,2) NOT NULL,
    total_revenue      NUMERIC(12,2) NOT NULL,
    promo_valid_flag   SMALLINT NOT NULL CHECK (promo_valid_flag IN (0, 1)),
    source_file        VARCHAR(100) NOT NULL,
    load_ts            TIMESTAMP NOT NULL DEFAULT now()
);

CREATE TABLE dw.fact_crowd_daily (
    date_key            INTEGER NOT NULL REFERENCES dw.dim_date(date_key),
    park_key            INTEGER NOT NULL REFERENCES dw.dim_park(park_key),
    day_condition_key   INTEGER NOT NULL REFERENCES dw.dim_day_condition(day_condition_key),
    crowd_level_pct     SMALLINT NOT NULL CHECK (crowd_level_pct BETWEEN 0 AND 100),
    crowd_rel_to_year   NUMERIC(6,3) NOT NULL,
    operating_minutes   NUMERIC(8,2),
    is_minutes_imputed  SMALLINT NOT NULL CHECK (is_minutes_imputed IN (0, 1)),
    source_file         VARCHAR(100) NOT NULL,
    load_ts             TIMESTAMP NOT NULL DEFAULT now(),
    PRIMARY KEY (date_key, park_key)
);

CREATE TABLE dw.fact_wait_time (
    year_key          INTEGER NOT NULL REFERENCES dw.dim_year(year_key),
    park_key          INTEGER NOT NULL REFERENCES dw.dim_park(park_key),
    ride_key          INTEGER NOT NULL REFERENCES dw.dim_ride(ride_key),
    avg_wait_minutes  INTEGER NOT NULL,
    max_wait_minutes  INTEGER NOT NULL,
    source_file       VARCHAR(100) NOT NULL,
    load_ts           TIMESTAMP NOT NULL DEFAULT now(),
    PRIMARY KEY (year_key, park_key, ride_key),
    CHECK (max_wait_minutes >= avg_wait_minutes)
);

CREATE INDEX ix_fact_booking_arrival_date  ON dw.fact_booking (arrival_date_key);
CREATE INDEX ix_fact_booking_purchase_date ON dw.fact_booking (purchase_date_key);
CREATE INDEX ix_fact_booking_customer      ON dw.fact_booking (customer_key);
CREATE INDEX ix_fact_booking_package       ON dw.fact_booking (package_key);
CREATE INDEX ix_fact_booking_channel_promo ON dw.fact_booking (channel_promo_key);
CREATE INDEX ix_fact_booking_event         ON dw.fact_booking (event_key);
CREATE INDEX ix_fact_crowd_park            ON dw.fact_crowd_daily (park_key);
CREATE INDEX ix_fact_crowd_day_condition   ON dw.fact_crowd_daily (day_condition_key);
CREATE INDEX ix_fact_wait_park             ON dw.fact_wait_time (park_key);
CREATE INDEX ix_fact_wait_ride             ON dw.fact_wait_time (ride_key);
CREATE INDEX ix_dim_date_year              ON dw.dim_date (year);

CREATE TABLE audit.etl_log (
    log_id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id         VARCHAR(36) NOT NULL,
    step           VARCHAR(60) NOT NULL,
    source_name    VARCHAR(100),
    rows_in        INTEGER,
    rows_out       INTEGER,
    rows_rejected  INTEGER,
    status         VARCHAR(10) NOT NULL,
    message        TEXT,
    started_at     TIMESTAMP NOT NULL DEFAULT now(),
    finished_at    TIMESTAMP
);
CREATE INDEX ix_etl_log_step_time ON audit.etl_log (step, finished_at);

CREATE TABLE audit.data_quality_log (
    dq_id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    run_id        VARCHAR(36) NOT NULL,
    check_name    VARCHAR(100) NOT NULL,
    table_name    VARCHAR(100) NOT NULL,
    rows_checked  INTEGER,
    rows_failed   INTEGER,
    status        VARCHAR(10) NOT NULL,
    detail        TEXT,
    checked_at    TIMESTAMP NOT NULL DEFAULT now()
);

SELECT table_schema, table_name
FROM information_schema.tables
WHERE table_schema IN ('stg', 'dw', 'audit')
ORDER BY table_schema, table_name;
