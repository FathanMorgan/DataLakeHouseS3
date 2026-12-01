# Pertemuan 08 – Parquet, S3 Object Storage (SeaweedFS), dan DuckLake

**Nama:** Muhammad Khaifathan Sophan  
**NIM:** 267110002  
**Program:** Magister Teknologi Informasi, Fakultas Teknologi Informasi – UTDI  
**Lecture notes:** Dr. Bambang Purnomosidi D. P.  
**Tanggal pengerjaan:** 1 Desember 2026

Repo ini berisi catatan pengerjaan tiga lecture notes pertemuan 08. Isinya kode, perintah yang dijalankan, dan output aslinya.

| Lecture notes | Folder | Status |
|---|---|---|
| Mengakses File Apache Parquet Menggunakan Python | [`parquet/`](parquet/) | Selesai, output sama dengan lecture notes |
| SeaweedFS untuk S3 Object Storage – Akses Menggunakan Python | [`seaweedfs/`](seaweedfs/) | Selesai; server S3 diganti moto (lihat catatan) |
| DuckLake: Open Table Format + Catalog | [`ducklake/`](ducklake/) | Selesai, langkah 1–8 dan penutupan database |

Lingkungan: Linux x86_64, Python 3.13, `uv` 0.11 untuk virtual env (sesuai anjuran lecture notes).

```
kuliah-08/
├── resources/            # file yang di-upload ke bucket S3 & sumber CSV DuckLake
├── parquet/              # write.py, read.py, data-01/02.parquet, output.txt
├── seaweedfs/            # list-in-bucket.py, upload-resources.py, output.txt
└── ducklake/             # ducklake.sql, katalog + file parquet hasil, output.txt
```

---

## 1. Apache Parquet dengan Python

### Persiapan

```bash
cd parquet
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt   # numpy 2.4.6, pandas 3.0.3, pyarrow 24.0.0, ...
```

### Yang dikerjakan

- `write.py` membuat tabel Arrow dengan dua kolom (`col1` int64, `col2` string) lalu menulisnya ke file Parquet. Kalau file tujuan sudah ada, skrip menolak menimpa.
- `read.py` membaca file Parquet dengan `pq.read_table()` lalu mengubahnya ke pandas DataFrame.
- Semua skenario di lecture notes dijalankan: tanpa argumen, file baru, file yang sudah ada, dan file yang tidak ada.

### Output ([`parquet/output.txt`](parquet/output.txt))

```
$ python write.py data-01.parquet
$ python write.py data-01.parquet
The path 'data-01.parquet' exists. Exit
$ python write.py data-02.parquet
$ file data-01.parquet
data-01.parquet: Apache Parquet
$ ls -la data-01.parquet data-02.parquet
-rw-r--r-- 1 root root 745 Dec  1 20:19 data-01.parquet
-rw-r--r-- 1 root root 745 Dec  1 20:19 data-02.parquet
$ python read.py
Argument - Apache Parquet file name needed
$ python read.py data-01.parquet
   col1 col2
0     1    A
1     2    B
2     3    C
$ python read.py data-03.parquet
File data-03.parquet does not exist. Exit
```

Ukuran file (745 byte) dan isi DataFrame sama dengan di lecture notes. Untuk tambahan, metadata file juga diperiksa: 2 kolom, 3 baris, 1 row group, `format_version` 2.6, dibuat oleh `parquet-cpp-arrow version 24.0.0`.

---

## 2. S3 Object Storage (SeaweedFS) dengan boto3

### Langkah sesuai lecture notes (untuk dijalankan di laptop)

```bash
# download linux_amd64_full.tar.gz dari https://github.com/seaweedfs/seaweedfs/releases
tar -xvf linux_amd64_full.tar.gz
mkdir data
AWS_ACCESS_KEY_ID=admin AWS_SECRET_ACCESS_KEY=secret S3_BUCKET=my-bucket ./weed mini -dir=./data
# S3 Endpoint: http://<ip>:8333, Admin UI: http://<ip>:23646
```

Upload file `resources/` lewat Admin UI (**Buckets → my-bucket → Upload**), lalu jalankan `python list-in-bucket.py`.

### Yang dikerjakan di sini

- Binary SeaweedFS **4.29** (`linux_amd64_full.tar.gz`) berhasil diunduh, dan checksum MD5-nya cocok dengan file `.md5` rilis resmi (`d19ee7723dab7e1cefa4f43c024cf246`). Tetapi lingkungan sandbox tempat tugas ini dikerjakan **tidak mengizinkan binary hasil unduhan dijalankan**.
- Sebagai pengganti, dipakai **moto** (`moto_server`), yaitu server tiruan Amazon S3 dari PyPI. Server ini dijalankan di port yang sama dengan SeaweedFS (8333) dan dengan kredensial yang sama (`admin`/`secret`). Dari sisi klien keduanya sama-sama kompatibel S3, jadi `list-in-bucket.py` dipakai **persis seperti di lecture notes**, tanpa perubahan.
- `weed mini` membuat `my-bucket` otomatis (lewat env `S3_BUCKET`), dan upload di lecture notes dilakukan lewat Admin UI. Di sini kedua langkah itu digantikan `upload-resources.py` (boto3: `create_bucket` + `upload_file`).
- File resources sama dengan yang ada di screenshot lecture notes, dengan ukuran yang identik:
  - `employees.json` (130 B), `people.json` (73 B), `users.orc` (547 B), dan `users.parquet` (615 B) diambil dari contoh resources Apache Spark (`examples/src/main/resources`).
  - `nl_stations.csv` (60,9 KB) adalah dataset stasiun kereta Belanda dari `blobs.duckdb.org`.

