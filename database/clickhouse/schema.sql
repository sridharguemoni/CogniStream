-- CogniStream: Developer Activity Analytics
-- ClickHouse analytical database schema

CREATE DATABASE IF NOT EXISTS cognistream;

CREATE TABLE IF NOT EXISTS cognistream.developer_activity
(
    event_id String,
    source LowCardinality(String),
    event_type LowCardinality(String),
    developer_id String,
    timestamp DateTime64(6, 'UTC'),
    description String,
    context String,
    metadata String
)
ENGINE = MergeTree
PARTITION BY toYYYYMM(timestamp)
ORDER BY (developer_id, timestamp, event_id)
SETTINGS index_granularity = 8192;
