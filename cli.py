import requests

BASE_URL = "http://127.0.0.1:5000"


def view_inventory():
    """Fetch and display all inventory items."""
    res = requests.get(f"{BASE_URL}/inventory")
    items = res.json()
    if not items:
        print("  (Inventory is empty)")
        return
    print(f"\n  {'ID':<5} {'Name':<25} {'Price':>8} {'Stock':>7}  Barcode")
    print("  " + "-" * 60)
    for item in items:
        print(
            f"  {item['id']:<5} {item['product_name']:<25} "
            f"  {item['price']:>7.2f} {item['stock']:>7}  {item.get('barcode', '—')}"
        )


def add_item():
    """Prompt user for details and POST a new inventory item."""
    print("\n   Add New Item ")
    name    = input("  Product name: ").strip()
    if not name:
        print("  Product name cannot be empty.")
        return

    try:
        price = float(input("  Price: "))
        stock = int(input("  Stock quantity: "))
    except ValueError:
        print("  Price must be a number, stock must be a whole number.")
        return

    barcode = input("  Barcode (leave blank to skip): ").strip()

    data = {
        "product_name": name,
        "price": price,
        "stock": stock,
        "barcode": barcode if barcode else None,
    }

    res = requests.post(f"{BASE_URL}/inventory", json=data)
    if res.status_code == 201:
        print(f"\n  Item added: {res.json()}")
    else:
        print(f"\n  Error: {res.json()}")


def update_item():
    print("\n  Update Item ")
    try:
        item_id = int(input("  Item ID: "))
    except ValueError:
        print("  ID must be a number.")
        return

    data = {}

    price_input = input("  New price    (Enter to skip): ").strip()
    if price_input:
        try:
            data["price"] = float(price_input)
        except ValueError:
            print("  Invalid price — skipping.")

    stock_input = input("  New stock    (Enter to skip): ").strip()

    if stock_input:
        try:
            data["stock"] = int(stock_input)
        except ValueError:
            print("  Invalid stock — skipping.")

    name_input = input("  New name     (Enter to skip): ").strip()
    if name_input:
        data["product_name"] = name_input

    if not data:
        print("  No changes provided.")
        return

    res = requests.patch(f"{BASE_URL}/inventory/{item_id}", json=data)
    if res.status_code == 200:
        print(f"\n  Item updated: {res.json()}")
    else:
        print(f"\n  Error: {res.json()}")


def delete_item():
    """DELETE an item by ID."""
    print("\n  — Delete Item —")
    try:
        item_id = int(input("  Item ID to delete: "))
    except ValueError:
        print(" ID must be a number.")
        return

    confirm = input(f"  Delete item {item_id}? (y/n): ").strip().lower()
    if confirm != "y":
        print("  Cancelled.")
        return

    res = requests.delete(f"{BASE_URL}/inventory/{item_id}")
    if res.status_code == 200:
        print(f"\n  {res.json()['message']}")
    else:
        print(f"\n  Error: {res.json()}")


def fetch_from_api():
    """Look up a product on OpenFoodFacts by barcode."""
    print("\n  — Fetch Product from OpenFoodFacts —")
    barcode = input("  Barcode: ").strip()
    if not barcode:
        print("  Barcode cannot be empty.")
        return

    res = requests.get(f"{BASE_URL}/product/{barcode}")
    if res.status_code == 200:
        product = res.json()
        print("\n  Product details from OpenFoodFacts:")
        for key, value in product.items():
            print(f"    {key}: {value}")
    else:
        print(f"\n  {res.json().get('error', 'Unknown error')}")


def menu():
    # Main CLI
    print("\n Inventory Management System")

    while True:
        print("\n  1. View all inventory")
        print("  2. Add item")
        print("  3. Update item")
        print("  4. Delete item")
        print("  5. Fetch product from OpenFoodFacts API")
        print("  6. Exit")

        choice = input("\n  Select an option (1-6): ").strip()

        try:
            if choice == "1":
                view_inventory()
            elif choice == "2":
                add_item()
            elif choice == "3":
                update_item()
            elif choice == "4":
                delete_item()
            elif choice == "5":
                fetch_from_api()
            elif choice == "6":
                print("\n  Goodbye!\n")
                break
            else:
                print("  Invalid option — please choose 1 to 6.")
        except requests.exceptions.ConnectionError:
            print("\n  Cannot connect to Flask server. Is app.py running?")


if __name__== "__main__":
    menu()