### Output ([`seaweedfs/output.txt`](seaweedfs/output.txt))

```
$ python upload-resources.py ../resources
upload: employees.json (130 B)
upload: nl_stations.csv (62408 B)
upload: people.json (73 B)
upload: users.orc (547 B)
upload: users.parquet (615 B)
$ python list-in-bucket.py
Bucket Name: my-bucket
employees.json
nl_stations.csv
people.json
users.orc
users.parquet
```

Hasilnya sama dengan screenshot di halaman 4 lecture notes.

---

## 3. DuckLake: Open Table Format + Catalog

### Persiapan

Lecture notes memasang DuckDB CLI lewat `curl https://install.duckdb.org | sh` (v1.5.3), lalu menjalankan `INSTALL ducklake;`. Host `install.duckdb.org` dan `extensions.duckdb.org` diblokir di sandbox, jadi dipakai paket resmi dari PyPI:

```bash
cd ducklake
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt   # duckdb 2.0.0, duckdb-cli 2.0.0, duckdb-extension-ducklake 2.0.0
duckdb --version                      # v2.0.0 (Cyanoptera) d54cbbe3df
```

Seluruh langkah ada di [`ducklake/ducklake.sql`](ducklake/ducklake.sql) dan dijalankan dengan `duckdb -echo < ducklake.sql`. Output lengkapnya ada di [`ducklake/output.txt`](ducklake/output.txt).

### Langkah dan hasil

**1. Instalasi.** Extension di-install dari file `.duckdb_extension` milik paket PyPI, lalu `LOAD ducklake;`.

**2. Buat dan aktifkan database**

```sql
ATTACH 'ducklake:my_ducklake.ducklake' AS my_ducklake (AUTOMATIC_MIGRATION);
USE my_ducklake;
```

**3. Buat tabel dari CSV.** Dipakai file `nl_stations.csv` yang sama dengan URL di lecture notes, tetapi dibaca dari lokal karena `blobs.duckdb.org` diblokir.

```sql
CREATE TABLE nl_train_stations AS FROM '../resources/nl_stations.csv';
```

**4. File Parquet yang dihasilkan**

```
my_ducklake.ducklake.files/main/nl_train_stations/ducklake-01a231d8-7a6c-7f76-835e-31b3ecb02bb5.parquet
```

**5. Query langsung ke file Parquet** (`LIMIT 10`) mengembalikan 10 baris pertama: 's-Hertogenbosch, 's-Hertogenbosch Oost, 't Harde, Aachen Hbf, dan seterusnya. Urutannya sama dengan lecture notes.

**6. Update data**

```sql
UPDATE nl_train_stations SET name_long = 'Johan Cruijff ArenA' WHERE code = 'ASB';
SELECT name_long FROM nl_train_stations WHERE code = 'ASB';   -- Johan Cruijff ArenA
```

**7. Snapshots**

| snapshot_id | schema_version | changes |
|---|---|---|
| 0 | 0 | `{schemas_created=[main]}` |
| 1 | 1 | `{tables_created=[main.nl_train_stations], tables_inserted_into=[1]}` |
| 2 | 1 | `{inlined_insert=[1], inlined_delete=[1]}` |

**8. Time travel per snapshot**

```sql
SELECT name_long FROM nl_train_stations AT (VERSION => 1) WHERE code = 'ASB';  -- Amsterdam Bijlmer ArenA
SELECT name_long FROM nl_train_stations AT (VERSION => 2) WHERE code = 'ASB';  -- Johan Cruijff ArenA
```

**Menutup database:** `USE memory; DETACH my_ducklake;`

### Pengamatan

- Snapshot dan hasil time travel identik dengan lecture notes meskipun versi DuckDB berbeda (2.0.0 vs 1.5.3).
- UPDATE satu baris **tidak** membuat file Parquet baru. Perubahan kecil di-*inline* ke katalog (`inlined_insert` + `inlined_delete`), sehingga `glob()` tetap hanya menampilkan satu file Parquet. Karena DuckLake menyimpan metadata dan perubahan kecil di database katalog, file data tidak terpecah-pecah.
- Data lama tetap bisa diakses lewat `AT (VERSION => n)`. Ini menunjukkan sifat *open table format*: data immutable di Parquet, sedangkan versi dikelola di katalog.
- Catatan kecil: teks UPDATE di screenshot lecture notes tertulis `'Johan Crujff ArenA'`, tetapi output time travel di halaman 4 menampilkan `Johan Cruijff ArenA`. Di sini dipakai ejaan `Cruijff`, sesuai dokumentasi DuckLake.

---

## Ringkasan penyesuaian

| Di lecture notes | Di pengerjaan ini | Alasan |
|---|---|---|
| `./weed mini` (SeaweedFS 4.29) | `moto_server` di port 8333 | Sandbox tidak mengizinkan menjalankan binary hasil unduhan |
| Upload via Admin UI | `upload-resources.py` (boto3) | Tidak ada Admin UI di server pengganti |
| DuckDB 1.5.3 dari `install.duckdb.org` | DuckDB 2.0.0 dari PyPI | Host instalasi DuckDB diblokir |
| `INSTALL ducklake;` | Install dari paket PyPI `duckdb-extension-ducklake` | `extensions.duckdb.org` diblokir |
| CSV dari `https://blobs.duckdb.org/nl_stations.csv` | File yang sama, dibaca dari `resources/` | `blobs.duckdb.org` diblokir |
