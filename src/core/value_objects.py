"""
Value Objects.

Неизменяемые объекты, определяемые по значению, а не по идентичности.
Расширяйте под конкретный проект.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Email:
    """Value Object для email-адреса."""

    value: str

    def __post_init__(self) -> None:
        if "@" not in self.value:
            raise ValueError(f"Некорректный email: {self.value}")

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Pagination:
    """Value Object для параметров пагинации."""

    offset: int = 0
    limit: int = 20

    def __post_init__(self) -> None:
        if self.offset < 0:
            raise ValueError("offset не может быть отрицательным")
        if self.limit < 1 or self.limit > 100:
            raise ValueError("limit должен быть от 1 до 100")
