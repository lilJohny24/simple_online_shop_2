import requests

def create_payment(amount: float):
    url = "https://api.cryptocloud.plus/v2/invoice/create"
    headers = {
        "Authorization": "Token eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJ1dWlkIjoiT0RNd01qZz0iLCJ0eXBlIjoicHJvamVjdCIsInYiOiIxNGJiYTExZTgyMDNkMDIzYzIxNzYzMDNjMWQ2ZGRiMDlkOGUwYmJiNjQzM2U0YjhlMWI5MTZiZTRmOTExMTFkIiwiZXhwIjo4ODE2NjE3NTM0Mn0.l2TpLpreW41qEoHQjKlx-Uvw-zbr63DqslFu5qVd9bo",
        "Content-Type": "application/json"
    }

    data = {
        "amount": str(amount),
        "shop_id": "iTGpypldOebXs4WU",
        "currency": "RUB"
    }

    response = requests.post(url, headers=headers, json=data)

    if response.status_code == 200:
        result = response.json()
        print("Успех:", result)
        payment_link = result['result']['link']
        return payment_link
    else:
        print("Ошибка:", response.status_code)
        print("Текст ошибки:", response.text)


print(create_payment(200))