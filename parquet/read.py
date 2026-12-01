import pyarrow.parquet as pq

import os
import sys

if len(sys.argv) > 1:

    file_path = sys.argv[1]

    if os.path.exists(file_path):
        table = pq.read_table(file_path)
        df = table.to_pandas() # Convert to Pandas DataFrame
        print(df)
    else:
        print(f"File {file_path} does not exist. Exit")
else:
    print("Argument - Apache Parquet file name needed")
