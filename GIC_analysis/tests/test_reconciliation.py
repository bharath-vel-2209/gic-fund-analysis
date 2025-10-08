import pytest
import sqlite3
import os
import pandas as pd

from GIC_analysis.src.reconciliation import bond_prices, instrument_prices, price_analysis, export_price_analysis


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


def test_instrument_prices_creation (funds_conn):
    """Test the creation of  "instrument_prices" Table along with the  Columns Names """

    instrument_prices(funds_conn)
    df = pd.read_sql("SELECT * FROM instrument_prices LIMIT 1", funds_conn)
    expected_columns = {"DATETIME", "SECURITY_IDENTIFIER", "PRICE", "INSTRUMENT_TYPE"}
    assert set(df.columns) == expected_columns , "Mismatch between expected columns and actual columns"

def test_instrument_prices_instrument_type_check (funds_conn):
    """ Test the Distinct Instrument Types of the "instrument_prices" table."""

    instrument_prices(funds_conn)
    actual_output = [row[0] for row in funds_conn.execute("SELECT DISTINCT INSTRUMENT_TYPE FROM instrument_prices").fetchall()]
    expected_output = ["BOND","EQUITY"]
    assert actual_output == expected_output , "Bond and Equity are the only expected values"


def test_bond_prices_df(funds_conn):
    """Test the logic of fetching `the price on EOM date` from the reference data  """

    actual_price = bond_prices(funds_conn,'GB00B73ZYW09','2022-01-31')
    expected_price = 425
    assert actual_price != expected_price , "Mismatch between expected price and actual price"


def test_price_analysis_table_creation (funds_conn):
    """Test the creation of  "price_analysis" Table along with the  Columns Names """

    price_analysis(funds_conn)
    df = pd.read_sql("SELECT * FROM price_analysis LIMIT 1", funds_conn)
    expected_columns = {"REPORT_DATE","FUND_NAME","INSTRUMENT_TYPE","SECURITY_IDENTIFIER","SECURITY NAME","EOM_PRICE","REPORTED_PRICE","PRICE_DIFFERENCE"}
    assert set(df.columns) == expected_columns , "Mismatch between expected columns and actual columns"



@pytest.mark.parametrize(
    "symbol,date_reported",
    [
        ("VRTX","2022-10-31"),
        ("NVR","2022-10-31"),
        ("SJM","2023-06-30"),
        ("CCL","2022-10-31"),
        ("ABBV","2022-09-30")


    ]
)
def test_eom_prices(funds_conn,symbol,date_reported):
    """ Test the logic of fetching "EOM prices" from the reference data  """
    expected_result = funds_conn.execute("SELECT SECURITY_IDENTIFIER , PRICE FROM instrument_prices where SECURITY_IDENTIFIER = :symbol and DATETIME <= :date_reported  order by DATETIME desc limit 1 ", {"symbol" : symbol, "date_reported" : date_reported })
    row = expected_result.fetchall()
    actual_result = funds_conn.execute("SELECT SECURITY_IDENTIFIER , EOM_PRICE FROM PRICE_ANALYSIS WHERE SECURITY_IDENTIFIER = :symbol AND  REPORT_DATE = :date_reported",{"symbol" : symbol, "date_reported" : date_reported }).fetchall()[0]

    assert row[0] == actual_result , f"Mismatch found for {symbol}  on  {date_reported} between expected and actual prices."



def test_price_analysis_difference_calculation (funds_conn):
    """ Test the Logic behind the "PRICE_DIFFERENCE" column from price_analysis Table   """

    df = pd.read_sql("SELECT EOM_PRICE, REPORTED_PRICE, PRICE_DIFFERENCE FROM price_analysis LIMIT 5", funds_conn)
    for _,row in df.iterrows():
        expected_diff = row['EOM_PRICE'] - row['REPORTED_PRICE']
        assert abs(row['PRICE_DIFFERENCE'] - expected_diff) < 0.001 , f"Mismatch in PRICE_DIFFERENCE for record {row} "

def test_export_price_analysis(funds_conn,temp_output_path):
    """ Test the output of  "export_price_analysis" function from reconciliation.py """

    price_analysis(funds_conn)
    export_price_analysis(funds_conn,temp_output_path)
    csv_files = list(temp_output_path.glob("*.csv"))
    csv_file = csv_files[0]
    assert csv_file.suffix == ".csv" , "File should be .csv"

    assert csv_file.stat().st_size > 0 , "Generated CSV file should not be  empty"

    df = pd.read_csv(csv_file)
    expected_columns = {
        "REPORT_DATE", "FUND_NAME", "INSTRUMENT_TYPE",
        "SECURITY_IDENTIFIER", "SECURITY NAME",
        "EOM_PRICE", "REPORTED_PRICE", "PRICE_DIFFERENCE"
    }
    assert set(df.columns) == expected_columns, "Unexpected columns in CSV file"




