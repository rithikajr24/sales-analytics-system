def parse_transactions(raw_lines):
    """
    Parses raw lines into clean list of dictionaries

    Returns:
        list of dictionaries with keys:
        ['TransactionID', 'Date', 'ProductID', 'ProductName',
         'Quantity', 'UnitPrice', 'CustomerID', 'Region']
    """

    clean_transactions = []

    for line in raw_lines:
        parts = line.split("|")

        # Skip rows with incorrect number of fields
        if len(parts) != 8:
            continue

        transaction_id, date, product_id, product_name, quantity, unit_price, customer_id, region = parts

        # Handle commas in ProductName
        product_name = product_name.replace(",", "")

        # Remove commas from numbers and convert types
        try:
            quantity = int(quantity.replace(",", ""))
            unit_price = float(unit_price.replace(",", ""))
        except ValueError:
            continue
        if quantity <= 0 or unit_price <= 0:
            continue

        clean_transactions.append({
            "TransactionID": transaction_id,
            "Date": date,
            "ProductID": product_id,
            "ProductName": product_name,
            "Quantity": quantity,
            "UnitPrice": unit_price,
            "CustomerID": customer_id,
            "Region": region
        })

    return clean_transactions


def validate_and_filter(transactions, region=None, min_amount=None, max_amount=None):
    """
    Validates transactions and applies optional filters

    Returns:
        (valid_transactions, invalid_count, filter_summary)
    """

    total_input = len(transactions)
    invalid_count = 0

    valid_transactions = []

    # Collect available regions and amounts for display
    available_regions = set()
    amounts = []

    # ---------- VALIDATION ----------
    for tx in transactions:
        try:
            # Required fields check
            required_fields = [
                "TransactionID", "Date", "ProductID", "ProductName",
                "Quantity", "UnitPrice", "CustomerID", "Region"
            ]

            if not all(field in tx for field in required_fields):
                invalid_count += 1
                continue

            # Validation rules
            if tx["Quantity"] <= 0 or tx["UnitPrice"] <= 0:
                invalid_count += 1
                continue

            if not tx["TransactionID"].startswith("T"):
                invalid_count += 1
                continue

            if not tx["ProductID"].startswith("P"):
                invalid_count += 1
                continue

            if not tx["CustomerID"].startswith("C"):
                invalid_count += 1
                continue

            amount = tx["Quantity"] * tx["UnitPrice"]

            available_regions.add(tx["Region"])
            amounts.append(amount)

            valid_transactions.append(tx)

        except Exception:
            invalid_count += 1

    # ---------- DISPLAY OPTIONS ----------
    print("Available regions:", sorted(available_regions))
    if amounts:
        print("Transaction amount range:", min(amounts), "to", max(amounts))

    # ---------- FILTERING ----------
    filtered_by_region = 0
    filtered_by_amount = 0

    filtered_transactions = valid_transactions

    if region:
        before = len(filtered_transactions)
        filtered_transactions = [
            tx for tx in filtered_transactions if tx["Region"] == region
        ]
        filtered_by_region = before - len(filtered_transactions)
        print(f"Records after region filter ({region}): {len(filtered_transactions)}")

    if min_amount is not None:
        before = len(filtered_transactions)
        filtered_transactions = [
            tx for tx in filtered_transactions
            if tx["Quantity"] * tx["UnitPrice"] >= min_amount
        ]
        filtered_by_amount += before - len(filtered_transactions)

    if max_amount is not None:
        before = len(filtered_transactions)
        filtered_transactions = [
            tx for tx in filtered_transactions
            if tx["Quantity"] * tx["UnitPrice"] <= max_amount
        ]
        filtered_by_amount += before - len(filtered_transactions)

    if min_amount is not None or max_amount is not None:
        print("Records after amount filter:", len(filtered_transactions))

    # ---------- SUMMARY ----------
    filter_summary = {
        "total_input": total_input,
        "invalid": invalid_count,
        "filtered_by_region": filtered_by_region,
        "filtered_by_amount": filtered_by_amount,
        "final_count": len(filtered_transactions)
    }

    return filtered_transactions, invalid_count, filter_summary
