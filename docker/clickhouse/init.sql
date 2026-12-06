CREATE TABLE IF NOT EXISTS events (
  event_time      DateTime64(3),
  event_type      LowCardinality(String),
  user_id         String,
  session_id      String,
  auction_id      String,
  category_id     String,
  seller_id       String,
  amount          Decimal(12, 2),
  search_query    String,
  results_count   UInt32,
  user_birth_year UInt16
) ENGINE = MergeTree
PARTITION BY toYYYYMM(event_time)
ORDER BY (event_type, event_time);
