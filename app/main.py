from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.middleware.jwt_middleware import JWTMiddleware
from app.routes import auth_routes, user_routes, post_routes, social_routes, message_routes, artist_routes
from app.config import settings
from pathlib import Path

app = FastAPI(title="Noir Grove API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.add_middleware(JWTMiddleware)

# 로컬 이미지 서빙
Path("uploads/images").mkdir(parents=True, exist_ok=True)
Path("uploads/posts").mkdir(parents=True, exist_ok=True)
Path("uploads/messages").mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

app.include_router(auth_routes.router)
app.include_router(user_routes.router)
app.include_router(post_routes.router)
app.include_router(social_routes.router)
app.include_router(message_routes.router)
app.include_router(artist_routes.router)

@app.get("/health")
def health_check():
    return {"status": "healthy"}
