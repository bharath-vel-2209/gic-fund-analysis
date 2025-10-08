import sqlite3
import pytest
import os

from GIC_analysis.src import ingest_directory, best_fund_performance, instrument_prices, price_analysis, \
    export_price_analysis, extract_best_fund_performance


def main():
    root_dir = os.path.dirname(os.path.abspath(__file__))

    data_files_path = os.path.join(root_dir, "GIC_analysis", "data", "external-funds")
    db_path = os.path.join(root_dir, "GIC_analysis", "db", "GIC_Funds")
    output_path = os.path.join(root_dir, "GIC_analysis", "output")
    test_dir = os.path.join(root_dir, "GIC_analysis", "tests")

    conn = sqlite3.connect(db_path)

    # Step 1: Ingest the data
    print("Ingesting external fund CSV files...")
    processed, skipped = ingest_directory(directory_path=data_files_path, conn=conn, table_name="external_funds")
    print("Skipped external fund files: ", skipped)
    print(f"Processed {len(processed)} files | Skipped {len(skipped)}")

    # Step 2: Generate the price reconciliation analysis as a csv file
    print("Calculating price reconciliation analysis ...")
    instrument_prices(conn)
    price_analysis(conn)
    export_price_analysis(conn, output_path)
    print("Price reconciliation analysis CSV generated")

    # Step 3: Generate top-performing fund per month as a csv file
    print("Extracting top-performing fund per month")
    best_fund_performance(conn)
    extract_best_fund_performance(conn, output_path)
    print("Best fund performance CSV generated")

    # Step 4: Run Test cases
    print("Running test validations...")
    pytest.main(["-v", test_dir])
    print("All tests executed.")

if __name__ == "__main__":
    main()
