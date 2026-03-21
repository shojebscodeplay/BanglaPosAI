from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.repositories.product import ProductRepository
from app.services.product import ProductService
from app.schemas.product import ProductCreate, ProductUpdate, ProductOwnerResponse
from app.dependencies import get_current_user
from typing import List

router = APIRouter(prefix="/api/products", tags=["Products"])

def get_service(db: AsyncSession = Depends(get_db)) -> ProductService:
    repo = ProductRepository(db)
    return ProductService(repo)

@router.post("/", response_model=ProductOwnerResponse)
async def create_product(
    data: ProductCreate,
    service: ProductService = Depends(get_service),
    current_user = Depends(get_current_user)
):
    return await service.create(current_user.id, data)

@router.get("/", response_model=List[ProductOwnerResponse])
async def get_products(
    service: ProductService = Depends(get_service),
    current_user = Depends(get_current_user)
):
    return await service.get_all(current_user.id)

@router.get("/{product_id}", response_model=ProductOwnerResponse)
async def get_product(
    product_id: int,
    service: ProductService = Depends(get_service),
    current_user = Depends(get_current_user)
):
    return await service.get_by_id(product_id, current_user.id)

@router.put("/{product_id}", response_model=ProductOwnerResponse)
async def update_product(
    product_id: int,
    data: ProductUpdate,
    service: ProductService = Depends(get_service),
    current_user = Depends(get_current_user)
):
    return await service.update(product_id, current_user.id, data)

@router.delete("/{product_id}")
async def delete_product(
    product_id: int,
    service: ProductService = Depends(get_service),
    current_user = Depends(get_current_user)
):
    return await service.delete(product_id, current_user.id)