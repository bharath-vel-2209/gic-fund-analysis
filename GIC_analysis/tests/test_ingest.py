import tempfile
import os
import pytest
import sqlite3
import pandas as pd
from pathlib import Path

from GIC_analysis.src.ingest import ingest, extract_metadata_fund_name, extract_metadata_report_date, \
    ingest_with_metadata, ingest_directory


@pytest.fixture
def db_conn(tmp_path):
    """Provide an in-memory SQLite connection for tests."""

    db_file = tmp_path / "test_funds.db"
    conn = sqlite3.connect(db_file)
    yield conn
    conn.close()

@pytest.fixture
def funds_conn(tmp_path):
    """Provide an  SQLite connection for "GIC_Funds" Database."""

    db_name = "/Users/vkbharathvel/PycharmProjects/GIC_Bharath_46136/GIC_analysis/db/GIC_Funds"
    db_file = os.path.join(db_name)
    conn = sqlite3.connect(db_file)
    yield conn
    conn.close()

@pytest.fixture
def sample_df():
    """Provide a sample dataframe for testing."""

    data = [['Equities', 'TAP', 'Molson Coors Beverage Company', "", '53.95', '9085.935468318972', '5440.2398212106245',
             '490186.2185158086']]
    data_1 = [
        [
            'Equities', 'FICO', 'Fair Isaac',"", '598.58', '80471.52947066954', '57132.656614420266', '48168648.11055338'
        ]
    ]
    columns_1 = ["FINANCIAL TYPE", "SYMBOL", "SECURITY NAME", "ISIN", "PRICE", "QUANTITY", "REALISED P/L", "MARKET VALUE"]
    columns_2 = ["FINANCIAL TYPE", "SYMBOL", "SECURITY NAME", "SEDOL", "PRICE", "QUANTITY", "REALISED P/L",
                 "MARKET VALUE"]
    df_isin = pd.DataFrame(data, columns=columns_1)
    df_sedol = pd.DataFrame(data_1, columns=columns_2)
    return df_isin , df_sedol


def test_ingest_insert_row(db_conn,sample_df):
    """Test that ingest inserts at least one row into the DB."""

    db_conn.execute("DROP TABLE IF EXISTS external_fund")
    ingest(sample_df[0],db_conn)
    row_count = db_conn.execute("SELECT count(*) FROM external_fund").fetchone()
    assert  row_count[0] >= 1




@pytest.mark.parametrize(
    "filename, fund_name, date_reported",
    [
        ("Applebead.28-02-2023 breakdown.csv","Applebead", "2023-02-28"),
        ("Belaware.28_02_2023.csv","Belaware", "2023-02-28"),
        ("Fund Whitestone.31-07-2023 - details.csv", "Whitestone","2023-07-31"),
        ("Leeder.01_31_2023.csv","Leeder", "2023-01-31"),
        ("Magnum.28-02-2023.csv","Magnum", "2023-02-28"),
        ("mend-report Wallington.28_02_2023.csv","Wallington", "2023-02-28"),
        ("Report-of-Gohen.01-31-2023.csv","Gohen", "2023-01-31"),
        ("rpt-Catalysm.2022-08-31.csv","Catalysm", "2022-08-31"),
        ("TT_monthly_Trustmind.20220831.csv","Trustmind","2022-08-31"),
        ("Virtous.01-31-2023 - securities.csv", "Virtous", "2023-01-31")




    ]
)
def test_extract_metadata(filename, fund_name,date_reported):
    """ Test that checks the extract_metadata_report_date and extract_metadata_fund_name functions  from ingest.py"""

    f_name = extract_metadata_fund_name(filename)
    report_date = extract_metadata_report_date(filename)
    assert f_name   == fund_name
    assert report_date == date_reported



def test_failure_extract_report_date():
    """ Test checks the failure scenario in extract_metadata_report_date functions from ingest.py """
    with pytest.raises(ValueError):
        extract_metadata_report_date("Virtous.01/31/2023 - securities.csv")

def test_failure_extract_fund_name():
    """ Test checks the failure scenario in extract_metadata_fund_name functions from ingest.py """
    with pytest.raises(ValueError):
        extract_metadata_fund_name("monthly_WhiteLotus.2022-08-31.csv")



def test_ingest_with_metadata(db_conn,sample_df):
    """ Test that checks the ingest_with_metadata function from ingest.py """

    db_conn.execute("DROP TABLE IF EXISTS external_funds")
    ingest_with_metadata("external_funds", sample_df[0], "Applebead.28-02-2023 breakdown.csv", db_conn)
    row_count = db_conn.execute("SELECT count(*) FROM external_funds").fetchone()
    row = db_conn.execute("SELECT FUND_NAME, REPORT_DATE FROM external_funds").fetchone()
    assert row_count[0] >= 1
    assert row[0] == "Applebead"
    assert row[1] == "2023-02-28"


