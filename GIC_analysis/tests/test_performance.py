import pytest
import sqlite3
import os
import pandas as pd

from GIC_analysis.src.performance import best_fund_performance, fund_mk_end, fund_mk_start, \
    extract_best_fund_performance


@pytest.fixture
def funds_conn(tmp_path):
    """Provide an in-memory SQLite connection for tests."""
    
    db_name = "/Users/vkbharathvel/PycharmProjects/GIC_Bharath_46136/GIC_analysis/db/GIC_Funds"
    db_file = os.path.join(db_name)
    conn = sqlite3.connect(db_file)
    yield conn
    conn.close()

@pytest.fixture
def temp_output_path(tmp_path):
    """Temporary directory for test CSV output."""

    return tmp_path




def test_fund_mk_end(funds_conn):
    """ Test the creation of  temp table T1 containing Fund_MV_end per symbol per month for each fund's  report """

    df = fund_mk_end(funds_conn)
    assert not df.empty , "T1 should not be empty"
    assert "FUND_MV_END" in df.columns , "Missing 'FUND_MV_END' column"

def test_fund_mk_start(funds_conn):
    """ Test the creation of  temp table T2 containing Fund_MV_start per symbol per month for each fund's  report """

    df = fund_mk_start(funds_conn)
    assert not df.empty , "T2 should not be empty"
    assert "FUND_MV_START" in df.columns , "Missing 'FUND_MV_START' column"

def test_best_fund_performance_creation(funds_conn,temp_output_path):
    """ Test the creation of  MONTHLY_FUND_PERFORMANCE table """

    best_fund_performance(funds_conn)
    df = pd.read_sql("SELECT * FROM MONTHLY_FUND_PERFORMANCE", funds_conn)
    assert not df.empty , "No Data generated in MONTHLY_FUND_PERFORMANCE"
    assert "RATE_OF_RETURN" in df.columns , "Missing 'RATE_OF_RETURN' column"



def test_one_fund_per_month(funds_conn):
    """ Test whether each month have only one best performing fund """

    df = pd.read_sql("SELECT MONTH , COUNT(*) AS CNT FROM MONTHLY_FUND_PERFORMANCE GROUP BY 1", funds_conn)
    assert all(df["CNT"] == 1) , "Duplicate top funds per month"


def test_extract_best_fund_performance(funds_conn,temp_output_path):
    """ Test the 'extract_best_fund_performance' function from performance.py """

    best_fund_performance(funds_conn)
    extract_best_fund_performance(funds_conn,temp_output_path)
    csv_file = list(temp_output_path.glob("*.csv"))
    assert csv_file[0].suffix == ".csv" , "File should be .csv"
    assert csv_file[0].stat().st_size > 0, "File should not be empty"
    df = pd.read_csv(csv_file[0])
    expected_columns = ["FUND_NAME","MONTH","FUND_MV_END","FUND_MV_START","FUND_REALIZED_PL","RATE_OF_RETURN"]
    assert df.columns.to_list() == expected_columns, "Columns should be the same"









