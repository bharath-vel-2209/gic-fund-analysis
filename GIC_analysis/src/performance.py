import sqlite3
import pandas as pd


def fund_mk_end(conn):
    """Create temp table T1 containing Fund_MV_end per symbol per month for each fund's  report
    :param conn:
    :return:

    """

    try:
        conn.execute("DROP TABLE IF EXISTS T1")
        conn.execute('''
        CREATE TEMP TABLE T1 AS 
        Select * from (
        Select e.* , 
        p.datetime ,  
        CAST((p.price * e.QUANTITY ) AS REAL) AS FUND_MV_END,
        p.SECURITY_IDENTIFIER, p.price as "INSTRUMENT_PRICE", 
        p.INSTRUMENT_TYPE,
        row_number() over (Partition by p.SECURITY_IDENTIFIER , e.REPORT_DATE  , e.FUND_NAME order  by p.DATETIME desc ) as rk
        from external_funds e 
        left join instrument_prices p on p.SECURITY_IDENTIFIER = e.SYMBOL
        where strftime('%Y-%m',p.DATETIME) = strftime('%Y-%m',e.REPORT_DATE)
        AND DATE(p.DATETIME) <=  DATE(e.REPORT_DATE)
        )
        where rk = 1 ;
        ''')
        print("Temp table T1 containing Fund_MV_end per symbol per month for each fund's  report has been  created")
        conn.commit()
        return pd.read_sql("SELECT * FROM T1 LIMIT 5", conn)
    except sqlite3.OperationalError as e:
        raise Exception(f"Couldn't execute SQL query:{e}")



def fund_mk_start(conn):
    """Create temp table T2 containing Fund_MV_start per symbol per month for each fund's report.

    :param conn:
    :return:
    """

    try:
        conn.execute("DROP TABLE IF EXISTS T2;")
        conn.execute('''
        CREATE TEMP TABLE T2 AS 
        Select * from (
        Select e.* , 
        p.datetime ,  
         CAST((p.price * e.QUANTITY ) AS REAL) AS FUND_MV_START,
        p.SECURITY_IDENTIFIER, p.price as "INSTRUMENT_PRICE", 
        p.INSTRUMENT_TYPE,
        row_number() over (Partition by p.SECURITY_IDENTIFIER , e.REPORT_DATE  , e.FUND_NAME order  by p.DATETIME ASC ) as rk
        from external_funds e 
        left join instrument_prices p on p.SECURITY_IDENTIFIER = e.SYMBOL
        where strftime('%Y-%m',p.DATETIME) = strftime('%Y-%m',e.REPORT_DATE)
        AND DATE(p.DATETIME) >=  DATE(e.REPORT_DATE,'start of month')
        )
        where rk = 1 ;
        ''')
        print("Temp table T2 containing Fund_MV_start per symbol per month for each fund's  report has been  created")
        conn.commit()
        return pd.read_sql("SELECT * FROM T2 LIMIT 5", conn)
    except sqlite3.OperationalError as e:
        raise Exception(f"Couldn't execute SQL query:{e}")



