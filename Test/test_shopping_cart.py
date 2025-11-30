from decimal import Decimal
import pytest

from shopping_cart import Product, ShoppingCart


@pytest.fixture
def cart():
    return ShoppingCart()


@pytest.fixture
def product_apple():
    return Product(id=1, name="Apple", price=Decimal("1.50"))


@pytest.fixture
def product_banana():
    return Product(id=2, name="Banana", price=Decimal("2.00"))


# 1
def test_add_single_item(cart, product_apple):
    cart.add_item(product_apple, quantity=1)
    assert cart.total_items() == 1
    item = cart.get_item(product_apple.id)
    assert item is not None
    assert item.quantity == 1


# 2
def test_add_multiple_same_item_increases_quantity(cart, product_apple):
    cart.add_item(product_apple, quantity=1)
    cart.add_item(product_apple, quantity=2)
    assert cart.total_items() == 3
    assert cart.get_item(product_apple.id).quantity == 3


# 3
def test_add_different_items(cart, product_apple, product_banana):
    cart.add_item(product_apple, quantity=1)
    cart.add_item(product_banana, quantity=2)
    assert cart.total_items() == 3
    assert len(cart.items()) == 2


# 4
def test_remove_existing_item(cart, product_apple):
    cart.add_item(product_apple, quantity=2)
    cart.remove_item(product_apple.id)
    assert cart.total_items() == 0
    assert cart.is_empty()


# 5
def test_remove_non_existing_item_does_not_fail(cart, product_apple):
    cart.add_item(product_apple, quantity=1)
    cart.remove_item(999)
    assert cart.total_items() == 1


# 6
def test_update_quantity_increase(cart, product_apple):
    cart.add_item(product_apple, quantity=1)
    cart.update_quantity(product_apple.id, 5)
    assert cart.get_item(product_apple.id).quantity == 5
    assert cart.total_items() == 5


# 7
def test_update_quantity_decrease(cart, product_apple):
    cart.add_item(product_apple, quantity=5)
    cart.update_quantity(product_apple.id, 2)
    assert cart.get_item(product_apple.id).quantity == 2
    assert cart.total_items() == 2


# 8
def test_update_quantity_to_zero_removes_item(cart, product_apple):
    cart.add_item(product_apple, quantity=3)
    cart.update_quantity(product_apple.id, 0)
    assert cart.get_item(product_apple.id) is None
    assert cart.is_empty()


# 9
def test_clear_cart(cart, product_apple, product_banana):
    cart.add_item(product_apple, 1)
    cart.add_item(product_banana, 1)
    cart.clear()
    assert cart.is_empty()
    assert cart.total_items() == 0


# 10
def test_subtotal_single_item(cart, product_apple):
    cart.add_item(product_apple, quantity=2)
    assert cart.subtotal() == Decimal("3.00")


# 11
def test_subtotal_multiple_items(cart, product_apple, product_banana):
    cart.add_item(product_apple, 2)
    cart.add_item(product_banana, 1)
    assert cart.subtotal() == Decimal("5.00")


# 12
def test_total_items_counts_quantities(cart, product_apple, product_banana):
    cart.add_item(product_apple, 3)
    cart.add_item(product_banana, 2)
    assert cart.total_items() == 5


# 13
def test_add_item_negative_quantity_raises(cart, product_apple):
    with pytest.raises(ValueError):
        cart.add_item(product_apple, quantity=-1)


# 14
def test_update_quantity_negative_raises(cart, product_apple):
    cart.add_item(product_apple, quantity=1)
    with pytest.raises(ValueError):
        cart.update_quantity(product_apple.id, -5)


# 15
def test_valid_percentage_discount_applied(cart, product_apple):
    cart.add_item(product_apple, quantity=2)
    total = cart.total_price_with_discount("WELCOME10")
    assert total == Decimal("2.70")


# 16
def test_invalid_discount_code_does_not_change_total(cart, product_apple):
    cart.add_item(product_apple, quantity=2)
    total = cart.total_price_with_discount("NOT_EXIST")
    assert total == Decimal("3.00")


# 17
def test_fixed_discount_cannot_go_below_zero(cart, product_apple):
    cart.add_item(product_apple, quantity=1)
    total = cart.total_price_with_discount("PROMO5")
    assert total == Decimal("0.00")


# 18
def test_items_returns_copy(cart, product_apple):
    cart.add_item(product_apple, 1)
    items1 = cart.items()
    items2 = cart.items()
    assert items1 is not items2
    assert items1[0].product == items2[0].product


# 19
def test_get_item_returns_none_if_missing(cart):
    assert cart.get_item(123) is None


# 20
def test_decimal_rounding(cart):
    special_product = Product(id=3, name="Test", price=Decimal("0.333"))
    cart.add_item(special_product, 3)
    total = cart.total_price_with_discount(None)
    assert total == Decimal("1.00")
