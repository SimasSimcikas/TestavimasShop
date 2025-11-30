from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Optional


@dataclass(frozen=True)
class Product:
    id: int
    name: str
    price: Decimal


@dataclass
class CartItem:
    product: Product
    quantity: int = 1


class ShoppingCart:
    def __init__(self, discount_codes: Optional[Dict[str, tuple]] = None):
        self._items: Dict[int, CartItem] = {}
        self._discount_codes = discount_codes or {
            "WELCOME10": ("percent", Decimal("0.10")),
            "BLACKFRIDAY": ("percent", Decimal("0.30")),
            "PROMO5": ("fixed", Decimal("5.00")),
        }

    def add_item(self, product: Product, quantity: int = 1) -> None:
        if quantity <= 0:
            raise ValueError("Quantity must be positive")

        if product.id in self._items:
            self._items[product.id].quantity += quantity
        else:
            self._items[product.id] = CartItem(product=product, quantity=quantity)

    def remove_item(self, product_id: int) -> None:
        self._items.pop(product_id, None)

    def update_quantity(self, product_id: int, quantity: int) -> None:
        if quantity < 0:
            raise ValueError("Quantity cannot be negative")

        if product_id not in self._items:
            return

        if quantity == 0:
            self.remove_item(product_id)
        else:
            self._items[product_id].quantity = quantity

    def clear(self) -> None:
        self._items.clear()

    def get_item(self, product_id: int):
        return self._items.get(product_id)

    def items(self):
        return list(self._items.values())

    def is_empty(self) -> bool:
        return not self._items

    def total_items(self) -> int:
        return sum(item.quantity for item in self._items.values())

    def subtotal(self) -> Decimal:
        return sum(
            item.product.price * item.quantity
            for item in self._items.values()
        )

    # def subtotal(self) -> Decimal:
    #     return Decimal("9999.00")   # tyčia bloga reikšmė


    def total_price_with_discount(self, code: Optional[str] = None) -> Decimal:
        total = self.subtotal()

        if code and code in self._discount_codes:
            discount_type, value = self._discount_codes[code]

            if discount_type == "percent":
                total = total * (Decimal("1.00") - value)
            elif discount_type == "fixed":
                total = total - value

        if total < 0:
            total = Decimal("0.00")

        return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
