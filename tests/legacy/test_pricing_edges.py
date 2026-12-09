from legacy.pricing import calculate_order_total


def test_empty_items_list_charges_only_delivery():
    assert calculate_order_total([], "regular", None, "national") == 60.0


def test_zero_quantity_item_is_ignored():
    items = [{"price": 100, "quantity": 0}, {"price": 40, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 40.0


def test_negative_quantity_does_not_reduce_total():
    items = [{"price": 100, "quantity": 2}, {"price": 50, "quantity": -3}]

    assert calculate_order_total(items, "regular", None, "local") == 200.0


def test_zero_price_item_is_ignored():
    items = [{"price": 0, "quantity": 10}, {"price": 30, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 30.0


def test_negative_price_does_not_reduce_total():
    items = [{"price": 100, "quantity": 2}, {"price": -50, "quantity": 2}]

    assert calculate_order_total(items, "regular", None, "local") == 200.0


def test_single_item_with_quantity_one_has_no_bulk_discount():
    items = [{"price": 80, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 80.0


def test_multiple_lines_accumulate_without_sharing_bulk_threshold():
    items = [{"price": 20, "quantity": 5}, {"price": 30, "quantity": 5}]

    assert calculate_order_total(items, "regular", None, "local") == 250.0


def test_nine_items_do_not_get_bulk_discount():
    items = [{"price": 10, "quantity": 9}]

    assert calculate_order_total(items, "regular", None, "local") == 90.0


def test_ten_items_get_five_percent_bulk_discount():
    items = [{"price": 10, "quantity": 10}]

    assert calculate_order_total(items, "regular", None, "local") == 95.0


def test_regular_customer_at_500_gets_no_discount():
    items = [{"price": 500, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 500.0


def test_regular_customer_above_500_gets_five_percent_discount():
    items = [{"price": 501, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 475.95


def test_regular_customer_at_1000_gets_five_percent_not_ten():
    items = [{"price": 1000, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 950.0


def test_regular_customer_above_1000_gets_ten_percent_discount():
    items = [{"price": 1001, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 900.9


def test_vip_customer_at_500_gets_no_discount():
    items = [{"price": 500, "quantity": 1}]

    assert calculate_order_total(items, "vip", None, "local") == 500.0


def test_vip_customer_above_500_gets_ten_percent_discount():
    items = [{"price": 501, "quantity": 1}]

    assert calculate_order_total(items, "vip", None, "local") == 450.9


def test_vip_customer_at_1000_gets_ten_percent_not_fifteen():
    items = [{"price": 1000, "quantity": 1}]

    assert calculate_order_total(items, "vip", None, "local") == 900.0


def test_vip_customer_above_1000_gets_fifteen_percent_discount():
    items = [{"price": 1001, "quantity": 1}]

    assert calculate_order_total(items, "vip", None, "local") == 850.85


def test_staff_customer_at_500_gets_no_discount():
    items = [{"price": 500, "quantity": 1}]

    assert calculate_order_total(items, "staff", None, "local") == 500.0


def test_staff_customer_above_500_gets_fifteen_percent_discount():
    items = [{"price": 501, "quantity": 1}]

    assert calculate_order_total(items, "staff", None, "local") == 425.85


def test_staff_customer_at_1000_gets_fifteen_percent_not_twenty():
    items = [{"price": 1000, "quantity": 1}]

    assert calculate_order_total(items, "staff", None, "local") == 850.0


def test_staff_customer_above_1000_gets_twenty_percent_discount():
    items = [{"price": 1001, "quantity": 1}]

    assert calculate_order_total(items, "staff", None, "local") == 800.8


def test_unknown_customer_type_gets_no_discount():
    items = [{"price": 1200, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "local") == 1200.0


def test_welcome_promo_applies_five_percent_after_customer_discount():
    items = [{"price": 600, "quantity": 1}]

    assert calculate_order_total(items, "regular", "WELCOME", "local") == 541.5


def test_spring_promo_at_300_does_not_apply():
    items = [{"price": 300, "quantity": 1}]

    assert calculate_order_total(items, "regular", "SPRING", "local") == 300.0


def test_spring_promo_above_300_subtracts_fifty():
    items = [{"price": 301, "quantity": 1}]

    assert calculate_order_total(items, "regular", "SPRING", "local") == 251.0


def test_unknown_promo_code_gives_no_discount():
    items = [{"price": 400, "quantity": 1}]

    assert calculate_order_total(items, "regular", "WINTER", "local") == 400.0


def test_national_delivery_at_800_is_not_free():
    items = [{"price": 800, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "national") == 860.0


def test_national_delivery_above_800_is_free():
    items = [{"price": 801, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "national") == 801.0


def test_international_delivery_at_800_costs_150():
    items = [{"price": 800, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "international") == 950.0


def test_international_delivery_above_800_costs_100():
    items = [{"price": 801, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "international") == 901.0


def test_promo_dropping_total_to_800_or_below_triggers_delivery_fee():
    items = [{"price": 820, "quantity": 1}]

    assert calculate_order_total(items, "guest", "WELCOME", "national") == 839.0


def test_unknown_region_uses_international_delivery_rate():
    items = [{"price": 200, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, "eu") == 350.0


def test_total_is_rounded_to_two_decimal_places():
    items = [{"price": 10.33, "quantity": 3}]

    assert calculate_order_total(items, "regular", "WELCOME", "local") == 29.44


def test_fractional_amount_just_above_500_gets_regular_discount():
    assert (
        calculate_order_total([{"price": 500.4, "quantity": 1}], "regular", None, "local") == 475.38
    )


def test_fractional_amount_just_above_1000_gets_high_regular_discount():
    assert (
        calculate_order_total([{"price": 1000.2, "quantity": 1}], "regular", None, "local")
        == 900.18
    )


def test_fractional_amount_just_above_300_applies_spring_promo():
    assert (
        calculate_order_total([{"price": 300.5, "quantity": 1}], "regular", "SPRING", "local")
        == 250.5
    )


def test_fractional_amount_just_above_800_gets_free_national_delivery():
    assert (
        calculate_order_total([{"price": 800.5, "quantity": 1}], "guest", None, "national") == 800.5
    )
