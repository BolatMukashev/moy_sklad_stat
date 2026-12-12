
import requests
from collections import defaultdict
from datetime import datetime
from dotenv import load_dotenv
import os

from datetime import timedelta



load_dotenv()

TOKEN = os.getenv("TOKEN")

BASE_URL = "https://api.moysklad.ru/api/remap/1.2"

headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept-Encoding": "gzip",
}

def get_sales(date_from, date_to):
    url = f"{BASE_URL}/entity/retaildemand"

    params = {
        "filter": (
            f"moment>={date_from} 00:00:00;"
            f"moment<={date_to} 23:59:59"
        ),
        "limit": 100,
    }

    sales = []

    while url:
        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=30,
        )
        response.raise_for_status()

        data = response.json()
        sales.extend(data["rows"])

        url = data.get("meta", {}).get("nextHref")
        params = None

    return sales


# Загружаем продажи
sales = get_sales("2026-06-01", "2026-12-12")

print("Количество чеков:", len(sales))

# Группируем выручку по часам
hourly_sales = defaultdict(int)

for sale in sales:
    if not sale.get("applicable"):
        continue

    moment = datetime.strptime(
        sale["moment"][:19],
        "%Y-%m-%d %H:%M:%S"
    )

    moment += timedelta(hours=2)
    hour = moment.hour
    hourly_sales[hour] += sale.get("sum", 0)


# Выводим таблицу
print("\nВЫРУЧКА ПО ЧАСАМ")
print("-" * 30)
print(f"{'Час':<12} {'Выручка':>15}")
print("-" * 30)

for hour in range(24):
    revenue = hourly_sales[hour]
    print(f"{hour:02}:00{'':<7} {revenue / 100:>12,.2f} ₸")

print("-" * 30)

total = sum(hourly_sales.values())
print(f"{'ИТОГО':<12} {total / 100:>12,.2f} ₸")
