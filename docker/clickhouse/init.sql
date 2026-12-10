CREATE TABLE IF NOT EXISTS events (
  event_time  DateTime,
  event_type  LowCardinality(String),  -- only a few distinct values, stored as a dictionary of numbers
  user_id     String,
  auction_id  String,
  category_id String,
  amount      Float64
) ENGINE = MergeTree                   -- data is written in sorted parts that are merged in the background
PARTITION BY toYYYYMM(event_time)      -- one partition per month, an old month can be dropped at once
ORDER BY (event_type, event_time);     -- sparse primary index: reports filter by event_type first

-- Pre-aggregated daily counts for the "daily" report.
-- SummingMergeTree: when parts are merged, rows with the same day are added together.
CREATE TABLE IF NOT EXISTS daily_stats (
  day          Date,
  new_users    UInt64,
  new_auctions UInt64
) ENGINE = SummingMergeTree
ORDER BY day;

-- Materialized view: runs on every insert into events and writes the counts of the new rows
-- into daily_stats. The report then reads one small row per day instead of scanning all events.
CREATE MATERIALIZED VIEW IF NOT EXISTS daily_stats_mv TO daily_stats AS
SELECT toDate(event_time) AS day,
       countIf(event_type = 'user_registered') AS new_users,
       countIf(event_type = 'auction_created') AS new_auctions
FROM events
WHERE event_type IN ('user_registered', 'auction_created')
GROUP BY day;
