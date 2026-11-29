"""SQLite dimensional model, SQL marts and fail-fast reconciliation."""
import hashlib
import json
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

from src.paths import ROOT


def create_warehouse(connection: sqlite3.Connection) -> None:
    connection.executescript((ROOT / 'sql/warehouse.sql').read_text())
    if connection.execute('PRAGMA foreign_key_check').fetchall():
        raise ValueError('Warehouse contains orphan dimension keys')


def export_marts(database: Path, output: Path) -> dict[str, pd.DataFrame]:
    with sqlite3.connect(database) as conn:
        marts = {name: pd.read_sql_query((ROOT / 'sql' / f'{query}.sql').read_text(), conn)
                 for name, query in [('cohort_retention', 'cohort_retention'),
                                     ('monthly_management', 'monthly_management')]}
        for name, frame in marts.items():
            frame.to_csv(output / f'{name}.csv', index=False)
        export_dir = output / 'powerbi'
        export_dir.mkdir(exist_ok=True)
        for name in ['dim_customer', 'dim_product', 'dim_country', 'dim_date', 'fact_transaction']:
            pd.read_sql_query(f'SELECT * FROM {name}', conn).to_csv(export_dir / f'{name}.csv', index=False)
    return marts


def reconcile(data: pd.DataFrame, tables: dict, database: Path) -> dict:
    sales = float(data.loc[data.is_valid_sale, 'line_value'].sum())
    returns = float(-data.loc[data.is_cancellation & data.line_value.lt(0), 'line_value'].sum())
    checks = {}
    with sqlite3.connect(database) as conn:
        checks['source_to_fact_rows'] = conn.execute('SELECT COUNT(*) FROM fact_transaction').fetchone()[0] == len(data)
        checks['foreign_keys'] = not conn.execute('PRAGMA foreign_key_check').fetchall()
        fact_sales, fact_returns = conn.execute('SELECT SUM(CASE WHEN is_valid_sale=1 THEN line_value ELSE 0 END), SUM(CASE WHEN is_return=1 THEN -line_value ELSE 0 END) FROM fact_transaction').fetchone()
        checks['fact_sales'] = bool(np.isclose(sales, fact_sales or 0, rtol=0, atol=0.01))
        checks['fact_returns'] = bool(np.isclose(returns, fact_returns or 0, rtol=0, atol=0.01))
    for name in ['monthly_kpis', 'country_kpis', 'product_kpis']:
        checks[f'{name}_sales'] = bool(np.isclose(tables[name].revenue.sum(), sales, rtol=0, atol=0.01))
        checks[f'{name}_returns'] = bool(np.isclose(tables[name].return_value.sum(), returns, rtol=0, atol=0.01))
    checks['product_grain'] = bool(tables['product_kpis'].stock_code.is_unique)
    if not all(checks.values()):
        raise ValueError(f'Reconciliation failed: {checks}')
    return {'checks': checks, 'sales_gbp': sales, 'cancellations_gbp': returns,
            'source_rows': len(data), 'duplicate_source_rows_retained': int(data.duplicated().sum()),
            'invalid_date_rows': int(data.invoice_date.isna().sum()),
            'missing_customer_rows': int(data.customer_id.isna().sum())}


def write_manifest(raw: Path, output: Path, quality: dict) -> None:
    import importlib.metadata
    import platform
    with raw.open('rb') as source:
        digest = hashlib.file_digest(source, 'sha256').hexdigest()
    manifest = {'source_sha256': digest,
                'python': platform.python_version(),
                'packages': {name: importlib.metadata.version(name) for name in ['pandas', 'numpy', 'openpyxl', 'matplotlib', 'streamlit']},
                'quality': quality}
    (output / 'validation.json').write_text(json.dumps(manifest, indent=2) + '\n')
