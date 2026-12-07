CREATE TABLE IF NOT EXISTS events (
  event_time  DateTime,
  event_type  String,
  user_id     String,
  auction_id  String,
  category_id String,
  amount      Float64
) ENGINE = MergeTree
ORDER BY (event_type, event_time);
