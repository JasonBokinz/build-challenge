# Build Challenge

## Setup Instructions

1. Clone the repository:
```bash
git clone https://github.com/JasonBokinz/build-challenge.git
cd build-challenge
```

2. Verify Python version (3.10+ required):
```bash
python3 --version
```

## Sample Output

### Assignment 1 - Producer-Consumer

```bash
python3 producer_consumer.py
```

```
Source data     : [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
Destination data: [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
```

### Assignment 2 - Sales Analysis

```bash
python3 sales_analysis.py sample_sales_data.csv
```

```
Number of records: 9
Total revenue: 378.00

Revenue by region:
  East: 110.00
  North: 130.00
  South: 90.00
  West: 48.00

Revenue by product:
  Doohickey: 120.00
  Gadget: 120.00
  Widget: 138.00

Top 3 products by revenue:
  Widget: 138.00
  Doohickey: 120.00
  Gadget: 120.00

Monthly revenue (year-month -> revenue):
  2024-01: 110.00
  2024-02: 50.00
  2024-03: 168.00
  2024-04: 50.00

Average order value: 47.25
Best salesperson by revenue: Alice (130.00)
```
