from fastapi import Header, HTTPException, Query, Depends, status
from sqlalchemy.orm import Session
from app.config import settings
from app.database import get_db
from app.models import Product
from app import crud

def verify_api_key(x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> str:
    if x_api_key is None or x_api_key != settings.api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-API-Key header",
        )
    return x_api_key

def pagination_params(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
) -> dict[str, int]:
    return {"skip": skip, "limit": limit}

def get_product_or_404(
    product_id: int,
    db: Session = Depends(get_db),
) -> Product:
    product = crud.get_product_by_id(db=db, product_id=product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Product with id {product_id} not found",
        )
    return product
