from decimal import Decimal
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import Product
from app.schemas import (
    ProductCreate,
    ProductUpdate,
    ProductOut,
    PaginatedProducts,
    StockUpdate,
    CategoryEnum,
)
from app.dependencies import verify_api_key, pagination_params, get_product_or_404
from app import crud

router = APIRouter(prefix="/products", tags=["Products"])

@router.post("", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
def create_product(
    product_in: ProductCreate,
    db: Session = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    try:
        return crud.create_product(db=db, product_in=product_in)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product with this name or SKU already exists",
        )

@router.get("", response_model=PaginatedProducts, status_code=status.HTTP_200_OK)
def list_products(
    pagination: dict = Depends(pagination_params),
    category: Optional[CategoryEnum] = None,
    is_active: Optional[bool] = None,
    min_price: Optional[Decimal] = None,
    max_price: Optional[Decimal] = None,
    db: Session = Depends(get_db),
):
    if min_price is not None and max_price is not None and max_price < min_price:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="max_price cannot be less than min_price",
        )

    total, items = crud.get_products(
        db=db,
        skip=pagination["skip"],
        limit=pagination["limit"],
        category=category.value if category else None,
        is_active=is_active,
        min_price=min_price,
        max_price=max_price,
    )
    return PaginatedProducts(
        total=total,
        skip=pagination["skip"],
        limit=pagination["limit"],
        items=items,
    )

@router.get("/{product_id}", response_model=ProductOut, status_code=status.HTTP_200_OK)
def get_product(
    product: Product = Depends(get_product_or_404),
):
    return product

@router.put("/{product_id}", response_model=ProductOut, status_code=status.HTTP_200_OK)
def replace_product(
    product_in: ProductCreate,
    product: Product = Depends(get_product_or_404),
    db: Session = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    try:
        return crud.replace_product(db=db, db_product=product, product_in=product_in)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product with this name or SKU already exists",
        )

@router.patch("/{product_id}", response_model=ProductOut, status_code=status.HTTP_200_OK)
def update_product(
    product_in: ProductUpdate,
    product: Product = Depends(get_product_or_404),
    db: Session = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    try:
        return crud.update_product(db=db, db_product=product, product_in=product_in)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product with this name or SKU already exists",
        )

@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product: Product = Depends(get_product_or_404),
    db: Session = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    crud.soft_delete_product(db=db, db_product=product)
    return None

@router.patch("/{product_id}/stock", response_model=ProductOut, status_code=status.HTTP_200_OK)
def update_stock(
    stock_in: StockUpdate,
    product: Product = Depends(get_product_or_404),
    db: Session = Depends(get_db),
    _: str = Depends(verify_api_key),
):
    if product.quantity + stock_in.change < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient stock",
        )
    return crud.adjust_product_stock(db=db, db_product=product, change=stock_in.change)
