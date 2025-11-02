from requests import post


response = post("http://127.0.0.1:8000/api/v1/products/product_quantity", json={
    'product_id': 1,
    'quantity': 100
})

print(response.json())