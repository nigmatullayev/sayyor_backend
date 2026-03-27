"""
Backend Architecture (qisqacha):
- Routers: app/routers/* (HTTP layer)
- Services: app/services/* (business logic)
- Models: app/database.py (SQLAlchemy)
- Schemas: app/schemas.py (Pydantic request/response)
- Auth: app/auth.py (JWT + role checks)
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from contextlib import asynccontextmanager

from app.database import init_db
from app.config import settings
from app.routers import auth, services, orders, chat, master, user, admin, search, notifications, meta

# Database initialization on startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("🔄 Database sozlanmoqda...")
    init_db()
    print("✅ Database tayyor!")
    yield
    # Shutdown
    print("👋 Server yopilmoqda...")

# FastAPI app
app = FastAPI(
    title="Xizmat Bozori API",
    description="Service marketplace backend API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,  # Production'da faqat kerakli domenlarni kiriting!
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)

# Routers
from fastapi.staticfiles import StaticFiles

# Create uploads directory if it doesn't exist
import os
if not os.path.exists("uploads"):
    os.makedirs("uploads")

# Mount static files
app.mount("/api/uploads", StaticFiles(directory="uploads"), name="uploads")

app.include_router(auth.router, prefix="/api")
app.include_router(services.router, prefix="/api")
app.include_router(orders.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(master.router, prefix="/api")
app.include_router(user.router, prefix="/api")
app.include_router(admin.router, prefix="/api")
app.include_router(search.router, prefix="/api")
app.include_router(meta.router, prefix="/api")
app.include_router(notifications.router, prefix="/api")

# Root endpoint
@app.get("/")
async def root():
    return {
        "success": True,
        "message": "Xizmat Bozori API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "auth": "/api/auth",
            "services": "/api/services",
            "orders": "/api/orders",
            "chat": "/api/chat",
            "master": "/api/master",
            "user": "/api/user"
        }
    }

# Health check
@app.get("/health")
async def health_check():
    return {
        "success": True,
        "message": "Server ishlayapti!",
        "status": "healthy"
    }

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Serverda xatolik yuz berdi!",
            "error": str(exc) if settings.DEBUG else None
        }
    )

# 404 handler
@app.exception_handler(404)
async def not_found_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=404,
        content={
            "success": False,
            "message": "Endpoint topilmadi!"
        }
    )

if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════╗
║   🚀 XIZMAT BOZORI API                      ║
║                                              ║
║   📍 URL: http://localhost:8000             ║
║   📚 Docs: http://localhost:8000/docs       ║
║   🌐 Environment: Development                ║
║   💾 Database: PostgreSQL                    ║
║                                              ║
║   API Endpoints:                             ║
║   POST /api/auth/send-otp                    ║
║   POST /api/auth/verify-otp                  ║
║   GET  /api/services                         ║
║   POST /api/orders                           ║
║   GET  /api/chat/{order_id}                  ║
║                                              ║
╚══════════════════════════════════════════════╝
    """)
    
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )