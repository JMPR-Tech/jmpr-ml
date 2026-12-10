# Contrato de integração Java e Python

## Finalidade

A API de Machine Learning do Jumper Guard recebe dados
de transações e retorna uma estimativa de risco utilizando
o modelo Random Forest.

O Backend Java permanece responsável pelas regras de
negócio e pela decisão sobre a execução da transação.

## Configuração do serviço

URL local:

    http://127.0.0.1:8000

No Windows PowerShell:

    $env:ML_API_URL = "http://127.0.0.1:8000"
    $env:ML_CLASSIFICADOR = "real"

No Linux ou macOS:

    export ML_API_URL=http://127.0.0.1:8000
    export ML_CLASSIFICADOR=real

As variáveis devem ser definidas no ambiente de execução
do Backend Java.

A variável ML_API_URL corresponde à propriedade
ml.api.url do Spring Boot.

A URL deve conter somente o endereço base do serviço,
sem acrescentar o caminho do endpoint.

A propriedade ML_CLASSIFICADOR permite selecionar
o classificador real ou simulado.

Não incluir credenciais ou segredos no repositório.

## Endpoints disponíveis

| Método | Endpoint | Finalidade |
| --- | --- | --- |
| GET | /health | Disponibilidade do modelo |
| POST | /api/v1/analise-risco | Análise oficial de risco |
| POST | /predict | Compatibilidade legada |
| GET | /docs | Documentação Swagger |
| GET | /openapi.json | Especificação OpenAPI |

O Backend Java deve consumir:

    POST /api/v1/analise-risco

Content-Type: application/json

## Contrato de entrada

| Campo JSON | Python | Java | Obrigatório |
| --- | --- | --- | --- |
| idade_cliente | int | Integer | Sim |
| tipo_conta | str | String | Sim |
| tipo_transacao | str | String | Sim |
| modalidade | str | String | Sim |
| categoria | str ou null | String | Não |
| valor | float | BigDecimal | Sim |
| saldo_antes | float | BigDecimal | Sim |
| destino_novo | str | String | Sim |
| idade_conta_destino_dias | int ou null | Long | Não |
| transacoes_24h | int | Integer | Sim |

### Regras de validação

- idade_cliente: inteiro não negativo.
- tipo_conta: corrente ou poupanca.
- tipo_transacao: deposito, saque ou transferencia.
- modalidade: nao_se_aplica, pix ou ted.
- valor: número finito maior que zero.
- saldo_antes: número finito.
- destino_novo: sim ou nao.
- idade_conta_destino_dias: inteiro não negativo, limitado ao valor máximo de Long, ou null.
- transacoes_24h: inteiro não negativo.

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

A categoria pode ser omitida ou nula.
A idade da conta de destino também é opcional.

O contrato utiliza dias inteiros nos dois serviços:
int no Python e Long no Java.

Valores fracionários e negativos são rejeitados.
O limite superior corresponde ao máximo de Long
do Java: 9223372036854775807.

O campo permanece opcional e aceita null.
A conversão interna para float e o preenchimento
de valores ausentes com -1 são preservados no
pré-processamento do modelo.

### Convenções para transações Pix

- tipo_transacao: transferencia.
- modalidade: pix.
- categoria: pode ser null.

O campo transacoes_24h contabiliza as tentativas da
conta de origem nas últimas 24 horas corridas,
independentemente do status, incluindo a transação
atual uma única vez.

Essa convenção operacional foi definida pela equipe,
pois o dataset original não explicita esses critérios.

O cálculo é responsabilidade do Backend Java.

## Exemplo de risco baixo

Requisição:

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

## Exemplo de risco alto

Requisição:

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

Os exemplos foram validados com o artefato atual.
As pontuações podem mudar após um novo treinamento.

## Contrato de saída

| Campo | Python | Java |
| --- | --- | --- |
| classificacao | str | String |
| nivel_risco | str | String |
| pontuacao_risco | float | BigDecimal |
| modelo | str | String |

Classificações:

- NORMAL / BAIXO: probabilidade original inferior a 0,5.
- SUSPEITA / ALTO: probabilidade original maior ou igual a 0,5.

A pontuação varia entre zero e um.
A classificação ocorre antes do arredondamento.

O campo modelo identifica atualmente RandomForest,
não uma versão numérica do artefato.

## Tratamento de erros

| HTTP | Significado |
| --- | --- |
| 200 | Requisição processada |
| 422 | Entrada inválida |
| 500 | Falha interna durante a previsão |
| 503 | Modelo indisponível |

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

Erros de validação do predictor também podem
retornar detail como string.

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

Falhas de comunicação não devem ser interpretadas
automaticamente como risco baixo.

A política de contingência, incluindo a Pausa Preventiva,
pertence ao Backend Java e deve ser validada na homologação.

## Componentes da integração Java

- MlClient.java
- MlRequestDTO.java
- MlResponseDTO.java
- ClassificadorRiscoMl.java

O MlClient utiliza RestClient para enviar requisições
ao endpoint oficial.

O Backend interpreta nivel_risco e aplica as regras
de negócio.

Falhas HTTP e de comunicação são encapsuladas
em MlIntegracaoException pelo cliente Java.

Timeout e contingência devem ser validados no Backend
antes da liberação definitiva.

## Instalação e execução local

Clonar o repositório:

    git clone https://github.com/JMPR-Tech/jmpr-ml.git
    cd jmpr-ml

Criar ambiente virtual:

    python -m venv .venv

Ativar no Windows PowerShell:

    .\.venv\Scripts\Activate.ps1

Ativar no Linux ou macOS:

    source .venv/bin/activate

Instalar dependências:

    python -m pip install -r requirements.txt

Iniciar a API:

    python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

Swagger:

    http://127.0.0.1:8000/docs

OpenAPI:

    http://127.0.0.1:8000/openapi.json

Executar testes:

    python -m pytest -v --tb=short

## Limitações

A pontuação representa uma estimativa de risco,
não uma confirmação de fraude.

A API não executa transferências financeiras.

A validação local não substitui a homologação,
os testes de segurança e a validação em produção.
