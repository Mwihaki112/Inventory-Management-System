from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# Mock database
inventory = []
current_id = 1


# Helper: find item by ID 
def find_item(item_id):
    return next((item for item in inventory if item["id"] == item_id), None)


# Fetch product from OpenFoodFacts
def fetch_product(barcode):

    url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
    try:
        headers = {"User-Agent": "InventoryApp/1.0"}
        res = requests.get(url, headers=headers, timeout=5)

        if res.status_code == 200:
            data = res.json()

            if data.get("status") == 1:          # status 1 = product found
                product = data.get("product", {})
                return {
                    "product_name": product.get("product_name", "Unknown"),
                    "brands":product.get("brands", "Unknown"),
                    "ingredients": product.get("ingredients_text", "N/A"),
                    "quantity": product.get("quantity", "N/A"),
                    "categories": product.get("categories", "N/A"),
                }
            return None   # product not found on OpenFoodFacts (status 0)
        
    except requests.exceptions.RequestException:
        return None       # network / timeout error


# Routes

# GET /inventory
@app.route("/inventory", methods=["GET"])
def get_inventory():
    return jsonify(inventory), 200


# GET /inventory/<id> 
@app.route("/inventory/<int:item_id>", methods=["GET"])
def get_item(item_id):
    item = find_item(item_id)
    if not item:
        return jsonify({"error": "Item not found"}), 404
    return jsonify(item), 200


# POST /inventory
@app.route("/inventory", methods=["POST"])
def add_item():
    global current_id

    data = request.get_json()

    # Validate: product_name is required
    if not data or "product_name" not in data:
        return jsonify({"error": "Invalid input — 'product_name' is required"}), 400

    new_item = {
        "id": current_id,
        "product_name": data.get("product_name"),
        "price": data.get("price", 0),
        "stock": data.get("stock", 0),
        "barcode": data.get("barcode", None),
    }

    
    if new_item["barcode"]:
        product_data = fetch_product(new_item["barcode"])
        if product_data:
            new_item.update(product_data)   # merges API fields into item

    inventory.append(new_item)
    current_id += 1

    # return the new item 
    return jsonify(new_item), 201


# PATCH /inventory/<id>
@app.route("/inventory/<int:item_id>", methods=["PATCH"])
def update_item(item_id):
    item = find_item(item_id)
    if not item:
        return jsonify({"error": "Item not found"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    # Only update fields that were actually sent
    if "price" in data:
        item["price"] = data["price"]
    if "stock" in data:
        item["stock"] = data["stock"]
    if "product_name" in data:
        item["product_name"] = data["product_name"]

    return jsonify(item), 200


# DELETE /inventory/<id>
@app.route("/inventory/<int:item_id>", methods=["DELETE"])
def delete_item(item_id):
    global inventory

    item = find_item(item_id)
    if not item:
        return jsonify({"error": "Item not found"}), 404

    inventory = [i for i in inventory if i["id"] != item_id]
    return jsonify({"message": f"Item {item_id} deleted successfully"}), 200


# GET /product/<barcode> 
@app.route("/product/<barcode>", methods=["GET"])
def get_product(barcode):
    data = fetch_product(barcode)
    if not data:
        return jsonify({"error": "Product not found or external API unavailable"}), 404
    return jsonify(data), 200

if __name__ == "__main__":
    app.run(debug=True)