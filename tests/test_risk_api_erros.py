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
    assert resposta.json()["classificacao"] in ("NORMAL", "SUSPEITA")

def test_tipos_resposta_sucesso(client):
    resposta = client.post(ENDPOINT, json=TRANSACAO)

    assert resposta.status_code == 200

    dados = resposta.json()

    assert isinstance(dados["classificacao"], str)
    assert isinstance(dados["nivel_risco"], str)
    assert type(dados["pontuacao_risco"]) in (int, float)
    assert isinstance(dados["modelo"], str)

    assert 0 <= dados["pontuacao_risco"] <= 1



@pytest.mark.parametrize(
    "idade",
    [0, 1, 365, None, 9223372036854775807],
)
def test_idade_conta_destino_valida(client, idade):
    dados = TRANSACAO.copy()
    dados["idade_conta_destino_dias"] = idade

    resposta = client.post(ENDPOINT, json=dados)

    assert resposta.status_code == 200
    assert resposta.json()["classificacao"] in (
        "NORMAL", "SUSPEITA"
    )


@pytest.mark.parametrize(
    "idade",
    [0.5, 30.5, 365.9, "invalido", 9223372036854775808],
)
def test_idade_conta_destino_invalida(client, idade):
    dados = TRANSACAO.copy()
    dados["idade_conta_destino_dias"] = idade

    resposta = client.post(ENDPOINT, json=dados)

    assert resposta.status_code == 422
    assert any(
        erro["loc"][-1] == "idade_conta_destino_dias"
        for erro in resposta.json()["detail"]
    )
