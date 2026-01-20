# Sales Data Cleaning Program

def clean_sales_data(file_path):
    total_records = 0
    invalid_records = 0
    valid_records = []

    with open(file_path, "r", encoding="utf-8") as file:
        lines = file.readlines()

    for line in lines[1:]:  # skip header
        total_records += 1
        line = line.strip()

        if not line:
            invalid_records += 1
            continue

        parts = line.split("|")
        if len(parts) != 8:
            invalid_records += 1
            continue

        transaction_id, date, product_id, product_name, quantity, unit_price, customer_id, region = parts

        # INVALID CONDITIONS
        if not customer_id or not region:
            invalid_records += 1
            continue

        if not transaction_id.startswith("T"):
            invalid_records += 1
            continue

        try:
            quantity = int(quantity.replace(",", ""))
            unit_price = float(unit_price.replace(",", ""))
        except:
            invalid_records += 1
            continue

        if quantity <= 0 or unit_price <= 0:
            invalid_records += 1
            continue

        # CLEAN DATA
        product_name = product_name.replace(",", "")

        valid_records.append({
            "TransactionID": transaction_id,
            "Date": date,
            "ProductID": product_id,
            "ProductName": product_name,
            "Quantity": quantity,
            "UnitPrice": unit_price,
            "CustomerID": customer_id,
            "Region": region
        })

    print(f"Total records parsed: {total_records}")
    print(f"Invalid records removed: {invalid_records}")
    print(f"Valid records after cleaning: {len(valid_records)}")

    return valid_records


# RUN PROGRAM
clean_sales_data("data/sales_data.txt")


# Task 1.1
from utils.file_handler import read_sales_data

# Task 1.2, 1.3, 2.x, 4.1
from utils.data_processor import (
    parse_transactions,
    validate_and_filter,

    # Task 2.1
    calculate_total_revenue,
    region_wise_sales,
    top_selling_products,
    customer_analysis,

    # Task 2.2
    daily_sales_trend,
    find_peak_sales_day,

    # Task 2.3
    low_performing_products,

    # Task 4.1
    generate_sales_report
)

# Task 3.x
from utils.api_handler import (
    fetch_all_products,
    create_product_mapping,
    enrich_sales_data,
    save_enriched_data
)


# ---------- MAIN FUNCTION ----------

def main():

    # ================================
    # Task 1.1: Read Sales Data
    # ================================
    raw_lines = read_sales_data("data/sales_data.txt")
    print(f"Raw lines read: {len(raw_lines)}")


    # ================================
    # Task 1.2: Parse & Clean Data
    # ================================
    parsed_transactions = parse_transactions(raw_lines)
    print(f"Parsed transactions: {len(parsed_transactions)}")


    # ================================
    # Task 1.3: Validate & Filter
    # ================================
    valid_transactions, invalid_count, summary = validate_and_filter(
        parsed_transactions
    )

    print("\n--- Validation Summary ---")
    print(f"Invalid records: {invalid_count}")
    print(f"Final valid transactions: {len(valid_transactions)}")
    print("Summary:", summary)


    # ================================
    # Task 2.1: Sales Summary
    # ================================
    print("\n--- Task 2.1 Outputs ---")

    total_revenue = calculate_total_revenue(valid_transactions)
    print(f"Total Revenue: {total_revenue}")

    print("\nRegion-wise Sales:")
    print(region_wise_sales(valid_transactions))

    print("\nTop Selling Products:")
    print(top_selling_products(valid_transactions))

    print("\nCustomer Purchase Analysis:")
    print(customer_analysis(valid_transactions))


    # ================================
    # Task 2.2: Date-based Analysis
    # ================================
    print("\n--- Task 2.2 Outputs ---")

    print("\nDaily Sales Trend:")
    print(daily_sales_trend(valid_transactions))

    print("\nPeak Sales Day:")
    print(find_peak_sales_day(valid_transactions))


    # ================================
    # Task 2.3: Product Performance
    # ================================
    print("\n--- Task 2.3 Outputs ---")

    print("\nLow Performing Products:")
    print(low_performing_products(valid_transactions))


    # ================================
    # Task 3.1: Fetch Product Details (API)
    # ================================
    print("\n--- Task 3.1 Outputs ---")

    api_products = fetch_all_products()
    product_mapping = create_product_mapping(api_products)

    print(f"Total API products fetched: {len(api_products)}")


    # ================================
    # Task 3.2: Enrich Sales Data
    # ================================
    print("\n--- Task 3.2 Outputs ---")

    enriched_transactions = enrich_sales_data(
        valid_transactions,
        product_mapping
    )

    save_enriched_data(enriched_transactions)
    print(f"Total enriched transactions: {len(enriched_transactions)}")


    # ================================
    # Task 4.1: Generate Report
    # ================================
    print("\n--- Task 4.1 Output ---")

    generate_sales_report(
        valid_transactions,
        enriched_transactions
    )

    print("Sales report generated: output/sales_report.txt")


