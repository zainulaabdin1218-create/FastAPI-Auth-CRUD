from fastapi import APIRouter, HTTPException
from app.main import cursor 

router = APIRouter()




router.get("/")
def root():
    return {"message": "Product API is running "}