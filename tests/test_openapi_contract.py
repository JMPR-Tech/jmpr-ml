import pytest

from app.main import app


@pytest.mark.parametrize(
    "rota, metodo, codigos",
    [
        ("/health", "get", {"200", "503"}),
        (
            "/api/v1/analise-risco",
            "post",
            {"200", "422", "500", "503"},
        ),
        (
            "/predict",
            "post",
            {"200", "422", "500", "503"},
        ),
    ],
)
def test_codigos_http_documentados(rota, metodo, codigos):
    respostas = app.openapi()["paths"][rota][metodo]["responses"]
    assert codigos.issubset(respostas)


def test_campos_obrigatorios_documentados():
    schema = app.openapi()["components"]["schemas"]["RiskRequest"]

    assert set(schema["required"]) == {
        "idade_cliente",
        "tipo_conta",
        "tipo_transacao",
        "modalidade",
        "valor",
        "saldo_antes",
        "destino_novo",
        "transacoes_24h",
    }


def test_contrato_saida_documentado():
    schema = app.openapi()["components"]["schemas"]["RiskResponse"]

    assert set(schema["required"]) == {
        "classificacao",
        "nivel_risco",
        "pontuacao_risco",
        "modelo",
    }


def test_schema_erro_sem_campos_internos():
    schema = app.openapi()["components"]["schemas"]["CampoInvalido"]

    assert set(schema["properties"]) == {
        "loc",
        "type",
        "msg",
    }


def test_schema_pontuacao_risco():
    schema = app.openapi()["components"]["schemas"]["RiskResponse"]
    pontuacao = schema["properties"]["pontuacao_risco"]

    assert pontuacao["minimum"] == 0
    assert pontuacao["maximum"] == 1



def test_schema_idade_conta_destino_dias():
    schema = app.openapi()["components"]["schemas"]["RiskRequest"]
    campo = schema["properties"]["idade_conta_destino_dias"]

    assert "idade_conta_destino_dias" not in schema["required"]

    tipos = {item["type"] for item in campo["anyOf"]}
    assert tipos == {"integer", "null"}

    inteiro = next(
        item for item in campo["anyOf"]
        if item["type"] == "integer"
    )

    assert inteiro["minimum"] == 0
    assert inteiro["maximum"] == 9223372036854775807
