from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db, Category
from app.schemas import CategoryListResponse, CitiesResponse
from app.location_utils import get_cities_list

router = APIRouter(prefix="/meta", tags=["Metadata"])

@router.get("/categories", response_model=CategoryListResponse)
async def list_categories(db: Session = Depends(get_db)):
    """Barcha kategoriyalar ro'yxati (public)"""
    categories = db.query(Category).filter(Category.is_active == True).order_by(Category.sort_order.asc()).all()
    return {"success": True, "categories": categories}

@router.get("/cities", response_model=CitiesResponse)
async def list_cities():
    """Shu shaharlar ro'yxati (static)"""
    return {
        "success": True,
        "cities": get_cities_list()
    }
