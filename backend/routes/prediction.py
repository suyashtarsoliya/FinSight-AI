from fastapi import APIRouter
from backend.services.prediction_service import predict_stock

router = APIRouter(
    prefix="/api/stocks",
    tags=["Stock Prediction"]
)


@router.get("/{symbol}/prediction")
def stock_prediction(symbol: str):
    return predict_stock(symbol)