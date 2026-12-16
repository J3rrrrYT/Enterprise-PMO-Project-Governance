#!/bin/sh
set -eu
d=$(mktemp -d /private/tmp/pmo.XXXXXXXX)
bin=/usr/local/mysql/bin
echo "$d"
"$bin/mysqld" --no-defaults --initialize-insecure --datadir="$d/data" --log-error="$d/init.log"
"$bin/mysqld" --no-defaults --datadir="$d/data" --skip-networking --mysqlx=OFF --socket="$d/db.sock" --pid-file="$d/db.pid" --log-error="$d/run.log" --daemonize
trap '"$bin/mysqladmin" --no-defaults -uroot --socket="$d/db.sock" shutdown' EXIT
"$bin/mysql" --no-defaults -uroot --socket="$d/db.sock" < sql/build_database.sql
python3 scripts/check_mysql.py "$d/db.sock"
