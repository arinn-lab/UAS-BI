#!/bin/bash
set -euo pipefail
: "${NEON_URL:?isi NEON_URL}"
: "${NEON_VIEWER_PASSWORD:?isi NEON_VIEWER_PASSWORD}"
pg_dump -U vistaland -d vistaland_dwh -n dw -n mart -n audit --no-owner --no-privileges -f /tmp/mart_neon.sql
psql "$NEON_URL" -v ON_ERROR_STOP=1 -q -c "DROP SCHEMA IF EXISTS mart CASCADE; DROP SCHEMA IF EXISTS dw CASCADE; DROP SCHEMA IF EXISTS audit CASCADE;"
psql "$NEON_URL" -v ON_ERROR_STOP=1 -q -f /tmp/mart_neon.sql
psql "$NEON_URL" -v ON_ERROR_STOP=1 -q -v pw="$NEON_VIEWER_PASSWORD" <<'SQL'
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'vl_viewer') THEN CREATE ROLE vl_viewer LOGIN; END IF;
END $$;
ALTER ROLE vl_viewer PASSWORD :'pw';
GRANT USAGE ON SCHEMA mart TO vl_viewer;
GRANT SELECT ON ALL TABLES IN SCHEMA mart TO vl_viewer;
SQL
psql "$NEON_URL" -c "SELECT (SELECT COUNT(*) FROM mart.v_sales_revenue) AS booking, (SELECT ROUND(SUM(total_revenue), 2) FROM mart.v_sales_revenue) AS pendapatan, (SELECT COUNT(*) FROM mart.v_park_operations) AS crowd, (SELECT COUNT(*) FROM mart.v_wait_time) AS wahana;"
rm -f /tmp/mart_neon.sql
