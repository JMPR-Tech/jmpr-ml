from fastapi import FastAPI

from app.api.routes.risk import router as risk_router
from app.schemas.risk import RiskRequest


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


@app.post("/predict")
def predict(transacao: RiskRequest):
    from app.ml.predictor import prever

    resultado = prever(transacao.model_dump())

    return resultado