def best_fund_performance(conn):
    """
      Generate best performing fund and store the result in a table
    :param conn:
    :return:
    """
    try:
        conn.execute("DROP TABLE IF EXISTS MONTHLY_FUND_PERFORMANCE;")
        conn.execute('''
                    CREATE TABLE IF NOT EXISTS MONTHLY_FUND_PERFORMANCE AS 
                    WITH ranked_prices AS (
                    SELECT 
                        e.FUND_NAME,
                        e.REPORT_DATE,
                        e.SYMBOL,
                        e.QUANTITY,
		                e.[REALISED P/L] ,
                        p.DATETIME,
                        p.PRICE as Ref_Price,
                        e.PRICE AS Rep_Price,
                        p.SECURITY_IDENTIFIER,
                        p.INSTRUMENT_TYPE,
                        ROW_NUMBER() OVER (
                            PARTITION BY e.FUND_NAME, e.SYMBOL, e.REPORT_DATE
                            ORDER BY p.DATETIME DESC
                        ) AS rk_end,
                        ROW_NUMBER() OVER (
                            PARTITION BY e.FUND_NAME, e.SYMBOL, e.REPORT_DATE
                            ORDER BY p.DATETIME ASC
                        ) AS rk_start
                    FROM external_funds e
                    LEFT JOIN instrument_prices p
                    ON p.SECURITY_IDENTIFIER = e.SYMBOL
                    WHERE 
                        strftime('%Y-%m', p.DATETIME) = strftime('%Y-%m', e.REPORT_DATE)
                        AND DATE(p.DATETIME) >= DATE(e.REPORT_DATE, 'start of month')
                        AND DATE(p.DATETIME) <= DATE(e.REPORT_DATE)
                    ),
                    price_points AS (
                            SELECT x.* , 
                            CAST((PRICE_END * QUANTITY ) AS REAL) AS FUND_MV_END, 
                            CAST((PRICE_START * QUANTITY ) AS REAL) AS FUND_MV_START
                            FROM (
                                SELECT 
                                    FUND_NAME,
                                    SYMBOL,
                                    REPORT_DATE,
                            		QUANTITY,
                            		[REALISED P/L],
                                    MAX(CASE WHEN rk_end = 1 THEN Ref_Price END) AS PRICE_END,
                                    MAX(CASE WHEN rk_start = 1 THEN Ref_Price END) AS PRICE_START
                                FROM ranked_prices
                                GROUP BY FUND_NAME, SYMBOL, REPORT_DATE
                            	) x
                            )
                    Select "FUND_NAME", "MONTH" , "FUND_MV_END" , "FUND_MV_START" , "FUND_REALIZED_PL" ,  "RATE_OF_RETURN" from (
                        Select *  , ROW_NUMBER () OVER (PARTITION by MONTH ORDER BY Rate_of_Return DESC ) AS rk from (
                        SELECT 
                            t1.FUND_NAME,
                            strftime('%Y-%m', t1.REPORT_DATE) AS MONTH,
                            SUM(t1.FUND_MV_END) AS FUND_MV_END,
                            SUM(t1.FUND_MV_START) AS FUND_MV_START,
                            SUM(t1.[REALISED P/L]) AS FUND_REALIZED_PL,
                            ROUND(
                                (CAST (SUM(t1.FUND_MV_END) AS REAL ) - CAST(SUM(t1.FUND_MV_START) AS REAL ) + CAST(SUM(t1.[REALISED P/L]) AS REAL )
                                ) 
                                / CAST(SUM(t1.FUND_MV_START) AS REAL ),
                                4
                            ) * 100 AS RATE_OF_RETURN
					        from (
					        SELECT *  FROM price_points ) t1
	                    GROUP BY FUND_NAME, MONTH
                        ORDER BY MONTH, RATE_OF_RETURN DESC
	 
	                    )
	                )
	                where rk = 1

        ''')
        print("MONTHLY_FUND_PERFORMANCE table has been generated")
        conn.commit()
    except sqlite3.OperationalError as e:
        raise Exception(f"Couldn't execute SQL query:{e}")


def extract_best_fund_performance(conn,path):
    """
    Extract the best performing fund from the table to a csv file
    :param conn:
    :param path:
    :return:
    """
    try:
        df = pd.read_sql("Select * from MONTHLY_FUND_PERFORMANCE",conn)
        df.to_csv(f"{path}/best_fund_performance.csv",index=False)
        print("Best Fund Performance report written to CSV.")

    except  Exception as e:
        raise ValueError(f"Couldn't write Best Fund Performance analysis  to CSV:{e}")

if __name__ == "__main__":
    db_name = "/Users/vkbharathvel/PycharmProjects/GIC_Bharath_46136/GIC_analysis/db/GIC_Funds"
    conn = sqlite3.connect(db_name)
    best_fund_performance(conn)
    extract_best_fund_performance(conn, "/Users/vkbharathvel/PycharmProjects/GIC_Bharath_46136/GIC_analysis/output")
    conn.close()


