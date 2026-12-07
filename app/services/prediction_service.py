
from app.schemas.risk import RiskRequest, RiskResponse

class ModelUnavailableError(Exception):
    pass

def analisar_risco(transacao: RiskRequest) -> RiskResponse:
    try:
        from app.ml.predictor import prever
    except (ImportError, FileNotFoundError, RuntimeError) as erro:
        raise ModelUnavailableError(
            "Modelo de Machine Learning indisponivel."
        ) from erro

    dados = transacao.model_dump()

    resultado = prever(dados)

    classificacao = (
        "SUSPEITA" if resultado["suspeita"] else "NORMAL"
    )

    return RiskResponse(
        classificacao=classificacao,
        pontuacao_risco=resultado["probabilidade"],
        modelo="RandomForest"
    )
    