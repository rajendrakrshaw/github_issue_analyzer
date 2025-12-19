from fastapi import FastAPI
from app.api.endpoints import router
from app.core.database import Base, engine
from app.core.config import settings

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.PROJECT_NAME, version=settings.PROJECT_VERSION)

app.include_router(router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the GitHub Issue Analyzer API. Use /scan to fetch issues and /analyze to process them."}
