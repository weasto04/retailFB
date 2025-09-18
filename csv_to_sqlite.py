import pandas as pd
import sqlite3

# File paths
csv_file = 'Online_Retail.csv'
db_file = 'online_retail.db'
table_name = 'online_retail'

# Read CSV into DataFrame
print('Reading CSV file...')
df = pd.read_csv(csv_file, encoding='ISO-8859-1')

# Connect to SQLite database (it will be created if it doesn't exist)
print('Connecting to SQLite database...')
conn = sqlite3.connect(db_file)

# Write the DataFrame to SQLite as a new table
print(f'Writing data to table "{table_name}"...')
df.to_sql(table_name, conn, if_exists='replace', index=False)

print('Done!')
conn.close()
