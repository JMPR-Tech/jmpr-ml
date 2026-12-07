from fastapi import FastAPI
from app.api.routes.risk import router as risk_router


app = FastAPI(
    title="Jumper Guard - API de Machine Learning",
    description="API para análise de risco de transações Pix",
    version="1.0.0"
)

app.include_router(risk_router)


@app.get("/health")
def health_check():
    return {
        "status": "UP",
        "service": "jumper-guard-ml"
    }
