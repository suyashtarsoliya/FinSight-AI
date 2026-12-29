from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routes.stocks import router as stocks_router

from backend.routes.analysis import router as analysis_router
from backend.routes.prediction import router as prediction_router
from backend.routes.fundamentals import router as fundamentals_router
from backend.routes.portfolio import router as portfolio_router
from backend.routes.mutual_funds import router as mutual_funds_router
from backend.routes.mutual_fund_comparison import router as mutual_fund_comparison_router
from backend.routes.sip import router as sip_router


# Create FastAPI application
app = FastAPI(
    title="FinSight AI API",
    description="Indian Stock Market Analysis Platform",
    version="1.0.0"
)


# Frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routes
app.include_router(stocks_router)
app.include_router(analysis_router)
app.include_router(prediction_router)
app.include_router(fundamentals_router)
app.include_router(portfolio_router)
app.include_router(mutual_funds_router)
app.include_router(mutual_fund_comparison_router)
app.include_router(sip_router)

@app.get("/")
def home():
    return {
        "message": "Welcome to FinSight AI Backend",
        "status": "Running"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "FinSight AI",
        "backend": "FastAPI"
    }