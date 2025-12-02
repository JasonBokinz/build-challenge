from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime, date
from functools import reduce
from itertools import groupby
from operator import attrgetter
from typing import Dict, Iterable, List, Tuple


@dataclass(frozen=True)
class SalesRecord:
    """Represents a single row of sales data."""

    order_id: str
    date: date
    region: str
    salesperson: str
    product: str
    quantity: int
    unit_price: float

    @property
    def revenue(self) -> float:
        """
        Compute the revenue for this line item.

        """
        return self.quantity * self.unit_price


def parse_date(value: str, fmt: str = "%Y-%m-%d") -> date:
    """Parse a date string into a date object using the given format."""
    return datetime.strptime(value, fmt).date()


def read_sales_csv(path: str) -> List[SalesRecord]:
    """Read sales records from a CSV file.

    The CSV is expected to contain the columns:
    order_id,date,region,salesperson,product,quantity,unit_price
    """
    records: List[SalesRecord] = []

    # Open the CSV file and iterate row by row.
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader: # Convert each CSV row into a strongly‑typed SalesRecord instance.
            records.append(
                SalesRecord(
                    order_id=row["order_id"],
                    date=parse_date(row["date"]),
                    region=row["region"],
                    salesperson=row["salesperson"],
                    product=row["product"],
                    quantity=int(row["quantity"]),
                    unit_price=float(row["unit_price"]),
                )
            )
    return records


def total_revenue(records: Iterable[SalesRecord]) -> float:
    """Compute total revenue across all records."""
    return reduce(lambda acc, r: acc + r.revenue, records, 0.0)


def revenue_by_region(records: Iterable[SalesRecord]) -> Dict[str, float]:
    """Return a mapping of region -> total revenue."""

    sorted_records = sorted(records, key=attrgetter("region")) # See all records for the same region together.
    
    groups = groupby(sorted_records, key=attrgetter("region")) # Groupby yields (region, group_of_records) pairs.
    
		# For each region, sum the revenue for all of its records.
    return {
        region: sum(map(lambda r: r.revenue, group))
        for region, group in groups
    }


def revenue_by_product(records: Iterable[SalesRecord]) -> Dict[str, float]:
    """Return a mapping of product -> total revenue. (Same idea as revenue_by_region, but grouping by product instead.)"""
  
    sorted_records = sorted(records, key=attrgetter("product")) 
    groups = groupby(sorted_records, key=attrgetter("product"))
    
    return {
        product: sum(map(lambda r: r.revenue, group))
        for product, group in groups
    }


def top_n_products_by_revenue(
    records: Iterable[SalesRecord], n: int = 3
) -> List[Tuple[str, float]]:
    """Return the top N products by total revenue.

    The result is a list of (product, revenue) tuples sorted by revenue descending.
    """

    product_revenue = revenue_by_product(list(records)) # First, compute total revenue per product
    
		# Then sort by revenue descending and take the top N entries.
    return sorted(
        product_revenue.items(), key=lambda kv: kv[1], reverse=True
    )[:n]


def monthly_revenue(records: Iterable[SalesRecord]) -> Dict[Tuple[int, int], float]:
    """Return a mapping of (year, month) -> total revenue for that month."""
    
    sorted_records = sorted(records, key=lambda r: (r.date.year, r.date.month)) # Normalize each record to (year, month) so we can group by calendar month.
    groups = groupby(sorted_records, key=lambda r: (r.date.year, r.date.month))

    # For each (year, month) key, sum the revenue of all records in that month.
    return {
        ym: sum(map(lambda r: r.revenue, group))
        for ym, group in groups
    }


def average_order_value(records: Iterable[SalesRecord]) -> float:
    """Compute the average order value across unique orders.

    This groups line items by order_id and computes the average of those order totals.
    """
    records_list = list(records)
    if not records_list:
        return 0.0

    sorted_records = sorted(records_list, key=attrgetter("order_id")) # Group by order_id so we can aggregate multiple line items into one order.
    order_totals = [
        sum(map(lambda r: r.revenue, group))
        for _order_id, group in groupby(sorted_records, key=attrgetter("order_id"))
    ]

    # Average of all order totals.
    return sum(order_totals) / len(order_totals)


def best_salesperson_by_revenue(records: Iterable[SalesRecord]) -> Tuple[str, float]:
    """Return the salesperson with the highest total revenue and their revenue."""
    
    sorted_records = sorted(records, key=attrgetter("salesperson")) # Group by salesperson and sum their revenue across all their records.
    groups = groupby(sorted_records, key=attrgetter("salesperson"))
    revenue_by_person = {
        salesperson: sum(map(lambda r: r.revenue, group))
        for salesperson, group in groups
    }

    # Find the (name, revenue) pair with the highest revenue value.
    return max(revenue_by_person.items(), key=lambda kv: kv[1])


def print_analysis_summary(records: List[SalesRecord]) -> None:
    """Print all analyses to the console as required by the assignment."""
    
    print("Number of records:", len(records))
    print("Total revenue:", f"{total_revenue(records):.2f}")
    print()

    # Break down revenue by region.
    print("Revenue by region:")
    for region, rev in revenue_by_region(records).items():
        print(f"  {region}: {rev:.2f}")
    print()

    # Break down revenue by product.
    print("Revenue by product:")
    for product, rev in revenue_by_product(records).items():
        print(f"  {product}: {rev:.2f}")
    print()

    # Show the highest‑earning products.
    print("Top 3 products by revenue:")
    for product, rev in top_n_products_by_revenue(records, n=3):
        print(f"  {product}: {rev:.2f}")
    print()

    # Show revenue aggregated by (year, month).
    print("Monthly revenue (year-month -> revenue):")
    for (year, month), rev in sorted(
        monthly_revenue(records).items(), key=lambda kv: kv[0]
    ):
        print(f"  {year}-{month:02d}: {rev:.2f}")
    print()

    # Show average order size and top salesperson.
    print("Average order value:", f"{average_order_value(records):.2f}")
    best_sales, best_rev = best_salesperson_by_revenue(records)
    print(f"Best salesperson by revenue: {best_sales} ({best_rev:.2f})")


def main() -> None:
    import argparse

    # Parse arguments, then run the analysis.
    parser = argparse.ArgumentParser(description="Sales data analysis")
    parser.add_argument(
        "csv_path",
        help="Path to the sales CSV file (order_id,date,region,salesperson,product,quantity,unit_price)",
    )
    args = parser.parse_args()

    # Read the CSV into a list[SalesRecord] and print the summary report.
    records = read_sales_csv(args.csv_path)
    print_analysis_summary(records)


if __name__ == "__main__":
    main()
