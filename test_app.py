import pytest
from unittest.mock import patch, MagicMock
import app as flask_app


@pytest.fixture
def client():
    flask_app.app.config["TESTING"] = True
    flask_app.inventory.clear()
    flask_app.current_id = 1
    with flask_app.app.test_client() as client:
        yield client


def add_sample_item(client, name="Test Milk", price=2.99, stock=50, barcode=None):
    return client.post(
        "/inventory",
        json={"product_name": name, "price": price, "stock": stock, "barcode": barcode},
    )


class TestGetAllInventory:

    def test_returns_empty_list_initially(self, client):
        res = client.get("/inventory")
        assert res.status_code == 200
        assert res.get_json() == []

    def test_returns_all_items(self, client):
        add_sample_item(client, name="Bread")
        add_sample_item(client, name="Butter")
        res = client.get("/inventory")
        assert res.status_code == 200
        assert len(res.get_json()) == 2


class TestGetSingleItem:

    def test_returns_item_by_id(self, client):
        add_sample_item(client, name="Cheese")
        res = client.get("/inventory/1")
        assert res.status_code == 200
        assert res.get_json()["product_name"] == "Cheese"

    def test_returns_404_for_missing_id(self, client):
        res = client.get("/inventory/999")
        assert res.status_code == 404


class TestAddItem:

    def test_adds_item_successfully(self, client):
        res = add_sample_item(client, name="Almond Milk", price=3.50, stock=20)
        data = res.get_json()
        assert res.status_code == 201
        assert data["product_name"] == "Almond Milk"
        assert data["price"] == 3.50
        assert data["id"] == 1

    def test_ids_increment(self, client):
        add_sample_item(client, name="Item A")
        res = add_sample_item(client, name="Item B")
        assert res.get_json()["id"] == 2

    def test_rejects_missing_product_name(self, client):
        res = client.post("/inventory", json={"price": 1.00, "stock": 5})
        assert res.status_code == 400

    def test_enriches_item_with_barcode(self, client):
        mock_product = {
            "product_name": "Organic Almond Milk",
            "brands": "Silk",
            "ingredients": "Filtered water, almonds",
            "quantity": "1L",
            "categories": "Plant-based milk",
        }
        with patch("app.fetch_product", return_value=mock_product):
            res = client.post(
                "/inventory",
                json={"product_name": "Almond Milk", "price": 3.0,
                      "stock": 10, "barcode": "1234567890"},
            )
            assert res.status_code == 201
            assert res.get_json()["brands"] == "Silk"


class TestUpdateItem:

    def test_updates_price(self, client):
        add_sample_item(client, price=1.00)
        res = client.patch("/inventory/1", json={"price": 9.99})
        assert res.status_code == 200
        assert res.get_json()["price"] == 9.99

    def test_updates_stock(self, client):
        add_sample_item(client, stock=10)
        res = client.patch("/inventory/1", json={"stock": 99})
        assert res.status_code == 200
        assert res.get_json()["stock"] == 99

    def test_untouched_fields_stay_the_same(self, client):
        add_sample_item(client, price=5.00, stock=10)
        client.patch("/inventory/1", json={"stock": 50})
        res = client.get("/inventory/1")
        assert res.get_json()["price"] == 5.00
        assert res.get_json()["stock"] == 50

    def test_returns_404_for_missing_item(self, client):
        res = client.patch("/inventory/99", json={"price": 1.00})
        assert res.status_code == 404


class TestDeleteItem:

    def test_deletes_item(self, client):
        add_sample_item(client)
        res = client.delete("/inventory/1")
        assert res.status_code == 200

    def test_item_gone_after_delete(self, client):
        add_sample_item(client)
        client.delete("/inventory/1")
        assert client.get("/inventory/1").status_code == 404

    def test_returns_404_for_missing_item(self, client):
        assert client.delete("/inventory/999").status_code == 404


class TestExternalAPIRoute:

    def test_returns_product_data(self, client):
        mock_data = {"product_name": "Silk Almond Milk", "brands": "Silk",
                     "ingredients": "Water, Almonds", "quantity": "946ml",
                     "categories": "Beverages"}
        with patch("app.fetch_product", return_value=mock_data):
            res = client.get("/product/1234567890")
            assert res.status_code == 200
            assert res.get_json()["brands"] == "Silk"

    def test_returns_404_when_not_found(self, client):
        with patch("app.fetch_product", return_value=None):
            res = client.get("/product/0000000000")
            assert res.status_code == 404


class TestFetchProductFunction:

    def test_parses_response_correctly(self):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": 1,
            "product": {
                "product_name": "Oat Milk",
                "brands": "Oatly",
                "ingredients_text": "Water, oats",
                "quantity": "1L",
                "categories": "Plant milk",
            },
        }
        with patch("requests.get", return_value=mock_response):
            result = flask_app.fetch_product("5901234123457")
            assert result["product_name"] == "Oat Milk"
            assert result["brands"] == "Oatly"

    def test_returns_none_when_product_not_on_openfoodfacts(self):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": 0, "product": {}}
        with patch("requests.get", return_value=mock_response):
            assert flask_app.fetch_product("0000000000000") is None

    def test_returns_none_on_network_error(self):
        import requests as req
        with patch("requests.get", side_effect=req.exceptions.ConnectionError):
            assert flask_app.fetch_product("any") is None