import logging

from app.schemas.risk import RiskRequest, RiskResponse
from app.ml.predictor import (
    prever,
    ErroValidacaoTransacao
)


logger = logging.getLogger(__name__)

MODELO_VERSAO = "RandomForest"


class ModelUnavailableError(Exception):
    pass


class PredictionError(Exception):
    pass


def analisar_risco(
    transacao: RiskRequest,
    modelo,
    colunas
) -> RiskResponse:

    if modelo is None or colunas is None:
        raise ModelUnavailableError(
            "Modelo de Machine Learning indisponivel."
        )

    dados = transacao.model_dump()

    try:
        resultado = prever(
            dados,
            modelo,
            colunas
        )

    except ErroValidacaoTransacao:
        raise

    except ValueError as erro:
        logger.exception(
            "Falha interna durante a previsao."
        )

        raise PredictionError(
            "Erro ao executar a analise de risco."
        ) from erro

    suspeita = resultado["suspeita"]

    classificacao = (
        "SUSPEITA" if suspeita else "NORMAL"
    )

    nivel_risco = (
        "ALTO" if suspeita else "BAIXO"
    )

    return RiskResponse(
        classificacao=classificacao,
        nivel_risco=nivel_risco,
        pontuacao_risco=resultado["probabilidade"],
        modelo=MODELO_VERSAO
    )