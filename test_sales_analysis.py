import tempfile
import textwrap
import unittest
from datetime import date

from sales_analysis import (
    SalesRecord,
    average_order_value,
    best_salesperson_by_revenue,
    monthly_revenue,
    read_sales_csv,
    revenue_by_product,
    revenue_by_region,
    total_revenue,
    top_n_products_by_revenue,
)


class TestSalesAnalysisFunctions(unittest.TestCase):
    def setUp(self) -> None:
        """
        Create a small in‑memory dataset used by most tests.
        """
        self.records = [
            SalesRecord(
                order_id="1001",
                date=date(2024, 1, 3),
                region="North",
                salesperson="Alice",
                product="Widget",
                quantity=5,
                unit_price=10.0,
            ),
            SalesRecord(
                order_id="1002",
                date=date(2024, 1, 5),
                region="South",
                salesperson="Bob",
                product="Gadget",
                quantity=3,
                unit_price=20.0,
            ),
            SalesRecord(
                order_id="1003",
                date=date(2024, 2, 10),
                region="North",
                salesperson="Alice",
                product="Gadget",
                quantity=2,
                unit_price=20.0,
            ),
            SalesRecord(
                order_id="1003",
                date=date(2024, 2, 10),
                region="North",
                salesperson="Alice",
                product="Widget",
                quantity=1,
                unit_price=10.0,
            ),
        ]

    def test_total_revenue(self):
        """total_revenue should match the hand‑calculated sum of all line items."""
        self.assertAlmostEqual(
            total_revenue(self.records),
            5 * 10 + 3 * 20 + 2 * 20 + 1 * 10,
        )

    def test_revenue_by_region(self):
        """revenue_by_region should aggregate revenue separately for North and South."""
        by_region = revenue_by_region(self.records)
        self.assertAlmostEqual(by_region["North"], 5 * 10 + 2 * 20 + 1 * 10)
        self.assertAlmostEqual(by_region["South"], 3 * 20)

    def test_revenue_by_product(self):
        """revenue_by_product should aggregate revenue for Widget vs Gadget."""
        by_product = revenue_by_product(self.records)
        self.assertAlmostEqual(by_product["Widget"], 5 * 10 + 1 * 10)
        self.assertAlmostEqual(by_product["Gadget"], 3 * 20 + 2 * 20)

    def test_top_n_products_by_revenue(self):
        """
        top_n_products_by_revenue should return the highest‑earning product first.

        In this dataset Gadget earns more than Widget.
        """
        top = top_n_products_by_revenue(self.records, n=1)
        self.assertEqual(len(top), 1)
        # Gadget has higher revenue than Widget in this dataset.
        self.assertEqual(top[0][0], "Gadget")

    def test_monthly_revenue(self):
        """monthly_revenue should group revenue by (year, month)."""
        monthly = monthly_revenue(self.records)
        # January revenue: first two records.
        self.assertAlmostEqual(monthly[(2024, 1)], 5 * 10 + 3 * 20)
        # February revenue: last two records.
        self.assertAlmostEqual(monthly[(2024, 2)], 2 * 20 + 1 * 10)

    def test_average_order_value(self):
        """
        average_order_value should average revenue across *orders*, not line items.

        Orders:
          1001: 5*10 = 50
          1002: 3*20 = 60
          1003: 2*20 + 1*10 = 50
        """
        expected_avg = (50 + 60 + 50) / 3
        self.assertAlmostEqual(average_order_value(self.records), expected_avg)

    def test_best_salesperson_by_revenue(self):
        """Alice should be the top salesperson in this dataset by total revenue."""
        name, rev = best_salesperson_by_revenue(self.records)
        self.assertEqual(name, "Alice")
        self.assertAlmostEqual(rev, 5 * 10 + 2 * 20 + 1 * 10)

    def test_read_sales_csv(self):
        """
        read_sales_csv should correctly parse a real CSV file on disk.

        Here we create a temporary CSV file so the test does not depend on
        any external files being present in the repository.
        """
        csv_content = textwrap.dedent(
            """\
            order_id,date,region,salesperson,product,quantity,unit_price
            1,2024-01-01,North,Alice,Widget,1,10.0
            2,2024-01-02,South,Bob,Gadget,2,20.0
            """
        )
				
        # NamedTemporaryFile gives us a real file path that read_sales_csv can open.
        with tempfile.NamedTemporaryFile(
            "w+",
            newline="",
            encoding="utf-8",
            suffix=".csv",
        ) as tmp:
            tmp.write(csv_content)
            tmp.flush()
            records = read_sales_csv(tmp.name)

        # Basic sanity checks that parsing produced the expected results.
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0].order_id, "1")
        self.assertEqual(records[0].date.year, 2024)
        self.assertEqual(records[0].product, "Widget")


if __name__ == "__main__":
	# Allow running this file directly: `python3 -m unittest test_sales_analysis.py`
    unittest.main()
