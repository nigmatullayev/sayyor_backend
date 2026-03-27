"""
Default Categories va Services - Seed Data
50+ xizmat turi bilan
"""

DEFAULT_CATEGORIES_AND_SERVICES = [
    {
        "name_uz": "Santexnik",
        "icon": "🔧",
        "services": [
            "Quvur o'rnatish",
            "Vannaxona ta'mirlash",
            "Qozon o'rnatish",
            "Kanalizatsiya tozalash",
            "Kran ta'mirlash",
            "Suv filtri o'rnatish",
            "Suv quvurlari almashtirish",
            "Dush kabina o'rnatish"
        ]
    },
    {
        "name_uz": "Elektrchi",
        "icon": "⚡",
        "services": [
            "Rozetka o'rnatish",
            "Lyustra o'rnatish",
            "Elektr simlarini almashtirish",
            "Elektr schyotchigi o'rnatish",
            "Generator o'rnatish",
            "Konditsioner elektr ulanishi",
            "Stabilizator o'rnatish",
            "Elektr qalqoni o'rnatish"
        ]
    },
    {
        "name_uz": "Qurilishchi",
        "icon": "🏗️",
        "services": [
            "Devor yasash",
            "Gips karton o'rnatish",
            "Shiftka o'rnatish",
            "Bo'yoq ishlari",
            "Poydevor quyish",
            "Tom yopish",
            "Beton quyish",
            "G'isht terish"
        ]
    },
    {
        "name_uz": "Ta'mirchi (Remont)",
        "icon": "🔨",
        "services": [
            "Eshik o'rnatish",
            "Deraza o'rnatish",
            "Mebel yig'ish",
            "Pol qoplash (laminat)",
            "Kafel yopish",
            "Linoleum yopish",
            "Potolok o'rnatish",
            "Derazalarni izolyatsiya qilish"
        ]
    },
    {
        "name_uz": "Konditsioner ustasi",
        "icon": "❄️",
        "services": [
            "Konditsioner o'rnatish",
            "Konditsioner tozalash",
            "Konditsioner ta'mirlash",
            "Gaz quyish (freon)",
            "Konditsioner diagnostikasi",
            "Drenaj tizimi tozalash"
        ]
    },
    {
        "name_uz": "Avtomexanik",
        "icon": "🚗",
        "services": [
            "Avtomobil diagnostikasi",
            "Dvigatel ta'mirlash",
            "Tormoz ta'mirlash",
            "Akkumulyator almashtirish",
            "Moy almashtirish",
            "Suspenziya ta'mirlash",
            "Shinalar almashtirish",
            "Avtomobil elektrikasi"
        ]
    },
    {
        "name_uz": "Kompyuter ustasi",
        "icon": "💻",
        "services": [
            "Kompyuter ta'mirlash",
            "Windows o'rnatish",
            "Antivirus o'rnatish",
            "Ma'lumot qayta tiklash",
            "Printer ta'mirlash",
            "Kompyuter tozalash",
            "SSD o'rnatish",
            "Internet sozlash"
        ]
    },
    {
        "name_uz": "Mebel ustasi",
        "icon": "🪑",
        "services": [
            "Mebel yasash (maxsus buyurtma)",
            "Shkaf o'rnatish",
            "Kuxnya mebelini o'rnatish",
            "Divan ta'mirlash",
            "Mebel qayta tikish",
            "Mebel bo'yash",
            "Stol yasash",
            "Javon o'rnatish"
        ]
    },
    {
        "name_uz": "Bog'bon",
        "icon": "🌱",
        "services": [
            "Daraxt ekish",
            "O't o'chirish (maysazor)",
            "Gul ekish",
            "Daraxt kesish",
            "Bog' ta'mirlash",
            "Suv tizimi o'rnatish (sug'orish)",
            "Hovli landshaft dizayni"
        ]
    },
    {
        "name_uz": "Tozalovchi",
        "icon": "🧹",
        "services": [
            "Uy tozalash",
            "Oyna tozalash",
            "Kemikli tozalash (general cleaning)",
            "Ofis tozalash",
            "Qurilishdan keyin tozalash",
            "Gilam yuvish",
            "Polni jilo qilish"
        ]
    },
    {
        "name_uz": "Usta (Maishiy texnika)",
        "icon": "🔌",
        "services": [
            "Muzlatgich ta'mirlash",
            "Kir yuvish mashinasi ta'mirlash",
            "Gaz plitasini ta'mirlash",
            "Mikroto'lqinli pech ta'mirlash",
            "Changyutgich ta'mirlash",
            "Televizor ta'mirlash"
        ]
    },
    {
        "name_uz": "Oshpaz (Cook)",
        "icon": "👨‍🍳",
        "services": [
            "To'y uchun oshpazlik",
            "Kundalik ovqat tayyorlash",
            "Maxsus dietik ovqatlar",
            "Tortlar pishirish",
            "Milliy taomlar",
            "Catering xizmati"
        ]
    },
    {
        "name_uz": "Haydovchi (Driver)",
        "icon": "🚕",
        "services": [
            "Taksi xizmati",
            "Shaxsiy haydovchi",
            "Yuk tashish (kichik)",
            "Aeroportga olib borish",
            "Sayohat uchun transport"
        ]
    },
    {
        "name_uz": "Fotograf/Videograf",
        "icon": "📸",
        "services": [
            "To'y suratga olish",
            "Videografiya",
            "Portret suratga olish",
            "Maxsulot suratga olish",
            "Video montaj",
            "Foto retush"
        ]
    },
    {
        "name_uz": "Dizayner",
        "icon": "🎨",
        "services": [
            "Interer dizayni",
            "Grafik dizayn",
            "Logo yaratish",
            "3D modellashtirish",
            "Landshaft dizayni",
            "Web dizayn"
        ]
    }
]


def get_default_data():
    """Default categories va services qaytarish"""
    return DEFAULT_CATEGORIES_AND_SERVICES


def seed_categories_and_services(db):
    """Database'ga default categories va services qo'shish"""
    from app.database import Category, ServiceType

    existing = db.query(Category).first()
    if existing:
        return

    for idx, category_data in enumerate(DEFAULT_CATEGORIES_AND_SERVICES, start=1):
        category = Category(
            name_uz=category_data["name_uz"],
            icon=category_data.get("icon"),
            sort_order=idx,
            is_active=True,
        )
        db.add(category)
        db.flush()

        for service_name in category_data["services"]:
            service = ServiceType(
                category_id=category.id,
                name_uz=service_name,
                is_default=True,
                is_active=True,
                created_by="system",
            )
            db.add(service)

    db.commit()
