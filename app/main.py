import httpx

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers.classify import router as classify_router
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app: FastAPI):
    # STARTUP
    app.state.client = httpx.AsyncClient()
    yield
    # SHUTDOWN
    await app.state.client.aclose()
app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_headers=["*"],
    allow_methods=["*"],
)


app.include_router(classify_router, prefix='/api')

@app.get("/")
def home():
    return "Welcome to the gender-classifier API"