if __name__ == "__main__":
    print("Data processor loaded")




from utils.file_handler import read_sales_data
from utils.data_processor import parse_transactions, validate_and_filter

def main():
    # Task 1.1
    raw_lines = read_sales_data("data/sales_data.txt")
    print(f"Raw lines read: {len(raw_lines)}")

    # Task 1.2
    parsed_transactions = parse_transactions(raw_lines)
    print(f"Parsed transactions: {len(parsed_transactions)}")

    # Task 1.3
    valid_transactions, invalid_count, summary = validate_and_filter(
        parsed_transactions,
        region=None,        # you can set e.g. "North"
        min_amount=None,    # e.g. 5000
        max_amount=None     # e.g. 50000
    )

    print("\n--- Validation Summary ---")
    print(f"Invalid records: {invalid_count}")
    print("Summary:", summary)
    print(f"Final valid transactions: {len(valid_transactions)}")

if __name__ == "__main__":
    main()


def calculate_total_revenue(transactions):
    """
    Calculates total revenue from all transactions
    Returns: float
    """
    total_revenue = 0.0

    for tx in transactions:
        total_revenue += tx["Quantity"] * tx["UnitPrice"]

    return round(total_revenue, 2)


def region_wise_sales(transactions):
    """
    Analyzes sales by region
    Returns: dictionary with region statistics
    """

    region_data = {}
    total_revenue = 0.0

    # Calculate totals
    for tx in transactions:
        region = tx["Region"]
        revenue = tx["Quantity"] * tx["UnitPrice"]
        total_revenue += revenue

        if region not in region_data:
            region_data[region] = {
                "total_sales": 0.0,
                "transaction_count": 0
            }

        region_data[region]["total_sales"] += revenue
        region_data[region]["transaction_count"] += 1

    # Add percentage + format
    final_result = {}

    for region, data in region_data.items():
        percentage = (data["total_sales"] / total_revenue) * 100 if total_revenue else 0

        final_result[region] = {
            "total_sales": round(data["total_sales"], 2),
            "transaction_count": data["transaction_count"],
            "percentage": round(percentage, 2)
        }

    # Sort by total_sales descending
    final_result = dict(
        sorted(
            final_result.items(),
            key=lambda item: item[1]["total_sales"],
            reverse=True
        )
    )

    return final_result


def top_selling_products(transactions, n=5):
    """
    Finds top n products by total quantity sold
    Returns: list of tuples
    """

    product_data = {}

    for tx in transactions:
        product = tx["ProductName"]
        qty = tx["Quantity"]
        revenue = qty * tx["UnitPrice"]

        if product not in product_data:
            product_data[product] = {
                "quantity": 0,
                "revenue": 0.0
            }

        product_data[product]["quantity"] += qty
        product_data[product]["revenue"] += revenue

    # Convert to list of tuples
    result = []

    for product, data in product_data.items():
        result.append(
            (product, data["quantity"], round(data["revenue"], 2))
        )

    # Sort by quantity descending
    result.sort(key=lambda x: x[1], reverse=True)

    return result[:n]


def customer_analysis(transactions):
    """
    Analyzes customer purchase patterns
    Returns: dictionary of customer statistics
    """

    customer_data = {}

    for tx in transactions:
        customer = tx["CustomerID"]
        product = tx["ProductName"]
        amount = tx["Quantity"] * tx["UnitPrice"]

        if customer not in customer_data:
            customer_data[customer] = {
                "total_spent": 0.0,
                "purchase_count": 0,
                "products_bought": set()
            }

        customer_data[customer]["total_spent"] += amount
        customer_data[customer]["purchase_count"] += 1
        customer_data[customer]["products_bought"].add(product)

    # Final formatting
    final_result = {}

    for customer, data in customer_data.items():
        avg_order_value = (
            data["total_spent"] / data["purchase_count"]
            if data["purchase_count"] else 0
        )

        final_result[customer] = {
            "total_spent": round(data["total_spent"], 2),
            "purchase_count": data["purchase_count"],
            "avg_order_value": round(avg_order_value, 2),
            "products_bought": sorted(list(data["products_bought"]))
        }

    # Sort by total_spent descending
    final_result = dict(
        sorted(
            final_result.items(),
            key=lambda item: item[1]["total_spent"],
            reverse=True
        )
    )

    return final_result


