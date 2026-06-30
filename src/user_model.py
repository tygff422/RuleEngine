
from typing import Self

from pydantic import BaseModel, Field, field_validator, model_validator

class UserModel(BaseModel):
    id: int
    name: str = Field(min_length=1, max_length=50)
    email: str
    # ★ここ！ ge=0 (0以上), le=120 (120以下) という制約を絶対に入れること！
    age: int = Field(ge=0, le=120)

    @field_validator("email")
    @classmethod
    def check_at_sign(cls, v: str) -> str:
        if "@" not in v:
            raise ValueError("Invalid email format: must contain '@'")
        return v

    @model_validator(mode="after")
    def check_age_and_email_domain(self) -> Self:
        if self.age < 18 and self.email.endswith("@corporate.com"):
            raise ValueError("Underage users cannot use a corporate email address.")
        return self
