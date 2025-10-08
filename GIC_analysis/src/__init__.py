"""
Core functionality for GIC fund data analysis.
Provides:
- Data ingestion
- Fund performance analysis
- Price reconciliation
"""

from .ingest import ingest_directory
from .performance import best_fund_performance, extract_best_fund_performance
from .reconciliation import instrument_prices, price_analysis, export_price_analysis
