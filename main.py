from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import PORT
from app.routers import stocks as stocks_router
from app.routers import debates as debates_router
from app.routers import profiles as profiles_router

app = FastAPI(
    title="TickerTalk API",
    description="Backend for TickerTalk - Indian stock investor discussions",
    version="0.1.0",
)

# CORS - allow everything for now (we can tighten later)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(stocks_router.router)
app.include_router(debates_router.router)
app.include_router(profiles_router.router)

@app.get("/")
async def root():
    return {
        "message": "TickerTalk Backend is running",
        "docs": "/docs",
        "version": "0.1.0"
    }

@app.get("/health")
async def health():
    return {"status": "ok"}

# For local development only
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=PORT, reload=True)