def daily_sales_trend(transactions):
    """
    Analyzes sales trends by date
    Returns: dictionary sorted by date
    """

    daily_data = {}

    for tx in transactions:
        date = tx["Date"]
        revenue = tx["Quantity"] * tx["UnitPrice"]
        customer = tx["CustomerID"]

        if date not in daily_data:
            daily_data[date] = {
                "revenue": 0.0,
                "transaction_count": 0,
                "customers": set()
            }

        daily_data[date]["revenue"] += revenue
        daily_data[date]["transaction_count"] += 1
        daily_data[date]["customers"].add(customer)

    # Final formatting
    final_result = {}

    for date in daily_data:
        final_result[date] = {
            "revenue": round(daily_data[date]["revenue"], 2),
            "transaction_count": daily_data[date]["transaction_count"],
            "unique_customers": len(daily_data[date]["customers"])
        }

    # Sort chronologically by date
    final_result = dict(sorted(final_result.items()))

    return final_result


def find_peak_sales_day(transactions):
    """
    Identifies the date with highest revenue
    Returns: tuple (date, revenue, transaction_count)
    """

    daily_totals = {}

    for tx in transactions:
        date = tx["Date"]
        revenue = tx["Quantity"] * tx["UnitPrice"]

        if date not in daily_totals:
            daily_totals[date] = {
                "revenue": 0.0,
                "transaction_count": 0
            }

        daily_totals[date]["revenue"] += revenue
        daily_totals[date]["transaction_count"] += 1

    # Find max revenue day
    peak_date = max(
        daily_totals.items(),
        key=lambda item: item[1]["revenue"]
    )

    return (
        peak_date[0],
        round(peak_date[1]["revenue"], 2),
        peak_date[1]["transaction_count"]
    )


def low_performing_products(transactions, threshold=10):
    """
    Identifies products with low sales
    Returns: list of tuples (ProductName, TotalQuantity, TotalRevenue)
    """

    product_data = {}

    # Aggregate quantity and revenue per product
    for tx in transactions:
        product = tx["ProductName"]
        quantity = tx["Quantity"]
        revenue = quantity * tx["UnitPrice"]

        if product not in product_data:
            product_data[product] = {
                "quantity": 0,
                "revenue": 0.0
            }

        product_data[product]["quantity"] += quantity
        product_data[product]["revenue"] += revenue

    # Filter low performing products
    result = []

    for product, data in product_data.items():
        if data["quantity"] < threshold:
            result.append(
                (product, data["quantity"], round(data["revenue"], 2))
            )

    # Sort by total quantity ascending
    result.sort(key=lambda x: x[1])

    return result


from datetime import datetime
from collections import defaultdict

