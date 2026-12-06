import os

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/?replicaSet=rs0")
MONGO_DB = os.getenv("MONGO_DB", "eauction")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
ELASTIC_URL = os.getenv("ELASTIC_URL", "http://localhost:9200")
CLICKHOUSE_HOST = os.getenv("CLICKHOUSE_HOST", "localhost")
CLICKHOUSE_PORT = int(os.getenv("CLICKHOUSE_PORT", "8123"))
