import pyarrow as pa
import pyarrow.parquet as pq
import os
import sys

if len(sys.argv) > 1:

    file_path = sys.argv[1]

    if os.path.exists(file_path):
        print(f"The path '{file_path}' exists. Exit")
    else:
        data = [
            pa.array([1, 2, 3], type=pa.int64()),
            pa.array(['A', 'B', 'C'], type=pa.string())
        ]

        schema = pa.schema([
            pa.field('col1', pa.int64()),
            pa.field('col2', pa.string())
        ])

        table = pa.Table.from_arrays(data, schema=schema)
        pq.write_table(table, file_path)
else:
    print("Argument - Apache Parquet file name needed")
