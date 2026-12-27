from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app import modeller
from app.veritabani import Base, engine
from app.yonlendiriciler import auth, tanimlar, etkinlikler, favoriler

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(
    title="Biletdex API",
    description="Etkinlik Bilet Fiyatlarını platformlar arası karşılaştırma servisi",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://biletdex.web.app",
        "https://biletdex.firebaseapp.com",
        ],
    allow_credentials = True,
    allow_methods = ["*"],
    allow_headers = ["*"],
    expose_headers = ["X-Toplam-Kayit"]
)

@app.get("/saglik", tags=["sistem"])
def saglik_kontrolü() -> dict[str, str]:
    return {"durum": "calisiyor"}

app.include_router(auth.router)

app.include_router(tanimlar.router)

app.include_router(etkinlikler.router)

app.include_router(favoriler.router)