# ---------- RUN PROGRAM ----------
if __name__ == "__main__":
    main()

def main():
    """
    Main execution function – Task 5.1
    """

    try:
        print("=" * 40)
        print("SALES ANALYTICS SYSTEM")
        print("=" * 40)

        # [1/10] Read sales data
        print("\n[1/10] Reading sales data...")
        raw_lines = read_sales_data("data/sales_data.txt")
        print(f"✓ Successfully read {len(raw_lines)} transactions")

        # [2/10] Parse and clean data
        print("\n[2/10] Parsing and cleaning data...")
        parsed_transactions = parse_transactions(raw_lines)
        print(f"✓ Parsed {len(parsed_transactions)} records")

        # [3/10] Display filter options
        print("\n[3/10] Filter Options Available:")

        regions = sorted({t["Region"] for t in parsed_transactions})
        amounts = [
            t["Quantity"] * t["UnitPrice"]
            for t in parsed_transactions
            if t.get("Quantity") and t.get("UnitPrice")
        ]

        print(f"Regions: {', '.join(regions)}")
        print(f"Amount Range: ₹{min(amounts):,.0f} - ₹{max(amounts):,.0f}")

        apply_filter = input("\nDo you want to filter data? (y/n): ").strip().lower()

        region_filter = None
        min_amount = None
        max_amount = None

        if apply_filter == "y":
            region_filter = input("Enter region (or press Enter to skip): ").strip() or None
            min_amount = input("Enter minimum amount (or press Enter to skip): ").strip()
            max_amount = input("Enter maximum amount (or press Enter to skip): ").strip()

            min_amount = float(min_amount) if min_amount else None
            max_amount = float(max_amount) if max_amount else None

        # [4/10] Validate transactions
        print("\n[4/10] Validating transactions...")
        valid_transactions, invalid_count, summary = validate_and_filter(
            parsed_transactions,
            region=region_filter,
            min_amount=min_amount,
            max_amount=max_amount
        )

        print(f"✓ Valid: {len(valid_transactions)} | Invalid: {invalid_count}")

        # [5/10] Data analysis
        print("\n[5/10] Analyzing sales data...")
        calculate_total_revenue(valid_transactions)
        region_wise_sales(valid_transactions)
        top_selling_products(valid_transactions)
        customer_analysis(valid_transactions)
        daily_sales_trend(valid_transactions)
        find_peak_sales_day(valid_transactions)
        low_performing_products(valid_transactions)
        print("✓ Analysis complete")

        # [6/10] Fetch API products
        print("\n[6/10] Fetching product data from API...")
        api_products = fetch_all_products()
        product_mapping = create_product_mapping(api_products)
        print(f"✓ Fetched {len(api_products)} products")

        # [7/10] Enrich sales data
        print("\n[7/10] Enriching sales data...")
        enriched_transactions = enrich_sales_data(
            valid_transactions,
            product_mapping
        )

        enriched_count = sum(1 for t in enriched_transactions if t.get("API_Match"))
        success_rate = (enriched_count / len(valid_transactions)) * 100

        print(
            f"✓ Enriched {enriched_count}/{len(valid_transactions)} "
            f"transactions ({success_rate:.1f}%)"
        )

        # [8/10] Save enriched data
        print("\n[8/10] Saving enriched data...")
        save_enriched_data(enriched_transactions)
        print("✓ Saved to: data/enriched_sales_data.txt")

        # [9/10] Generate report
        print("\n[9/10] Generating report...")
        generate_sales_report(
            valid_transactions,
            enriched_transactions
        )
        print("✓ Report saved to: output/sales_report.txt")

        # [10/10] Done
        print("\n[10/10] Process Complete!")
        print("=" * 40)

    except Exception as e:
        print("\n❌ ERROR OCCURRED")
        print("Something went wrong while running the application.")
        print("Error details:", str(e))

if __name__ == "__main__":
    main()
