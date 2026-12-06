
from fastapi import FastAPI

app = FastAPI(
    title="Jumper Guard - API de Machine Learning",
    description="API para análise de risco de transações Pix",
    version="1.0.0"
)


@app.get("/health")
def health_check():
    return {
        "status": "UP",
        "service": "jumper-guard-ml"
    }
