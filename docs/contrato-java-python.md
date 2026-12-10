# API-ML-06 - Contrato de Integracao Java e Python

## 1. Finalidade

A API de Machine Learning do Jumper Guard recebe
dados de transacoes e retorna uma estimativa de
risco utilizando o modelo Random Forest.

O Backend Java permanece responsavel pelas regras
de negocio e pela decisao sobre a transacao.

## 2. Configuracao do servico

URL local:

    http://127.0.0.1:8000

Variavel de ambiente do consumidor Java:

    ML_API_URL=http://127.0.0.1:8000

Para ativar o classificador real no Backend:

    ML_CLASSIFICADOR=real

No Spring Boot, ML_API_URL corresponde a
propriedade ml.api.url.

A configuracao permite alterar o endereco do
servico sem modificar o codigo-fonte.

Nao incluir credenciais ou segredos no repositorio.

## 3. Endpoints disponiveis

| Metodo | Endpoint | Finalidade |
| --- | --- | --- |
| GET | /health | Disponibilidade do modelo |
| POST | /api/v1/analise-risco | Analise oficial de risco |
| POST | /predict | Compatibilidade legada |
| GET | /docs | Swagger |
| GET | /openapi.json | Contrato OpenAPI |

O Backend Java deve consumir:

    POST /api/v1/analise-risco

Content-Type: application/json

## 4. Contrato de entrada

| Campo JSON | Python | Java | Obrigatorio |
| --- | --- | --- | --- |
| idade_cliente | int | Integer | Sim |
| tipo_conta | str | String | Sim |
| tipo_transacao | str | String | Sim |
| modalidade | str | String | Sim |
| categoria | str ou null | String | Nao |
| valor | float | BigDecimal | Sim |
| saldo_antes | float | BigDecimal | Sim |
| destino_novo | str | String | Sim |
| idade_conta_destino_dias | float ou null | Long | Nao |
| transacoes_24h | int | Integer | Sim |

### Regras de validacao

- idade_cliente: inteiro maior ou igual a zero.
- tipo_conta: corrente ou poupanca.
- tipo_transacao: deposito, saque ou transferencia.
- modalidade: nao_se_aplica, pix ou ted.
- valor: numero finito maior que zero.
- saldo_antes: numero finito.
- destino_novo: sim ou nao.
- idade_conta_destino_dias: numero finito nao negativo ou null.
- transacoes_24h: inteiro maior ou igual a zero.

Categorias aceitas:

- contas
- deposito
- educacao
- familia
- lazer
- mercado
- nao_informada
- outros
- salario
- saude
- transporte

A categoria tambem pode ser omitida ou nula.

A idade da conta de destino pode ser omitida ou nula.
O Java utiliza dias inteiros, aceitos pelo schema Python.

## 5. Exemplo de risco baixo

Requisicao:

    {
      "idade_cliente": 30,
      "tipo_conta": "corrente",
      "tipo_transacao": "transferencia",
      "modalidade": "pix",
      "categoria": null,
      "valor": 150.0,
      "saldo_antes": 3500.0,
      "destino_novo": "nao",
      "idade_conta_destino_dias": 365,
      "transacoes_24h": 2
    }

Resposta HTTP 200:

    {
      "classificacao": "NORMAL",
      "nivel_risco": "BAIXO",
      "pontuacao_risco": 0.0,
      "modelo": "RandomForest"
    }

## 6. Exemplo de risco alto

Requisicao:

    {
      "idade_cliente": 72,
      "tipo_conta": "corrente",
      "tipo_transacao": "transferencia",
      "modalidade": "pix",
      "categoria": null,
      "valor": 15000.0,
      "saldo_antes": 16000.0,
      "destino_novo": "sim",
      "idade_conta_destino_dias": 1,
      "transacoes_24h": 25
    }

Resposta HTTP 200:

    {
      "classificacao": "SUSPEITA",
      "nivel_risco": "ALTO",
      "pontuacao_risco": 0.78,
      "modelo": "RandomForest"
    }

## 7. Contrato de saida

| Campo | Tipo Python | Tipo Java |
| --- | --- | --- |
| classificacao | str | String |
| nivel_risco | str | String |
| pontuacao_risco | float | BigDecimal |
| modelo | str | String |

Classificacoes:

- NORMAL / BAIXO: probabilidade original inferior a 0.5.
- SUSPEITA / ALTO: probabilidade original maior ou igual a 0.5.

A pontuacao varia entre zero e um.

O campo modelo identifica atualmente RandomForest.
Nao representa uma versao numerica do artefato.

## 8. Tratamento de erros

| HTTP | Significado |
| --- | --- |
| 200 | Requisicao processada |
| 422 | Entrada invalida |
| 500 | Falha interna |
| 503 | Modelo indisponivel |

Exemplo HTTP 422:

    {
      "detail": [
        {
          "loc": ["body", "valor"],
          "type": "missing",
          "msg": "Campo ausente ou invalido."
        }
      ]
    }

Erros de validacao do predictor tambem podem
retornar detail no formato string.

Exemplo HTTP 500:

    {
      "detail": "Erro ao executar a analise de risco."
    }

Exemplo HTTP 503:

    {
      "detail": "Modelo de Machine Learning indisponivel."
    }

O endpoint /health retorna status UP com HTTP 200
ou status DOWN com HTTP 503.

Erros nao devem ser interpretados como risco baixo.

A politica de contingencia, incluindo pausa
preventiva, pertence ao Backend Java e depende
da validacao das regras de negocio da equipe.

## 9. Integracao Java

Componentes:

- MlClient.java
- MlRequestDTO.java
- MlResponseDTO.java
- ClassificadorRiscoMl.java

O MlClient utiliza RestClient para enviar
requisicoes HTTP ao endpoint oficial.

O Backend interpreta nivel_risco e aplica
as regras de negocio.

Falhas HTTP e de comunicacao sao encapsuladas
em MlIntegracaoException pelo cliente Java.

Timeout e contingencia devem ser validados
no Backend antes da liberacao definitiva.

## 10. Instalacao e execucao local

Criar ambiente virtual:

    python -m venv .venv

Ativar no Windows PowerShell:

    .\.venv\Scripts\Activate.ps1

Instalar dependencias:

    python -m pip install -r requirements.txt

Iniciar a API:

    python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

Swagger:

    http://127.0.0.1:8000/docs

OpenAPI:

    http://127.0.0.1:8000/openapi.json

Executar testes:

    python -m pytest -v --tb=short

## 11. Limitacoes

A pontuacao representa uma estimativa de risco,
nao uma confirmacao de fraude.

A API nao executa transferencias financeiras.

A validacao local nao substitui a homologacao,
os testes de seguranca e a validacao em producao.