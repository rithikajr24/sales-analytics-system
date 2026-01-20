import requests

BASE_URL = "https://dummyjson.com/products"


# -------------------------------------------------
# Task 3.1 (a): Fetch All Products
# -------------------------------------------------
def fetch_all_products():
    """
    Fetches all products from DummyJSON API
    Returns: list of product dictionaries
    """
    try:
        response = requests.get(f"{BASE_URL}?limit=100", timeout=10)
        response.raise_for_status()

        data = response.json()
        products = data.get("products", [])

        print(f"✓ API Success: Fetched {len(products)} products")
        return products

    except Exception as e:
        print("✗ API Error: Failed to fetch products")
        print(f"Reason: {e}")
        return []


# -------------------------------------------------
# Task 3.1 (b): Create Product Mapping
# -------------------------------------------------
def create_product_mapping(api_products):
    """
    Creates mapping of product ID -> product info
    """
    mapping = {}

    for product in api_products:
        product_id = product.get("id")

        if product_id is None:
            continue  # skip invalid products safely

        mapping[product_id] = {
            "title": product.get("title"),
            "category": product.get("category"),
            "brand": product.get("brand"),
            "rating": product.get("rating"),
        }

    print(f"✓ Product mapping created for {len(mapping)} products")
    return mapping


# -------------------------------------------------
# Task 3.2: Enrich Sales Data
# -------------------------------------------------
def enrich_sales_data(transactions, product_mapping):
    """
    Enriches transaction data with API product info
    """
    enriched_transactions = []
    enriched_count = 0

    for tx in transactions:
        enriched_tx = tx.copy()

        try:
            # Extract numeric ID (P101 -> 101)
            product_id_numeric = int(tx["ProductID"][1:])

            if product_id_numeric in product_mapping:
                api_product = product_mapping[product_id_numeric]

                enriched_tx["API_Category"] = api_product.get("category")
                enriched_tx["API_Brand"] = api_product.get("brand")
                enriched_tx["API_Rating"] = api_product.get("rating")
                enriched_tx["API_Match"] = True
                enriched_count += 1
            else:
                enriched_tx["API_Category"] = None
                enriched_tx["API_Brand"] = None
                enriched_tx["API_Rating"] = None
                enriched_tx["API_Match"] = False

        except Exception:
            enriched_tx["API_Category"] = None
            enriched_tx["API_Brand"] = None
            enriched_tx["API_Rating"] = None
            enriched_tx["API_Match"] = False

        enriched_transactions.append(enriched_tx)

    print(
        f"✓ Enriched {enriched_count}/{len(transactions)} transactions "
        f"({(enriched_count / len(transactions) * 100) if transactions else 0:.2f}%)"
    )

    return enriched_transactions


# -------------------------------------------------
# Helper: Save Enriched Data
# -------------------------------------------------
def save_enriched_data(enriched_transactions, filename="data/enriched_sales_data.txt"):
    """
    Saves enriched transactions back to file using pipe-delimited format
    """
    if not enriched_transactions:
        print("✗ No enriched data to save.")
        return

    headers = [
        "TransactionID", "Date", "ProductID", "ProductName",
        "Quantity", "UnitPrice", "CustomerID", "Region",
        "API_Category", "API_Brand", "API_Rating", "API_Match"
    ]

    try:
        with open(filename, "w", encoding="utf-8") as file:
            file.write("|".join(headers) + "\n")

            for tx in enriched_transactions:
                row = [
                    str(tx.get(col, "")) if tx.get(col) is not None else ""
                    for col in headers
                ]
                file.write("|".join(row) + "\n")

        print(f"✓ Enriched data saved to {filename}")

    except Exception as e:
        print("✗ Error saving enriched data")
        print(e)

