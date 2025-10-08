import sys
from typing import Any

import pandas as pd
import sqlite3
import re
from datetime import datetime
import os








def ingest(df, conn) -> None:
    """
    Ingests a dataframe into a SQLite database
    """
    # df.to_sql("external_fund", conn, if_exists="append", index=False)
    df.to_sql("external_fund", conn, if_exists="append", index=False)


def extract_metadata_fund_name(file_name: str):
    """
    Extracts metadata from a filename i.e Fund_Name
    :param file_name:
    :return Fund_Name:
    """

    fund_houses = ["Whitestone", "Wallington", "Catalysm", "Belaware", "Gohen", "Applebead", "Magnum", "Trustmind",
                   "Leeder", "Virtous"]

    fund_filename = file_name.split(".")[0]
    for fund in fund_houses:
        if re.search(fund, fund_filename, re.IGNORECASE):
            return fund
    raise ValueError(f"Fund-{fund_filename} not found in predefined fund list")




def extract_metadata_report_date(file_name: str):
    """
    Extracts metadata from a filename i.e Report_Date
    :param file_name:
    :return Report_Date:
    """

    date_formats = ["%d-%m-%Y", "%m-%d-%Y", "%Y-%m-%d", "%Y%m%d"]
    date_pattern = [r"(\d{2}[-]\d{2}[-]\d{4})", r"(\d{4}-\d{2}-\d{2})", r"(\d{8})"]
    combined_pattern = "|".join(date_pattern)

    try:
        date_split = file_name.split(".")[1]
        date_str = date_split.replace("_", "-")
        date_filename = re.search(combined_pattern, date_str).group(0)
        for f in date_formats:
            try:
                return datetime.strptime(date_filename, f).strftime("%Y-%m-%d")
            except ValueError:
                continue
    except Exception as e :
        raise ValueError(f"Could not extract report_date from filename {file_name} : {e}")



def ingest_with_metadata(tablename:str,df, filename:str, conn) -> None:
    """
    Ingests a dataframe into a SQLite database  as a Table with metadata i.e "Fund Name" and "Date of Report"
    :param tablename:
    :param df:
    :param filename:
    :param conn:
    :return:
    """
    try:
        fund_name = extract_metadata_fund_name(filename)
        report_date = extract_metadata_report_date(filename)
        df["FUND_NAME"] = fund_name
        df["REPORT_DATE"] = report_date
        if "SEDOL" not in df.columns:
            df["SEDOL"] = None
        if "ISIN" not in df.columns:
            df["ISIN"] = None
        df = df[["FINANCIAL TYPE", "SYMBOL", "SECURITY NAME", "SEDOL","ISIN", "PRICE", "QUANTITY", "REALISED P/L",
                 "MARKET VALUE","FUND_NAME","REPORT_DATE"]]
        df.to_sql(tablename, conn, if_exists="append", index=False)
        # print(f"Successfully ingested data for {filename}")
    except Exception as e :
        raise ValueError(f"Failure in loading the data to the DB  : {e}")


def ingest_directory(directory_path,conn,table_name) :
    """
    Ingests a directory of csv files  into a SQLite database
    :param directory_path:
    :param conn:
    :param table_name:
    :return:
    """
    skipped_files = []
    processed_files = []

    try:
        conn.execute("DROP TABLE IF EXISTS external_funds")
        for file in os.listdir(directory_path):
            if file.endswith(".csv"):
                processed_files.append(file)
                dataframe = pd.read_csv(os.path.join(directory_path,file))
                ingest_with_metadata(tablename=table_name, df=dataframe, filename=file, conn=conn)
            else:
                skipped_files.append(file)
                continue
        return processed_files , skipped_files

    except Exception as e :
        raise ValueError(f"Could not ingest files to database: {e}")

if __name__ == "__main__":
    print("Starting ingest")
    d_path = "/Users/vkbharathvel/PycharmProjects/GIC_Bharath_46136/GIC_analysis/data/external-funds"
    db_name = "/Users/vkbharathvel/PycharmProjects/GIC_Bharath_46136/GIC_analysis/db/GIC_Funds"
    conn = sqlite3.connect(db_name)
    ingest_directory(directory_path =os.path.abspath(d_path), conn = conn, table_name = "external_funds")
    conn.close()




