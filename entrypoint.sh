#!/bin/bash
set -e

echo "=== DOTHIS entrypoint, роль: ${ROLE:-web} ==="

if [[ "$*" == *gunicorn* ]]; then

  echo "Жду postgres..."
  until python -c "import socket; socket.create_connection(('${DATABASE_HOST:-db}', ${DATABASE_PORT:-5432}), timeout=3)" 2>/dev/null; do
    sleep 1
  done
  echo "Postgres доступен"

  python - <<'EOF'
import os
import subprocess
import sys

try:
    import psycopg
except ImportError:
    import psycopg2 as psycopg

host = os.environ.get("DATABASE_HOST", "db")
port = os.environ.get("DATABASE_PORT", "5432")
superuser = os.environ.get("POSTGRES_USER", "postgres")
password = os.environ["POSTGRES_PASSWORD"]
dbname = os.environ.get("POSTGRES_DB", "dothis")
sql_path = os.environ.get("DUMP_SQL", "/app/dothis.sql")

conn = psycopg.connect(dbname="postgres", user=superuser, password=password, host=host, port=port)
conn.autocommit = True
cur = conn.cursor()

cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (dbname,))
if not cur.fetchone():
    cur.execute(f'CREATE DATABASE "{dbname}"')
    print(f"База {dbname} создана")
else:
    print(f"База {dbname} уже существует")
conn.close()

conn = psycopg.connect(dbname=dbname, user=superuser, password=password, host=host, port=port)
conn.autocommit = True
cur = conn.cursor()

cur.execute("SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public'")
tables = cur.fetchone()[0]
conn.close()

if tables == 0:
    if os.path.isfile(sql_path):
        print(f"База пустая, применяю {sql_path}")
        with open(sql_path) as f:
            sql = "".join(
                line for line in f
                if not line.lstrip().startswith(("\\restrict", "\\unrestrict", "\\connect"))
            )
        result = subprocess.run(
            ["psql", "-U", superuser, "-d", dbname, "-h", host, "-p", port],
            input=sql,
            env={**os.environ, "PGPASSWORD": password},
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(result.stderr, file=sys.stderr)
            sys.exit(1)
        print("Данные залиты")
    else:
        print("SQL-файла нет — схему создадут миграции")
else:
    print(f"В базе уже {tables} таблиц — данные не трогаю")

EOF

  echo "Применяю миграции..."
  python manage.py migrate --noinput

  echo "Собираю статику..."
  python manage.py collectstatic --noinput
fi

exec "$@"