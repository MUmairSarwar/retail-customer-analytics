import sqlite3

import pandas as pd
import pytest

from src.clean import clean_transactions
from src.pipeline import build_database, build_summary_tables
from src.warehouse import export_marts, reconcile


def fixture_data():
    rows = [
        ['1','A','Old description',2,'2011-01-01',5,1,'UK'],
        ['2','A','New description',3,'2011-02-01',5,1,'UK'],
        ['C3','A','Old description',-1,'2011-02-02',5,1,'UK'],
        ['C4','B','Return only',-2,'2011-03-31',4,None,'France'],
        ['5','A','New description',1,'2011-02-02',5,2,'UK'],
        ['6','A','New description',1,'2011-03-31',5,3,'UK'],
    ]
    return clean_transactions(pd.DataFrame(rows, columns=['InvoiceNo','StockCode','Description','Quantity','InvoiceDate','UnitPrice','CustomerID','Country']))


def build(tmp_path):
    data = fixture_data()
    tables = build_summary_tables(data)
    db = tmp_path / 'test.db'
    build_database(data, tables, db)
    return data, tables, db


def test_description_changes_do_not_multiply_returns(tmp_path):
    data, tables, db = build(tmp_path)
    products = tables['product_kpis'].set_index('stock_code')
    assert products.loc['A','sold_units'] == 7
    assert products.loc['A','return_units'] == 1
    assert products.loc['A','return_unit_rate'] == 1/8
    assert products.loc['B','return_value'] == 8
    assert all(reconcile(data, tables, db)['checks'].values())


def test_reconciliation_rejects_damaged_mart(tmp_path):
    data, tables, db = build(tmp_path)
    tables['product_kpis'].loc[0, 'return_value'] += 1
    with pytest.raises(ValueError, match='Reconciliation failed'):
        reconcile(data, tables, db)


def test_star_join_preserves_grain_and_unknown_member(tmp_path):
    data, _, db = build(tmp_path)
    with sqlite3.connect(db) as conn:
        assert conn.execute('PRAGMA foreign_key_check').fetchall() == []
        assert conn.execute('SELECT COUNT(*) FROM fact_transaction JOIN dim_customer USING(customer_key) JOIN dim_product USING(product_key) JOIN dim_date USING(date_key) JOIN dim_country USING(country_key)').fetchone()[0] == len(data)
        assert conn.execute("SELECT COUNT(*) FROM fact_transaction WHERE customer_key='Unknown'").fetchone()[0] == 1


def test_cohort_zero_vs_unobserved_and_management(tmp_path):
    _, _, db = build(tmp_path)
    marts = export_marts(db, tmp_path)
    cohorts = marts['cohort_retention']
    jan = cohorts[cohorts.cohort_month.eq('2011-01')]
    assert jan.retention_rate.tolist() == [1,1,0]
    assert jan.month_index.tolist() == [0,1,2]
    assert not cohorts.year_month.gt('2011-03').any()
    management = marts['monthly_management']
    assert management.return_value.sum() == 13
    assert management.revenue.sum() == 35
    assert management.iloc[1].revenue_mom_change == 1
    assert not management.is_partial_month.any()


def test_partial_month_growth_is_withheld(tmp_path):
    data = fixture_data()
    data.loc[data.invoice_date.eq('2011-03-31'), 'invoice_date'] = pd.Timestamp('2011-03-09')
    db = tmp_path / 'test.db'
    build_database(data, build_summary_tables(data), db)
    marts = export_marts(db, tmp_path)
    assert marts['monthly_management'].iloc[-1].is_partial_month == 1
    assert pd.isna(marts['monthly_management'].iloc[-1].revenue_mom_change)
    assert marts['cohort_retention'].query("year_month == '2011-03'").is_partial_month.eq(1).all()


def test_business_queries_execute(tmp_path):
    from src.paths import ROOT
    _, _, db = build(tmp_path)
    with sqlite3.connect(db) as conn:
        for query in (ROOT / 'sql/business_queries.sql').read_text().split(';'):
            if query.strip():
                conn.execute(query).fetchall()


def test_return_only_month_survives_summary():
    data = fixture_data().iloc[:4]
    tables = build_summary_tables(data)
    assert tables['monthly_kpis'].query("year_month == '2011-03'").return_value.iloc[0] == 8
    assert tables['country_kpis'].query("country == 'France'").return_value.iloc[0] == 8

def test_missing_country_remains_in_reconciliation(tmp_path):
    data = fixture_data()
    data.loc[0, 'country'] = pd.NA
    tables = build_summary_tables(data)
    db = tmp_path / 'missing.db'
    build_database(data, tables, db)
    assert tables['country_kpis'].query("country == 'Unknown'").revenue.iloc[0] == 10
    assert all(reconcile(data, tables, db)['checks'].values())
