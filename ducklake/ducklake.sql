-- DuckLake: Open Table Format + Catalog (lecture notes 08)
-- Dijalankan dari direktori ducklake/:  duckdb < ducklake.sql
.timer on

-- 1. Instalasi
--    Di laptop: INSTALL ducklake;  (unduh dari extensions.duckdb.org)
--    Di workspace ini extensions.duckdb.org diblokir, jadi extension diambil dari
--    paket PyPI duckdb-extension-ducklake lalu di-INSTALL dari file lokal.
INSTALL '.venv/lib/python3.13/site-packages/duckdb_extension_ducklake/extensions/v2.0.0/ducklake.duckdb_extension';
LOAD ducklake;

-- 2. Buat dan aktifkan database
ATTACH 'ducklake:my_ducklake.ducklake' AS my_ducklake (AUTOMATIC_MIGRATION);
USE my_ducklake;

-- 3. Buat tabel kemudian isi dengan data dari file CSV
--    Asli: FROM 'https://blobs.duckdb.org/nl_stations.csv'
--    (host diblokir di workspace; file yang sama dibaca dari lokal)
CREATE TABLE nl_train_stations AS
    FROM '../resources/nl_stations.csv';

-- 4. Lihat file parquet yang dihasilkan
FROM glob('my_ducklake.ducklake.files/**/*');

-- 5. Query data di file parquet tersebut
FROM 'my_ducklake.ducklake.files/**/*.parquet' LIMIT 10;

-- 6. Update data
UPDATE nl_train_stations
    SET name_long = 'Johan Cruijff ArenA'
    WHERE code = 'ASB';
SELECT name_long
    FROM nl_train_stations
    WHERE code = 'ASB';

-- 7. Lihat snapshots perubahan
FROM my_ducklake.snapshots();

-- 8. Melihat data pada snapshot tertentu (time travel)
SELECT name_long
    FROM nl_train_stations AT (VERSION => 1)
    WHERE code = 'ASB';
SELECT name_long
    FROM nl_train_stations AT (VERSION => 2)
    WHERE code = 'ASB';

-- Menutup database
USE memory;
DETACH my_ducklake;
