"""Create the configured Postgres database if it doesn't exist."""
import sys
from pathlib import Path
repo_root = str(Path(__file__).resolve().parents[1])
sys.path.insert(0, repo_root)

import urllib.parse as up
import psycopg2
from psycopg2 import sql
from app.core.config import settings

url = settings.DATABASE_URL
p = up.urlparse(url)

db_name = p.path.lstrip('/')
user = p.username or 'postgres'
password = p.password or ''
host = p.hostname or 'localhost'
port = p.port or 5432

# connect to default 'postgres' database
conn = psycopg2.connect(dbname='postgres', user=user, password=password, host=host, port=port)
conn.autocommit = True
cur = conn.cursor()
cur.execute("SELECT 1 FROM pg_database WHERE datname=%s", (db_name,))
if cur.fetchone():
    print('Database exists:', db_name)
else:
    print('Creating database:', db_name)
    cur.execute(sql.SQL('CREATE DATABASE {}').format(sql.Identifier(db_name)))
    print('Created')
cur.close()
conn.close()
