import sqlite3
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta
import json

DB_PATH = 'online_retail.db'
OUTPUT_CSV = 'dashboard_data.csv'
OUTPUT_JSON = 'dashboard_data.json'
TABLE = 'online_retail'
CURRENCY = 'GBP'  # Assumption based on common dataset usage


def load_connection():
    return sqlite3.connect(DB_PATH)


def get_daily_revenue(conn):
    query = f"""
        SELECT DATE(InvoiceDate) as date,
               SUM(Quantity * UnitPrice) as revenue
        FROM {TABLE}
        WHERE InvoiceDate IS NOT NULL
        GROUP BY DATE(InvoiceDate)
        ORDER BY DATE(InvoiceDate)
    """
    df = pd.read_sql_query(query, conn, parse_dates=['date'])
    df['revenue'] = df['revenue'].fillna(0)
    df['running_total'] = df['revenue'].cumsum()
    return df


def get_country_revenue_last_year(conn, max_date):
    last_year_start = max_date - timedelta(days=365)
    query = f"""
        SELECT Country as country,
               SUM(Quantity * UnitPrice) as revenue
        FROM {TABLE}
        WHERE DATE(InvoiceDate) BETWEEN ? AND ?
        GROUP BY Country
        HAVING revenue > 0
        ORDER BY revenue DESC
    """
    df = pd.read_sql_query(query, conn, params=[last_year_start.date(), max_date.date()])
    df['revenue'] = df['revenue'].fillna(0)
    return df, last_year_start


def build_long_csv(daily_df, country_df, last_year_start, max_date):
    daily_part = daily_df[['date', 'revenue', 'running_total']].copy()
    daily_part['dataset_type'] = 'daily'
    daily_part['country'] = ''

    country_part = country_df[['country', 'revenue']].copy()
    country_part['dataset_type'] = 'country_last_year'
    country_part['date'] = ''
    country_part['running_total'] = ''

    combined = pd.concat([
        daily_part[['dataset_type', 'date', 'country', 'revenue', 'running_total']],
        country_part[['dataset_type', 'date', 'country', 'revenue', 'running_total']]
    ], ignore_index=True)

    combined.to_csv(OUTPUT_CSV, index=False)

    json_payload = {
        'generated_at': datetime.utcnow().isoformat() + 'Z',
        'currency': CURRENCY,
        'lastDate': max_date.date().isoformat(),
        'lastYearStart': last_year_start.date().isoformat(),
        'timeSeries': [
            {
                'date': d.date().isoformat(),
                'revenue': float(r),
                'running_total': float(rt)
            }
            for d, r, rt in zip(daily_df['date'], daily_df['revenue'], daily_df['running_total'])
        ],
        'countrySalesLastYear': [
            {
                'country': row.country,
                'revenue': float(row.revenue)
            }
            for row in country_df.itertuples()
        ]
    }

    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(json_payload, f, ensure_ascii=False, indent=2)

    return OUTPUT_CSV, OUTPUT_JSON


def main():
    if not Path(DB_PATH).exists():
        raise SystemExit(f'Database not found: {DB_PATH}. Run csv_to_sqlite.py first.')

    with load_connection() as conn:
        daily_df = get_daily_revenue(conn)
        if daily_df.empty:
            raise SystemExit('No daily revenue data found.')
        max_date = daily_df['date'].max()
        country_df, last_year_start = get_country_revenue_last_year(conn, max_date)

    csv_path, json_path = build_long_csv(daily_df, country_df, last_year_start, max_date)
    print(f'Wrote aggregated CSV -> {csv_path}')
    print(f'Wrote aggregated JSON -> {json_path}')


if __name__ == '__main__':
    main()
