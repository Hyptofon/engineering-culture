"""Розрахунок вартості замовлення зі знижками, промокодом і доставкою."""

BULK_MIN_QUANTITY = 10
BULK_DISCOUNT_RATE = 0.05
CUSTOMER_DISCOUNT_THRESHOLD = 500
HIGH_CUSTOMER_DISCOUNT_THRESHOLD = 1000
CUSTOMER_DISCOUNT_RATES = {
    "regular": (0.10, 0.05),
    "vip": (0.15, 0.10),
    "staff": (0.20, 0.15),
}
WELCOME_PROMO_CODE = "WELCOME"
WELCOME_DISCOUNT_RATE = 0.05
SPRING_PROMO_CODE = "SPRING"
SPRING_DISCOUNT_THRESHOLD = 300
SPRING_DISCOUNT_AMOUNT = 50
DELIVERY_DISCOUNT_THRESHOLD = 800
NATIONAL_DELIVERY_COST = 60
INTERNATIONAL_DELIVERY_COST = 150
DISCOUNTED_INTERNATIONAL_DELIVERY_COST = 100
DEFAULT_DELIVERY_RATES = (
    DISCOUNTED_INTERNATIONAL_DELIVERY_COST,
    INTERNATIONAL_DELIVERY_COST,
)
DELIVERY_RATES = {
    "local": (0, 0),
    "national": (0, NATIONAL_DELIVERY_COST),
    "international": DEFAULT_DELIVERY_RATES,
}


def calculate_order_total(items, customer_type, promo_code, region):
    total = _items_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_code(total, promo_code)
    total = total + _delivery_cost(total, region)
    if total < 0:
        total = 0
    return round(total, 2)


def _items_subtotal(items):
    total = 0
    for item in items:
        quantity = item["quantity"]
        if not quantity > 0:
            continue
        price = item["price"]
        if not price > 0:
            continue

        line = price * quantity
        if quantity >= BULK_MIN_QUANTITY:
            line = line - line * BULK_DISCOUNT_RATE
        total = total + line
    return total


def _apply_customer_discount(total, customer_type):
    rates = CUSTOMER_DISCOUNT_RATES.get(customer_type)
    if rates is None:
        return total

    high_rate, standard_rate = rates
    if total > HIGH_CUSTOMER_DISCOUNT_THRESHOLD:
        return total - total * high_rate
    if total > CUSTOMER_DISCOUNT_THRESHOLD:
        return total - total * standard_rate
    return total


def _apply_promo_code(total, promo_code):
    if promo_code == WELCOME_PROMO_CODE:
        return total - total * WELCOME_DISCOUNT_RATE
    if promo_code == SPRING_PROMO_CODE and total > SPRING_DISCOUNT_THRESHOLD:
        return total - SPRING_DISCOUNT_AMOUNT
    return total


def _delivery_cost(total, region):
    discounted_cost, standard_cost = DELIVERY_RATES.get(region, DEFAULT_DELIVERY_RATES)
    return discounted_cost if total > DELIVERY_DISCOUNT_THRESHOLD else standard_cost
