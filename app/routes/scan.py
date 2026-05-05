from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database.db_dependency import get_db
from app.services.scanner_service import perform_scan
from app.utils.auth_bearer import verify_token
from app.models.scan_model import ScanHistory

router = APIRouter()


class ScanRequest(BaseModel):
    username: str
    email: str


@router.post("/scan")
def scan_user(
    data: ScanRequest,
    user=Depends(verify_token),
    db: Session = Depends(get_db)
):

    result = perform_scan(
        data.username,
        data.email,
        db,
        user["sub"]
    )

    return result


@router.get("/history")
def get_history(
    user=Depends(verify_token),
    db: Session = Depends(get_db)
):

   history = db.query(
    ScanHistory
).filter(
    ScanHistory.email == user["sub"]
).all()