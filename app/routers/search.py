from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from math import radians, cos, sin, asin, sqrt
from app.database import (
    get_db,
    Category,
    ServiceType,
    User,
    MasterProfile,
    MasterCategory,
    MasterService,
)
from app.schemas import SearchCategoriesResponse, SearchServicesResponse, SearchMastersResponse

router = APIRouter(prefix="/search", tags=["Search"])


@router.get("/categories", response_model=SearchCategoriesResponse)
async def list_categories(db: Session = Depends(get_db)):
    categories = db.query(Category).filter(Category.is_active == True).order_by(Category.sort_order.asc()).all()
    return {"success": True, "categories": categories}


@router.get("/services", response_model=SearchServicesResponse)
async def list_services(category_id: int = None, db: Session = Depends(get_db)):
    query = db.query(ServiceType).filter(ServiceType.is_active == True)
    if category_id:
        query = query.filter(ServiceType.category_id == category_id)
    services = query.all()
    return {"success": True, "services": services}


def _haversine_km(lat1, lon1, lat2, lon2):
    # Yer radiusi (km)
    r = 6371
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    c = 2 * asin(sqrt(a))
    return r * c


@router.get("/masters", response_model=SearchMastersResponse)
async def search_masters(
    keyword: str = None,
    lat: float = None,
    lon: float = None,
    radius_km: float = None,
    category_id: int = None,
    service_type_id: int = None,
    min_rating: float = None,
    min_price: float = None,
    max_price: float = None,
    city: str = None,
    district: str = None,
    available_only: bool = False,
    sort: str = "best_match",  # rating, price_asc, price_desc, distance
    page: int = 1,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    query = db.query(User, MasterProfile).join(MasterProfile, User.id == MasterProfile.user_id)
    query = query.filter(User.is_master == True)
    # query = query.filter(User.role == "master") # Role check duplicated, implied by is_master

    if available_only:
        query = query.filter(User.available == True)
    if city:
        query = query.filter(User.city == city)
    if district:
        query = query.filter(User.district == district)
    if min_rating is not None:
        query = query.filter(User.master_rating >= min_rating)
    if min_price is not None:
        query = query.filter(MasterProfile.min_price >= min_price)
    if max_price is not None:
        query = query.filter(MasterProfile.max_price <= max_price)

    # Keyword search logic (kept same as before)
    if keyword:
        search_filter = f"%{keyword}%"
        user_filter = User.name.ilike(search_filter)
        
        from sqlalchemy import or_
        
        master_ids_with_matching_cats = db.query(MasterCategory.master_profile_id).join(
            Category, MasterCategory.category_id == Category.id
        ).filter(
            or_(
                Category.name_uz.ilike(search_filter),
                Category.name_en.ilike(search_filter),
                Category.name_ru.ilike(search_filter)
            )
        ).subquery()

        master_ids_with_matching_services = db.query(MasterService.master_profile_id).join(
            ServiceType, MasterService.service_type_id == ServiceType.id
        ).filter(
            or_(
                ServiceType.name_uz.ilike(search_filter),
                ServiceType.name_en.ilike(search_filter),
                ServiceType.name_ru.ilike(search_filter)
            )
        ).subquery()

        query = query.filter(
            or_(
                user_filter,
                MasterProfile.id.in_(master_ids_with_matching_cats),
                MasterProfile.id.in_(master_ids_with_matching_services)
            )
        )

    if category_id:
        query = query.join(MasterCategory, MasterCategory.master_profile_id == MasterProfile.id)
        query = query.filter(MasterCategory.category_id == category_id)
    if service_type_id:
        query = query.join(MasterService, MasterService.master_profile_id == MasterProfile.id)
        query = query.filter(MasterService.service_type_id == service_type_id)

    # Fetch ALL results to process distance and sort in Python 
    # (Not efficient for huge DBs, but necessary without PostGIS)
    all_results = query.all()

    processed_results = []
    for user, profile in all_results:
        distance_km = None
        if lat is not None and lon is not None and user.latitude and user.longitude:
            distance_km = _haversine_km(lat, lon, user.latitude, user.longitude)
            if radius_km and distance_km > radius_km:
                continue

        # Active orders count
        from app.database import Order
        active_orders_count = db.query(Order).filter(
            Order.master_id == user.id,
            Order.status.in_(['accepted', 'in_progress']) # removed 'pending' as it's not strictly 'busy' yet
        ).count()

        processed_results.append({
            "id": user.id,
            "name": user.name,
            "profile_photo": user.profile_photo,
            "master_rating": float(user.master_rating or 0),
            "master_total_ratings": user.master_total_ratings,
            "city": user.city,
            "district": user.district,
            "price_type": profile.price_type.value if profile.price_type else None,
            "min_price": float(profile.min_price) if profile.min_price else 0,
            "max_price": float(profile.max_price) if profile.max_price else None,
            "distance_km": round(distance_km, 1) if distance_km is not None else None, # 1 decimal place privacy
            "active_orders_count": active_orders_count,
        })

    # Sorting
    if sort == "distance" and lat is not None:
        processed_results.sort(key=lambda x: x["distance_km"] if x["distance_km"] is not None else float('inf'))
    elif sort == "price_asc":
        processed_results.sort(key=lambda x: x["min_price"])
    elif sort == "price_desc":
        processed_results.sort(key=lambda x: x["min_price"], reverse=True)
    elif sort == "rating":
        processed_results.sort(key=lambda x: x["master_rating"], reverse=True)
    else: # best_match (default)
        # Custom scoring: closer distance + higher rating
        def score(item):
            # Distance score: lower is better. Max distance assumed 50km for normalization
            dist = item["distance_km"] if item["distance_km"] is not None else 100
            rating = item["master_rating"]
            # Simple formula: Rating * 2 - (Distance / 10)
            return (rating * 2) - (dist / 10)
        
        processed_results.sort(key=score, reverse=True)

    # Pagination
    total = len(processed_results)
    start = (page - 1) * limit
    end = start + limit
    paginated_results = processed_results[start:end]

    return {
        "success": True,
        "count": len(paginated_results),
        "total": total,
        "page": page,
        "pages": (total + limit - 1) // limit if limit > 0 else 1,
        "masters": paginated_results
    }
