# Jumper Guard — API de Machine Learning

API desenvolvida em Python com FastAPI para análise de risco de transações Pix, utilizando um modelo de Machine Learning para identificar possíveis fraudes.

## Objetivo

Disponibilizar um serviço de previsão que recebe dados de uma transação Pix e retorna a classificação de suspeita de fraude, acompanhada da probabilidade calculada pelo modelo.

## Tecnologias utilizadas

- Python
- FastAPI
- Pandas
- Scikit-learn
- Joblib
- Pydantic
- Pytest
- Uvicorn

## Estrutura do projeto

```text
jmpr-ml/
├── app/
│   ├── __init__.py
│   ├── main.py
│   └── ml/
│       ├── __init__.py
│       ├── model_loader.py
│       └── predictor.py
├── artifacts/
│   ├── modelo_fraude.joblib
│   └── colunas.joblib
├── tests/
│   ├── test_model_loader.py
│   └── test_predictor.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Instalação e execução

### 1. Clonar o repositório

```bash
git clone <URL_DO_REPOSITORIO>
cd jmpr-ml
```

### 2. Criar ambiente virtual

```bash
python -m venv .venv
```

### 3. Ativar o ambiente virtual

Linux/macOS:

```bash
source .venv/bin/activate
```

Windows:

```bash
.venv\Scripts\activate
```

### 4. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 5. Executar a API

```bash
uvicorn app.main:app --reload
```

A API estará disponível em:

```text
http://127.0.0.1:8000
```

Documentação interativa (Swagger):

```text
http://127.0.0.1:8000/docs
```

## Endpoints

### GET /health

Verifica se a API está funcionando.

Resposta:

```json
{
  "status": "UP",
  "service": "jumper-guard-ml"
}
```

### POST /predict

Recebe os dados de uma transação Pix e retorna a análise de risco.

Exemplo de requisição:

```json
{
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
```

Exemplo de resposta:

```json
{
  "suspeita": true,
  "probabilidade": 0.57
}
```

*Os valores apresentados são ilustrativos.*

## Validação e tratamento de erros

O endpoint `/predict` valida os dados recebidos e aceita apenas as categorias previstas pelo modelo.

- **HTTP 422 (Unprocessable Entity):** retornado quando os dados enviados apresentam erros de validação, como campos inválidos ou valores fora das categorias permitidas.
- **HTTP 500 (Internal Server Error):** utilizado para falhas internas durante o processamento da previsão.

A API utiliza a exceção personalizada `ErroValidacaoTransacao` para diferenciar erros de entrada de falhas internas do modelo.

## Testes automatizados

O projeto utiliza Pytest para validar o carregamento do modelo e o processamento das transações.

Para executar os testes:

```bash
python -m pytest -v
```

Os testes verificam:

- Ausência dos arquivos do modelo e das colunas.
- Falhas no carregamento dos arquivos.
- Incompatibilidade na quantidade e nos nomes das colunas.
- Normalização e preparação dos dados da transação.
- Rejeição de dados inválidos.
- Cálculo da probabilidade de fraude.
- Comportamento diante de modelos sem a classe de fraude.
- Propagação de falhas internas do modelo.
- Retorno HTTP 500 quando ocorre uma falha interna durante a previsão.

**Resultado da execução:** 11 testes aprovados.

## Projeto

**Jumper Guard — Análise de risco de transações Pix com Machine Learning.**