from fastapi.testclient import TestClient

PRODUCT_PAYLOAD = {
    "name": "Wireless Mouse",
    "description": "Ergonomic 2.4GHz wireless mouse",
    "sku": "WM-1001",
    "price": "19.99",
    "quantity_in_stock": 50,
}


def test_create_product(client: TestClient) -> None:
    response = client.post("/api/v1/products", json=PRODUCT_PAYLOAD)
    assert response.status_code == 201
    data = response.json()
    assert data["sku"] == "WM-1001"
    assert data["id"] is not None


def test_create_duplicate_sku_returns_409(client: TestClient) -> None:
    client.post("/api/v1/products", json=PRODUCT_PAYLOAD)
    response = client.post("/api/v1/products", json=PRODUCT_PAYLOAD)
    assert response.status_code == 409


def test_get_product(client: TestClient) -> None:
    created = client.post("/api/v1/products", json=PRODUCT_PAYLOAD).json()
    response = client.get(f"/api/v1/products/{created['id']}")
    assert response.status_code == 200
    assert response.json()["name"] == "Wireless Mouse"


def test_get_missing_product_returns_404(client: TestClient) -> None:
    response = client.get("/api/v1/products/999")
    assert response.status_code == 404


def test_list_products_paginated(client: TestClient) -> None:
    for i in range(3):
        payload = {**PRODUCT_PAYLOAD, "sku": f"WM-100{i}"}
        client.post("/api/v1/products", json=payload)

    response = client.get("/api/v1/products", params={"page": 1, "page_size": 2})
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3
    assert len(data["items"]) == 2


def test_update_product(client: TestClient) -> None:
    created = client.post("/api/v1/products", json=PRODUCT_PAYLOAD).json()
    response = client.patch(
        f"/api/v1/products/{created['id']}", json={"quantity_in_stock": 5}
    )
    assert response.status_code == 200
    assert response.json()["quantity_in_stock"] == 5
    assert response.json()["name"] == PRODUCT_PAYLOAD["name"]  # untouched


def test_delete_product(client: TestClient) -> None:
    created = client.post("/api/v1/products", json=PRODUCT_PAYLOAD).json()
    delete_response = client.delete(f"/api/v1/products/{created['id']}")
    assert delete_response.status_code == 204

    get_response = client.get(f"/api/v1/products/{created['id']}")
    assert get_response.status_code == 404
