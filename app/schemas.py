import re
from enum import Enum
from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict, field_validator

class CategoryEnum(str, Enum):
    electronics = "electronics"
    clothing = "clothing"
    grocery = "grocery"
    furniture = "furniture"

class ProductCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    sku: str
    description: Optional[str] = Field(default=None, max_length=500)
    price: Decimal = Field(..., gt=0, max_digits=10, decimal_places=2)
    quantity: int = Field(default=0, ge=0)
    category: CategoryEnum

    @field_validator("name", mode="before")
    @classmethod
    def strip_name(cls, v: str) -> str:
        if isinstance(v, str):
            return v.strip()
        return v

    @field_validator("sku")
    @classmethod
    def validate_sku(cls, v: str) -> str:
        if not re.match(r"^[A-Z]{3}-\d{4}$", v):
            raise ValueError("SKU must be in format ABC-1234 (3 uppercase letters, hyphen, 4 digits)")
        return v

class ProductUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=3, max_length=100)
    sku: Optional[str] = None
    description: Optional[str] = Field(default=None, max_length=500)
    price: Optional[Decimal] = Field(default=None, gt=0, max_digits=10, decimal_places=2)
    quantity: Optional[int] = Field(default=None, ge=0)
    category: Optional[CategoryEnum] = None

    @field_validator("name", mode="before")
    @classmethod
    def strip_name(cls, v: Optional[str]) -> Optional[str]:
        if isinstance(v, str):
            return v.strip()
        return v

    @field_validator("sku")
    @classmethod
    def validate_sku(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not re.match(r"^[A-Z]{3}-\d{4}$", v):
            raise ValueError("SKU must be in format ABC-1234 (3 uppercase letters, hyphen, 4 digits)")
        return v

class StockUpdate(BaseModel):
    change: int

class ProductOut(BaseModel):
    id: int
    name: str
    sku: str
    description: Optional[str]
    price: Decimal
    quantity: int
    category: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class PaginatedProducts(BaseModel):
    total: int
    skip: int
    limit: int
    items: list[ProductOut]
