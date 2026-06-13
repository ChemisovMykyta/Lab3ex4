# -*- coding: cp1251 -*-
import json
import sys
from typing import Any, Optional

sys.stdout.reconfigure(encoding='utf-8')

class StoreException(Exception):
    """Базове виключення для всіх помилок застосунку."""
    def __init__(self, message: str, error_code: str) -> None:
        super().__init__(message)
        self.error_code: str = error_code

    def to_dict(self) -> dict[str, Any]:
        """Серіалізує дані помилки у словник."""
        return {"type": self.__class__.__name__, "error_code": self.error_code, "message": str(self)}

class FieldValidationError(StoreException):
    """Виключення, що виникає при невдалій валідації полів даних."""
    def __init__(self, message: str, error_code: str, field_name: str) -> None:
        super().__init__(message, error_code)
        self.field_name: str = field_name

    def __str__(self) -> str:
        return f"[Помилка {self.error_code}] Поле '{self.field_name}': {self.args[0]}"

class ResourceAccessError(StoreException):
    """Виключення, що виникає при проблемах із доступом до зовнішніх ресурсів."""
    def __init__(self, message: str, error_code: str, resource_id: str) -> None:
        super().__init__(message, error_code)
        self.resource_id: str = resource_id

    def __str__(self) -> str:
        return f"[Помилка {self.error_code}] Ресурс '{self.resource_id}': {self.args[0]}"

class BusinessLogicError(StoreException):
    """Виключення, що виникає при порушенні правил бізнес-логіки."""
    def __init__(self, message: str, error_code: str, constraint: str) -> None:
        super().__init__(message, error_code)
        self.constraint: str = constraint

    def __str__(self) -> str:
        return f"[Помилка {self.error_code}] Правило '{self.constraint}': {self.args[0]}"

class OrderService:
    """Сервіс для виконання бізнес-операцій із замовленнями."""

    @staticmethod
    def process_order_data(quantity: int, price: float) -> None:
        """Перевіряє коректність базових параметрів замовлення.

        Args:
            quantity (int): Кількість товару в замовленні.
            price (float): Ціна одиниці товару.

        Raises:
            FieldValidationError: Якщо кількість менша за 1 або ціна від'ємна.
        """
        if quantity <= 0:
            raise FieldValidationError("Кількість має бути більшою за нуль.", "ERR_VAL_01", "quantity")
        if price < 0:
            raise FieldValidationError("Ціна не може бути від'ємною.", "ERR_VAL_02", "price")

    @staticmethod
    def apply_discount(total_amount: float, discount: float) -> float:
        """Розраховує фінальну вартість замовлення з урахуванням знижки.

        Args:
            total_amount (float): Початкова загальна сума замовлення.
            discount (float): Сума знижки, що застосовується.

        Returns:
            float: Фінальна вартість після віднімання знижки.

        Raises:
            BusinessLogicError: Якщо сума знижки перевищує вартість замовлення.
        """
        if discount > total_amount:
            raise BusinessLogicError("Знижка перевищує вартість.", "ERR_BIZ_777", "MaxDiscountConstraint")
        return total_amount - discount

class DataParser:
    """Клас для розбору та конвертації вхідних форматів даних."""
    @staticmethod
    def parse_item_string(raw_string: str) -> tuple[int, float]:
        parts = raw_string.split(",")
        return int(parts[0].strip()), float(parts[1].strip())

    @staticmethod
    def load_json_config(filepath: str) -> Optional[dict[str, Any]]:
        try:
            with open(filepath, "r", encoding="utf-8") as file:
                content = file.read()
                if not content.strip():
                    return None
                return json.loads(content)
        except (FileNotFoundError, json.JSONDecodeError) as original_error:
            raise ResourceAccessError("Помилка конфігурації.", "ERR_RES_404", filepath) from original_error

def run_introspection_demo() -> None:
    print("=== ДЕМОНСТРАЦІЯ ІНТРОСПЕКЦІЇ ===")
    target_func = OrderService.apply_discount
    print(f"__name__: {target_func.__name__}")
    print(f"__annotations__:\n  {target_func.__annotations__}")
    print(f"__doc__:\n{target_func.__doc__}")
    print("\nВиклик вбудованої функції help():")
    help(OrderService.process_order_data)

def main() -> None:
    run_introspection_demo()

if __name__ == "__main__":
    main()