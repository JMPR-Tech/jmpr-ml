
import numpy as np
import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.ml.predictor import (
    ErroValidacaoTransacao,
    preparar_transacao,
    prever
)


COLUNAS = [
    "valor",
    "idade_conta_destino_dias",
    "valor_redondo",
    "tipo_transacao_pix",
    "categoria_nao_informada"
]


def criar_transacao():
    return {
        "tipo_transacao": "PIX",
        "categoria": None,
        "valor": 1000,
        "idade_conta_destino_dias": None
    }


class ModeloFalso:

    classes_ = np.array([0, 1])

    def predict_proba(self, dados):
        return np.array([[0.13, 0.87]])


def test_preparar_transacao_normaliza_dados():
    resultado = preparar_transacao(
        criar_transacao(),
        COLUNAS
    )

    assert resultado.shape == (1, len(COLUNAS))
    assert resultado.iloc[0]["valor"] == 1000
    assert resultado.iloc[0]["valor_redondo"] == 1
    assert resultado.iloc[0]["idade_conta_destino_dias"] == -1


def test_preparar_transacao_rejeita_dados_invalidos():
    transacao = criar_transacao()
    transacao["categoria"] = 123

    with pytest.raises(ErroValidacaoTransacao):
        preparar_transacao(transacao, COLUNAS)


def test_prever_retorna_probabilidade():
    resultado = prever(
        criar_transacao(),
        ModeloFalso(),
        COLUNAS
    )

    assert resultado["suspeita"] is True
    assert resultado["probabilidade"] == 0.87


def test_prever_rejeita_modelo_sem_classe_fraude():
    modelo = ModeloFalso()
    modelo.classes_ = np.array([0])

    with pytest.raises(RuntimeError):
        prever(criar_transacao(), modelo, COLUNAS)


def test_prever_nao_converte_falha_interna_em_validacao():
    modelo = ModeloFalso()

    def falhar(dados):
        raise RuntimeError("Falha interna do modelo.")

    modelo.predict_proba = falhar

    with pytest.raises(RuntimeError):
        prever(criar_transacao(), modelo, COLUNAS)


def test_endpoint_retorna_500_em_falha_interna(monkeypatch):

    class ModeloComFalha:

        classes_ = np.array([0, 1])

        def predict_proba(self, dados):
            raise RuntimeError("Falha interna do modelo.")

    # Substitui temporariamente o modelo da aplicação
    monkeypatch.setattr(
        app.state,
        "modelo",
        ModeloComFalha(),
        raising=False
    )

    monkeypatch.setattr(
        app.state,
        "colunas",
        COLUNAS,
        raising=False
    )

    # Permite verificar a resposta HTTP 500 sem propagar a exceção
    client = TestClient(
        app,
        raise_server_exceptions=False
    )

    resposta = client.post(
        "/predict",
        json={
            "idade_cliente": 35,
            "tipo_conta": "corrente",
            "tipo_transacao": "transferencia",
            "modalidade": "pix",
            "categoria": "outros",
            "valor": 1000.0,
            "saldo_antes": 5000.0,
            "destino_novo": "sim",
            "idade_conta_destino_dias": 30,
            "transacoes_24h": 3
        }
    )

    assert resposta.status_code == 500
