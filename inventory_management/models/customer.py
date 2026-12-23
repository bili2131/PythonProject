from datetime import datetime

from utils.validators import is_valid_email


class Customer:
    def __init__(self, full_name: str, email: str, phone: str,
                 id: int | None = None, created_at: str | None = None) -> None:
        self.id = id
        self.full_name = full_name
        self.email = email
        self.phone = phone
        self.created_at = created_at or datetime.now().isoformat()

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        if not is_valid_email(value):
            raise ValueError("Invalid email address")
        self._email = value

    @classmethod
    def from_row(cls, row) -> "Customer":
        return cls(**dict(row))

    def __str__(self) -> str:
        return f"{self.full_name} | {self.email} | {self.phone}"