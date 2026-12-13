
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from datetime import datetime

class ShopRegistrationRequest(BaseModel):
    shop_name: str = Field(min_length=2, max_length=150)
    owner_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)

    @field_validator("shop_name", "owner_name")
    @classmethod
    def clean_names(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("This field cannot be empty.")

        return value

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


class ShopRegistrationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    shop_id: str
    shop_code: str
    shop_name: str
    owner_id: str
    owner_name: str
    email: EmailStr
    message: str

class LoginRequest(BaseModel):
    shop_code: str = Field(min_length=10, max_length=10)
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

    @field_validator("shop_code")
    @classmethod
    def normalize_shop_code(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_at: datetime