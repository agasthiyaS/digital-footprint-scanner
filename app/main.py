from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.scan import router as scan_router
from app.database.database import engine
from app.models.scan_model import ScanHistory
from app.models.user_model import User
from app.routes.auth import router as auth_router


app = FastAPI()

ScanHistory.metadata.create_all(bind=engine)
User.metadata.create_all(bind=engine)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(scan_router)
app.include_router(auth_router)

@app.get("/")
def home():
    return {"message": "Backend running successfully"}