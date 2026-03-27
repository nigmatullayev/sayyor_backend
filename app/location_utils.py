"""
Location Utilities
==================

GPS koordinatalar bilan ishlash va masofa hisoblash funksiyalari
"""

from math import radians, cos, sin, asin, sqrt
from typing import Optional, Tuple

# O'zbekiston shaharlari ro'yxati
UZBEKISTAN_CITIES = [
    "Toshkent",
    "Samarqand",
    "Buxoro",
    "Andijon",
    "Namangan",
    "Farg'ona",
    "Qarshi",
    "Nukus",
    "Termiz",
    "Guliston",
    "Jizzax",
    "Urganch",
    "Navoiy",
    "Marg'ilon",
    "Xiva",
    "Shahrisabz",
    "Qo'qon",
    "Chirchiq"
]


def calculate_distance(
    lat1: float, 
    lon1: float, 
    lat2: float, 
    lon2: float
) -> float:
    """
    Ikki GPS koordinata orasidagi masofani kilometrlarda hisoblaydi
    
    Haversine formula ishlatiladi - bu yer yuzasidagi ikki nuqta orasidagi
    eng qisqa masofani (great-circle distance) hisoblash uchun ishlatiladi
    
    Args:
        lat1: Birinchi nuqtaning kengligi (latitude)
        lon1: Birinchi nuqtaning uzunligi (longitude)
        lat2: Ikkinchi nuqtaning kengligi
        lon2: Ikkinchi nuqtaning uzunligi
    
    Returns:
        float: Masofa (km), 2 xona aniqlikda
    
    Example:
        >>> # Qarshi -> Toshkent
        >>> distance = calculate_distance(38.8678, 65.7894, 41.2995, 69.2401)
        >>> print(f"{distance} km")
        360.45 km
    """
    # Koordinatalar to'g'ri formatdami?
    if not all(isinstance(x, (int, float)) for x in [lat1, lon1, lat2, lon2]):
        raise ValueError("Barcha koordinatalar son bo'lishi kerak")
    
    # Koordinatalar oralig'i to'g'rimi?
    if not (-90 <= lat1 <= 90) or not (-90 <= lat2 <= 90):
        raise ValueError("Latitude -90 va 90 orasida bo'lishi kerak")
    
    if not (-180 <= lon1 <= 180) or not (-180 <= lon2 <= 180):
        raise ValueError("Longitude -180 va 180 orasida bo'lishi kerak")
    
    # Radianga o'tkazish
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    
    # Yer radiusi (kilometrlarda)
    earth_radius_km = 6371
    
    # Masofani hisoblash va 2 xona aniqlikda qaytarish
    distance = c * earth_radius_km
    return round(distance, 2)


def is_within_radius(
    center_lat: float,
    center_lon: float,
    point_lat: float,
    point_lon: float,
    radius_km: float
) -> bool:
    """
    Nuqta berilgan radius ichidami?
    
    Args:
        center_lat: Markaz kengligi
        center_lon: Markaz uzunligi
        point_lat: Tekshiriladigan nuqta kengligi
        point_lon: Tekshiriladigan nuqta uzunligi
        radius_km: Radius (km)
    
    Returns:
        bool: True - agar ichida bo'lsa, False - aks holda
    
    Example:
        >>> # Usta Qarshi markazida, mijoz 5km uzoqlikda
        >>> within = is_within_radius(38.8678, 65.7894, 38.9000, 65.8000, 10)
        >>> print(within)
        True
    """
    distance = calculate_distance(center_lat, center_lon, point_lat, point_lon)
    return distance <= radius_km


def validate_city(city: str) -> bool:
    """
    Shahar nomi O'zbekiston shaharlaridan birimi?
    
    Args:
        city: Shahar nomi
    
    Returns:
        bool: True - agar to'g'ri bo'lsa
    
    Example:
        >>> validate_city("Qarshi")
        True
        >>> validate_city("Parij")
        False
    """
    return city in UZBEKISTAN_CITIES


def get_cities_list() -> list:
    """
    O'zbekiston shaharlari ro'yxatini qaytaradi
    
    Mobil ilova uchun dropdown menu yaratishda ishlatiladi
    
    Returns:
        list: Shaharlar ro'yxati
    """
    return sorted(UZBEKISTAN_CITIES)


def format_distance(distance_km: float) -> str:
    """
    Masofani chiroyli formatda qaytaradi
    
    Args:
        distance_km: Masofa (km)
    
    Returns:
        str: Format qilingan masofa
    
    Example:
        >>> format_distance(0.5)
        '500 m'
        >>> format_distance(2.3)
        '2.3 km'
        >>> format_distance(150)
        '150 km'
    """
    if distance_km < 1:
        # 1 km dan kam bo'lsa metrda ko'rsat
        meters = int(distance_km * 1000)
        return f"{meters} m"
    elif distance_km < 10:
        # 10 km gacha 1 xona aniqlik
        return f"{distance_km:.1f} km"
    else:
        # 10 km dan ko'p bo'lsa yaxlitla
        return f"{int(distance_km)} km"


# Test funksiyasi
if __name__ == "__main__":
    print("🗺️  Location Utils Test\n")
    
    # 1. Masofa hisoblash
    print("1. Masofa hisoblash:")
    qarshi = (38.8678, 65.7894)
    toshkent = (41.2995, 69.2401)
    samarkand = (39.6542, 66.9597)
    
    distance_qt = calculate_distance(*qarshi, *toshkent)
    distance_qs = calculate_distance(*qarshi, *samarkand)
    
    print(f"   Qarshi -> Toshkent: {format_distance(distance_qt)}")
    print(f"   Qarshi -> Samarqand: {format_distance(distance_qs)}")
    
    # 2. Radius ichida?
    print("\n2. Radius tekshirish:")
    within = is_within_radius(*qarshi, *samarkand, 100)
    print(f"   Samarqand Qarshidan 100 km radius ichidami? {within}")
    
    # 3. Shahar validatsiya
    print("\n3. Shahar validatsiya:")
    print(f"   'Qarshi' to'g'rimi? {validate_city('Qarshi')}")
    print(f"   'Parij' to'g'rimi? {validate_city('Parij')}")
    
    # 4. Shaharlar ro'yxati
    print("\n4. Barcha shaharlar:")
    print(f"   Jami: {len(get_cities_list())} ta shahar")
    print(f"   Ro'yxat: {', '.join(get_cities_list()[:5])}...")
