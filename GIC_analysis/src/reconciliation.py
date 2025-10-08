import sqlite3
import pandas as pd


def instrument_prices (conn):
    """
    Creates a Table  "instrument_prices" which is union of 'bond_prices' and 'equity_prices' with few transformations
    :param conn:
    :return:
    """
    try:

        cursor = conn.execute('''
        DROP TABLE IF EXISTS instrument_prices
        ''')
        bond_prices = pd.read_sql("SELECT * FROM bond_prices", conn)
        equity_prices = pd.read_sql("SELECT * FROM equity_prices", conn)

        bond_prices['DATETIME'] = pd.to_datetime(bond_prices.DATETIME)
        bond_prices['DATETIME'] = bond_prices['DATETIME'].dt.strftime('%Y-%m-%d')

        equity_prices['DATETIME'] = pd.to_datetime(equity_prices.DATETIME)
        equity_prices['DATETIME'] = equity_prices['DATETIME'].dt.strftime('%Y-%m-%d')

        bond_prices['INSTRUMENT_TYPE'] = 'BOND'
        equity_prices['INSTRUMENT_TYPE'] = 'EQUITY'

        bond_prices = bond_prices.rename(columns={'ISIN': 'SECURITY_IDENTIFIER'})
        equity_prices = equity_prices.rename(columns={'SYMBOL': 'SECURITY_IDENTIFIER'})

        bond_prices = bond_prices[['DATETIME', 'SECURITY_IDENTIFIER', 'PRICE', 'INSTRUMENT_TYPE']]
        equity_prices = equity_prices[['DATETIME', 'SECURITY_IDENTIFIER', 'PRICE', 'INSTRUMENT_TYPE']]

        combined = pd.concat([bond_prices, equity_prices], ignore_index=True)
        combined.to_sql('instrument_prices', conn, if_exists='replace', index=False)
        print("Instrument prices table created")
    except sqlite3.OperationalError as e:
        raise Exception(f"Couldnt execute SQL operation.:{e}")

def bond_prices(conn,bond_isin:str,eom_date):
    """
    Base Logic for fetching the `the price on EOM date` from the reference data

    :param conn:
    :param bond_isin:
    :param eom_date:
    :return bond_prices:
    """

    try:

        cursor = conn.execute(
            """
            With bond_latest_price as (
            Select  PRICE  from (
            Select p.* , row_number() over (Partition by p.ISIN order  by p.DATETIME desc ) as rk
            from bond_prices p
            where  p.DATETIME <= :eom_date and p.ISIN = :bond_isin 
            )
            Where rk = 1)
            Select * from bond_latest_price  

        """,
            {"eom_date":eom_date,"bond_isin":bond_isin})
        conn.commit()
        return cursor.fetchall()


    except sqlite3.OperationalError as e:
        raise Exception(f"Couldn't execute SQL query:{e}")

def price_analysis(conn):
    """
    Creates a table "price_analysis" which contains the price reconciliation analysis that shows the difference between `the price on EOM date` from the reference data vs `the price` in the fund report.
    :param conn:
    :return:
    """

    try:
        cursor = conn.execute('''
        DROP TABLE IF EXISTS PRICE_ANALYSIS
        ''')
        cursor = conn.execute("""
        
        CREATE TABLE  IF NOT EXISTS PRICE_ANALYSIS AS 
        Select  REPORT_DATE,FUND_NAME,INSTRUMENT_TYPE , SECURITY_IDENTIFIER , [SECURITY NAME],EOM_PRICE,PRICE AS "REPORTED_PRICE",PRICE_DIFFERENCE from (
            SELECT e.* , p.datetime , p.SECURITY_IDENTIFIER , p.PRICE AS "EOM_PRICE", p.INSTRUMENT_TYPE,(p.PRICE - e.PRICE) AS PRICE_DIFFERENCE,
            row_number() over (Partition by p.SECURITY_IDENTIFIER , e.REPORT_DATE  , e.FUND_NAME order  by p.DATETIME desc ) as rk
            from external_funds e 
            Left join instrument_prices p on p.SECURITY_IDENTIFIER = e.SYMBOL AND DATE(p.DATETIME) <=  DATE(e.REPORT_DATE)
            )
            WHERE  rk = 1  AND INSTRUMENT_TYPE IN ('BOND','EQUITY')
        
        """)
        print("PRICE_ANALYSIS Table created")

    except sqlite3.OperationalError as e:
        raise Exception(f"Couldnt execute SQL query:{e}")


def export_price_analysis(conn,path):
    """
    Exports the price analysis table into a CSV file.
    :param conn:
    :param path:
    :return:
    """
    try:
        df = pd.read_sql("Select * from PRICE_ANALYSIS", conn)
        df.to_csv(f"{path}/price_reconciliation_analysis.csv", index=False)
        print("Price analysis report written to CSV.")
    except Exception as e:
        raise Exception(f"Couldn't write Price analysis report to CSV:{e}")




if __name__ == "__main__":
    db_name = "/Users/vkbharathvel/PycharmProjects/GIC_Bharath_46136/GIC_analysis/db/GIC_Funds"
    conn = sqlite3.connect(db_name)
    instrument_prices(conn)
    price_analysis(conn)
    export_price_analysis(conn, "/Users/vkbharathvel/PycharmProjects/GIC_Bharath_46136/GIC_analysis/output")
    conn.close()