def test_ingest_with_metadata_SEDOL(db_conn,sample_df):
    """ Test that checks the function ingest_with_metadata for the files which has 'SEDOL' column """

    db_conn.execute("DROP TABLE IF EXISTS external_funds")
    ingest_with_metadata("external_funds", sample_df[1], "Applebead.28-02-2023 breakdown.csv", db_conn)
    row_count = db_conn.execute("SELECT count(*) FROM external_funds").fetchone()
    row = db_conn.execute("SELECT FUND_NAME, REPORT_DATE FROM external_funds").fetchone()
    column_names = ["FINANCIAL TYPE", "SYMBOL", "SECURITY NAME", "SEDOL", "PRICE", "QUANTITY", "REALISED P/L",
                 "MARKET VALUE","FUND_NAME","REPORT_DATE","ISIN"]
    assert row_count[0] >= 1
    assert row[0] == "Applebead"
    assert row[1] == "2023-02-28"
    assert sample_df[1].columns.tolist() == column_names

def test_ingest_with_metadata_ISIN(db_conn,sample_df):
    """ Test that checks the function ingest_with_metadata for the files which has 'ISIN' column """

    db_conn.execute("DROP TABLE IF EXISTS external_funds")
    ingest_with_metadata("external_funds", sample_df[0], "Magnum.28-02-2023.csv", db_conn)
    row_count = db_conn.execute("SELECT count(*) FROM external_funds").fetchone()
    row = db_conn.execute("SELECT FUND_NAME, REPORT_DATE FROM external_funds").fetchone()
    column_names = ["FINANCIAL TYPE", "SYMBOL", "SECURITY NAME", "ISIN", "PRICE", "QUANTITY", "REALISED P/L",
                 "MARKET VALUE","FUND_NAME","REPORT_DATE","SEDOL"]
    assert row_count[0] >= 1
    assert row[0] == "Magnum"
    assert row[1] == "2023-02-28"
    assert sample_df[0].columns.tolist() == column_names



def test_ingest_with_metadata_data_integrity(db_conn,sample_df):
    """ Test that checks the data_integrity for the ingest_with_metadata function from ingest.py """

    db_conn.execute("DROP TABLE IF EXISTS external_funds")
    ingest_with_metadata("external_funds", sample_df[0], "Applebead.2023-02-28.csv", db_conn)

    row = db_conn.execute("SELECT SYMBOL, PRICE, QUANTITY,ISIN FROM external_funds").fetchone()
    assert row == ("TAP", "53.95", "9085.935468318972","")


def test_ingest_with_metadata_invalid_file(db_conn,sample_df):
    """ Test that checks the invalid file format scenario  for ingest_with_metadata from ingest.py """

    with pytest.raises(ValueError,match="Fund-Nippon not found in predefined fund list"):
        ingest_with_metadata("external_funds", sample_df, "Nippon.28-02-2023 breakdown.csv", db_conn)

def test_ingest_with_directory(sample_df,db_conn):
    """ Test that checks the ingest_with_directory from ingest.py """

    db_conn.execute("DROP TABLE IF EXISTS external_funds")
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        sample_df[0].to_csv(tmp_path / "Applebead.28-02-2023 breakdown.csv", index=False)
        sample_df[1].to_csv(tmp_path / "Magnum.31-12-2022.csv", index=False)
        ingest_directory(tmp_path,db_conn,"external_funds")
        row_count = db_conn.execute("SELECT count(*) FROM external_funds").fetchone()
        row_1 = db_conn.execute("SELECT distinct(FUND_NAME) FROM external_funds").fetchone()
        assert row_count[0] >= 1
        assert row_1[0] in ["Applebead","Magnum"]

def test_ingest_of_csv_file(sample_df,db_conn):
    """ Test checks ingest of  csv,txt files from the directory "external_funds"  using ingest_with_directory from ingest.py  """

    db_conn.execute("DROP TABLE IF EXISTS external_funds")
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        sample_df[0].to_csv(tmp_path / "Applebead.28-02-2023 breakdown.csv", index=False)
        sample_df[1].to_csv(tmp_path / "Magnum.31-12-2022.csv", index=False)
        sample_df[1].to_csv(tmp_path / "Leeder.28_02_2023.text", index=False)
        processed, skipped = ingest_directory(tmp_path, db_conn, "external_funds")
        assert "Applebead.28-02-2023 breakdown.csv" in processed
        assert "Magnum.31-12-2022.csv" in processed
        assert "Leeder.28_02_2023.text" in skipped

def test_fund_name(funds_conn):
    """ Test checks the distinct fund_names post the data ingestion  """

    expected_fund_names = ["Whitestone", "Wallington", "Catalysm", "Belaware", "Gohen", "Applebead", "Magnum", "Trustmind",
                   "Leeder", "Virtous"]
    actual_fund_names = [row[0] for row in funds_conn.execute("SELECT  distinct FUND_NAME FROM external_funds").fetchall()]

    assert sorted(expected_fund_names) == sorted(actual_fund_names)
















