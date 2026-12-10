import pytest

from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app

ENDPOINT = "/api/v1/analise-risco"

TRANSACAO = {
    "idade_cliente": 30,
    "tipo_conta": "corrente",
    "tipo_transacao": "transferencia",
    "modalidade": "pix",
    "categoria": None,
    "valor": 150.0,
    "saldo_antes": 3500.0,
    "destino_novo": "nao",
    "idade_conta_destino_dias": 365,
    "transacoes_24h": 2,
}

@pytest.fixture
def client():
    with TestClient(app) as cliente:
        yield cliente

@pytest.mark.parametrize("campo, valor", [
    ("idade_cliente", 30.5),
    ("transacoes_24h", 2.5),
    ("idade_cliente", None),
    ("valor", None),
    ("saldo_antes", None),
    ("destino_novo", None),
    ("valor", []),
    ("saldo_antes", {}),
])
def test_validacao_complementar(client, campo, valor):
    dados = TRANSACAO.copy()
    dados[campo] = valor

    with patch(
        "app.api.routes.risk.analisar_risco"
    ) as servico:
        resposta = client.post(ENDPOINT, json=dados)

    assert resposta.status_code == 422
    servico.assert_not_called()

@pytest.mark.parametrize("endpoint", [
    ENDPOINT,
    "/predict",
])
def test_json_malformado(client, endpoint):
    resposta = client.post(
        endpoint,
        content='{"valor": "DADO_CONFIDENCIAL"',
        headers={"Content-Type": "application/json"},
    )

    assert resposta.status_code == 422
    assert "DADO_CONFIDENCIAL" not in resposta.text

def test_formato_seguro_erro_validacao(client):
    dados = TRANSACAO.copy()
    dados["valor"] = "TOKEN_CONFIDENCIAL_TESTE"

    resposta = client.post(ENDPOINT, json=dados)

    assert resposta.status_code == 422
    assert "TOKEN_CONFIDENCIAL_TESTE" not in resposta.text

    erros = resposta.json()["detail"]

    assert isinstance(erros, list)
    assert erros

    for erro in erros:
        assert set(erro.keys()) == {"loc", "type", "msg"}

@pytest.mark.parametrize("atributo", [
    "modelo",
    "colunas",
])
def test_indisponibilidade_parcial(
    client, monkeypatch, atributo
):
    monkeypatch.setattr(app.state, atributo, None)

    health = client.get("/health")

    assert health.status_code == 503
    assert health.json() == {
        "status": "DOWN",
        "service": "jumper-guard-ml",
    }

    resposta = client.post(ENDPOINT, json=TRANSACAO)

    assert resposta.status_code == 503
    assert resposta.json() == {
        "detail": "Modelo de Machine Learning indisponivel."
    }

def test_recuperacao_apos_falha_previsao(client):
    with patch(
        "app.services.prediction_service.prever",
        side_effect=RuntimeError(
            "INFORMACAO_INTERNA_CONFIDENCIAL"
        ),
    ):
        falha = client.post(ENDPOINT, json=TRANSACAO)

    assert falha.status_code == 500
    assert "INFORMACAO_INTERNA_CONFIDENCIAL" not in falha.text

    resposta = client.post(ENDPOINT, json=TRANSACAO)

    assert resposta.status_code == 200
    assert resposta.json()["classificacao"] == "NORMAL"

def test_tipos_resposta_sucesso(client):
    resposta = client.post(ENDPOINT, json=TRANSACAO)

    assert resposta.status_code == 200

    dados = resposta.json()

    assert isinstance(dados["classificacao"], str)
    assert isinstance(dados["nivel_risco"], str)
    assert type(dados["pontuacao_risco"]) in (int, float)
    assert isinstance(dados["modelo"], str)

    assert 0 <= dados["pontuacao_risco"] <= 1
