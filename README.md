# Fund Performance & Price Reconciliation — Case Study Solution

## Overview

This project implements an investment fund analysis pipeline using **Python** and **SQLite**. It performs the following key tasks:

1. **Data ingestion** from CSV files into a SQLite database  
2. **Price reconciliation analysis** — comparing fund-reported prices vs. end-of-month market reference prices  
3. **Monthly fund performance analysis** — identifying the best-performing fund for each month  
4. **Test-Driven Development (TDD)** for validation and reliability

---

## Dataset Provided

- `external-funds/`: Contains fund data with positions, prices, and realized profit/loss per instrument  
- `master-reference-sql.sql`: Contains master reference data of instruments (bond/equity), including market reference prices  

---

## Case Study Description

Your investment firm invests in **10 external funds**.  
Each month, these funds send their end-of-month positions, including:

- Instrument  
- Price  
- Market Value  
- Profit & Loss  

The `external-funds/` folder includes 13 months of simulated data for the following funds:

- Whitestone  
- Wallington  
- Catalysm  
- Belaware  
- Gohen  
- Applebead  
- Magnum  
- Trustmind  
- Lender  
- Virtous  

Reference data is stored in a SQL format (`master-reference-sql.sql`), which can be loaded into any DB (e.g., SQLite).

---

## Project Structure

```
GIC_Bharath_46136/
│
├── GIC_analysis/                    # Main package
│   ├── __init__.py
│
│   ├── data/                        # Raw and reference input data
│   │   └── external-funds/
│   │   └── master-reference-sql.sql
│
│   ├── db/                          # SQLite database file
│   │   └── GIC_Funds
│
│   ├── output/                      # Output reports
│   │   └── best_fund_performance.csv
│   │   └── price_reconciliation_analysis.csv
│
│   ├── src/                         # Core application logic
│   │   ├── __init__.py
│   │   ├── ingest.py                # Handles data ingestion
│   │   ├── performance.py           # Fund performance analysis
│   │   └── reconciliation.py        # Price reconciliation analysis
│
│   ├── tests/                       # Unit tests
│   │   ├── __init__.py
│   │   ├── test_ingest.py
│   │   ├── test_performance.py
│   │   └── test_reconciliation.py
│
├── main.py                          # Main runner script
├── requirements.txt                 # Project dependencies
├── README.md                        # Project documentation
```

---

## How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Initialize the database with master reference data
sqlite3 GIC_analysis/db/GIC_Funds < GIC_analysis/data/master-reference-sql.sql

# 3. Run the main script
python main.py
```

This executes the following:

- Ingests fund CSV files into the SQLite database  
- Generates the price reconciliation report  
- Computes the monthly top-performing fund  
- Exports both reports as CSVs under `GIC_analysis/output/`

---

## Logic Breakdown

### 1. Ingestion (`ingest_directory`)
Loads all `.csv` files from `external-funds/` into the database table `external_funds`.

---

### 2. Price Reconciliation (`price_analysis`)

Compares:

- Fund-reported price vs EOM reference price (or last available price of that month if EOM is missing)

**Output Columns:**

- `REPORT_DATE`
- `INSTRUMENT_TYPE`
- `SECURITY_IDENTIFIER`
- `SECURITY_NAME`
- `EOM_PRICE`
- `REPORTED_PRICE`
- `PRICE_DIFFERENCE`

---

### 3. Fund Performance Analysis (`best_fund_performance`)

Calculates **Rate of Return (RoR)**:

```
Rate of Return = (Fund_MV_End - Fund_MV_Start + Realized P/L) / Fund_MV_Start
```

- Uses SQL window functions (`ROW_NUMBER()`) to rank funds  
- Identifies the top-performing fund per month

**Output Columns:**

- `FUND_NAME`
- `MONTH`
- `FUND_MV_START`
- `FUND_MV_END`
- `FUND_REALIZED_PL`
- `RATE_OF_RETURN`

---

## Test-Driven Development

Automated unit tests validate all core modules:

- `test_ingest.py` — Validates ingestion from CSV and non-empty tables  
- `test_reconciliation.py` — Verifies "PRICE_ANALYSIS" table creation and analysis logic  
- `test_performance.py` — Verifies "MONTHLY_FUND_PERFORMANCE" table creation and analysis logic  

Run tests with:

```bash
pytest GIC_analysis/tests/
```

---

## Scalability & Future Improvements

- **Database:** Migrate from SQLite to a more scalable RDBMS such as PostgreSQL or cloud-native data warehouses like AWS Redshift.  
- **Automation:** Schedule and orchestrate the pipeline using tools such as Apache Airflow or AWS Lambda for regular updates.  
- **Data Validation:** Implement data quality checks, including detection of duplicates, missing values, and outliers during ingestion.  
- **Error Handling:** Enhance error handling and logging for robustness in production environments.  


---

## Author

Bharath
