#!/bin/sh
set -eu

pg_restore \
  --exit-on-error \
  --no-owner \
  --no-privileges \
  --dbname=cato_rag \
  --username=cato \
  /docker-entrypoint-initdb.d/cato-rag-index.dump