def generate_sales_report(
    transactions,
    enriched_transactions,
    output_file="output/sales_report.txt"
):
    """
    Generates a comprehensive formatted text report
    """

    if not transactions:
        print("No transactions to generate report.")
        return

    # ---------------- BASIC METRICS ----------------
    total_transactions = len(transactions)
    total_revenue = sum(t["Quantity"] * t["UnitPrice"] for t in transactions)
    avg_order_value = total_revenue / total_transactions if total_transactions else 0

    dates = sorted(t["Date"] for t in transactions)
    date_range = f"{dates[0]} to {dates[-1]}"

    # ---------------- REGION PERFORMANCE ----------------
    region_stats = defaultdict(lambda: {"revenue": 0, "count": 0})

    for t in transactions:
        region_stats[t["Region"]]["revenue"] += t["Quantity"] * t["UnitPrice"]
        region_stats[t["Region"]]["count"] += 1

    region_stats = dict(
        sorted(region_stats.items(), key=lambda x: x[1]["revenue"], reverse=True)
    )

    # ---------------- PRODUCT PERFORMANCE ----------------
    product_stats = defaultdict(lambda: {"qty": 0, "revenue": 0})

    for t in transactions:
        product_stats[t["ProductName"]]["qty"] += t["Quantity"]
        product_stats[t["ProductName"]]["revenue"] += t["Quantity"] * t["UnitPrice"]

    top_products = sorted(
        product_stats.items(),
        key=lambda x: x[1]["qty"],
        reverse=True
    )[:5]

    low_products = [
        (p, d["qty"], d["revenue"])
        for p, d in product_stats.items()
        if d["qty"] < 10
    ]

    # ---------------- CUSTOMER PERFORMANCE ----------------
    customer_stats = defaultdict(lambda: {"spent": 0, "count": 0})

    for t in transactions:
        customer_stats[t["CustomerID"]]["spent"] += t["Quantity"] * t["UnitPrice"]
        customer_stats[t["CustomerID"]]["count"] += 1

    top_customers = sorted(
        customer_stats.items(),
        key=lambda x: x[1]["spent"],
        reverse=True
    )[:5]

    # ---------------- DAILY TREND ----------------
    daily_stats = defaultdict(lambda: {"revenue": 0, "count": 0, "customers": set()})

    for t in transactions:
        d = t["Date"]
        daily_stats[d]["revenue"] += t["Quantity"] * t["UnitPrice"]
        daily_stats[d]["count"] += 1
        daily_stats[d]["customers"].add(t["CustomerID"])

    # ---------------- API ENRICHMENT ----------------
    enriched = [t for t in enriched_transactions if t.get("API_Match")]
    failed = [t["ProductID"] for t in enriched_transactions if not t.get("API_Match")]

    success_rate = (len(enriched) / len(enriched_transactions)) * 100 if enriched_transactions else 0

    # ---------------- WRITE REPORT ----------------
    with open(output_file, "w", encoding="utf-8") as f:
        f.write("=" * 44 + "\n")
        f.write("           SALES ANALYTICS REPORT\n")
        f.write(f"     Generated: {datetime.now()}\n")
        f.write(f"     Records Processed: {total_transactions}\n")
        f.write("=" * 44 + "\n\n")

        f.write("OVERALL SUMMARY\n")
        f.write("-" * 44 + "\n")
        f.write(f"Total Revenue:        ₹{total_revenue:,.2f}\n")
        f.write(f"Total Transactions:   {total_transactions}\n")
        f.write(f"Average Order Value:  ₹{avg_order_value:,.2f}\n")
        f.write(f"Date Range:           {date_range}\n\n")

        f.write("REGION-WISE PERFORMANCE\n")
        f.write("-" * 44 + "\n")
        f.write("Region    Sales           % Total   Transactions\n")
        for r, d in region_stats.items():
            percent = (d["revenue"] / total_revenue) * 100
            f.write(f"{r:<9} ₹{d['revenue']:>10,.0f}   {percent:>6.2f}%      {d['count']}\n")
        f.write("\n")

        f.write("TOP 5 PRODUCTS\n")
        f.write("-" * 44 + "\n")
        f.write("Rank  Product        Qty   Revenue\n")
        for i, (p, d) in enumerate(top_products, 1):
            f.write(f"{i:<5} {p:<13} {d['qty']:<5} ₹{d['revenue']:,.0f}\n")
        f.write("\n")

        f.write("TOP 5 CUSTOMERS\n")
        f.write("-" * 44 + "\n")
        f.write("Rank  Customer   Total Spent   Orders\n")
        for i, (c, d) in enumerate(top_customers, 1):
            f.write(f"{i:<5} {c:<9} ₹{d['spent']:>10,.0f}   {d['count']}\n")
        f.write("\n")

        f.write("DAILY SALES TREND\n")
        f.write("-" * 44 + "\n")
        f.write("Date         Revenue     Txns   Customers\n")
        for d, v in sorted(daily_stats.items()):
            f.write(f"{d}   ₹{v['revenue']:>8,.0f}   {v['count']:<5}   {len(v['customers'])}\n")
        f.write("\n")

        f.write("API ENRICHMENT SUMMARY\n")
        f.write("-" * 44 + "\n")
        f.write(f"Total Enriched: {len(enriched)}\n")
        f.write(f"Success Rate:   {success_rate:.2f}%\n")
        f.write(f"Failed Products: {', '.join(set(failed))}\n")

    print(f"Sales report generated at {output_file}")
