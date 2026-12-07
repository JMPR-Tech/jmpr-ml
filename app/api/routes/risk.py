
import logging

from fastapi import APIRouter, HTTPException
from app.schemas.risk import RiskRequest, RiskResponse
from app.services.prediction_service import (
    analisar_risco,
    ModelUnavailableError
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1",
    tags=["Analise de Risco"]
)


@router.post("/analise-risco", response_model=RiskResponse)
def analisar_transacao(transacao: RiskRequest):
    try:
        return analisar_risco(transacao)

    except ModelUnavailableError as erro:
        raise HTTPException(
            status_code=503,
            detail=str(erro)
        ) from erro

    except Exception as erro:
        logger.exception("Falha na analise de risco")
        raise HTTPException(
            status_code=500,
            detail="Erro ao executar a analise de risco."
        ) from erro
