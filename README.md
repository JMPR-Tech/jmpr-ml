# Jumper Guard - API de Machine Learning

API de Machine Learning desenvolvida em Python para análise de risco de transações Pix, como parte do Projeto Final Elas Tech.

## Objetivo

Identificar transações Pix com possíveis indícios de fraude por meio de um modelo de classificação treinado com dados de transações financeiras.

A API recebe os dados de uma transação, realiza o pré-processamento necessário e retorna uma análise de risco.

## Tecnologias utilizadas

- Python
- FastAPI
- Scikit-learn
- Pandas
- NumPy
- Joblib
- Uvicorn
- Pytest

## Estrutura do projeto

```text
jmpr-ml/
├── app/
│   ├── main.py
│   └── ml/
│       ├── model_loader.py
│       └── predictor.py
├── artifacts/
│   ├── modelo_fraude.joblib
│   └── colunas.joblib
├── tests/
│   └── test_model_loader.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Modelo de Machine Learning

O projeto utiliza um modelo de classificação **Random Forest**, treinado na etapa de desenvolvimento do modelo.

Os arquivos utilizados pela API são:

- `modelo_fraude.joblib`: modelo de Machine Learning treinado.
- `colunas.joblib`: relação das colunas utilizadas no pré-processamento dos dados.

O modelo analisa as características da transação e estima uma probabilidade relacionada à possibilidade de fraude.

Antes da previsão, os valores dos campos categóricos são normalizados: espaços externos são removidos, letras são convertidas para minúsculas e acentos são removidos.

A classificação utilizada pelo modelo é:

- Classe `0`: transação normal.
- Classe `1`: transação suspeita de fraude.

A classificação como suspeita representa um alerta do modelo, não uma confirmação de fraude.

### Carregamento do modelo

O carregamento dos arquivos do modelo é realizado pelo módulo `model_loader.py`.

Durante a inicialização da API, os arquivos `modelo_fraude.joblib` e `colunas.joblib` são carregados e armazenados na aplicação para utilização nas previsões.

O carregador verifica:

- A existência dos arquivos necessários.
- Possíveis falhas durante o carregamento.
- A compatibilidade entre as colunas salvas e as features esperadas pelo modelo.

Caso ocorra uma falha no carregamento ou uma incompatibilidade, a inicialização da API é interrompida.

## Como executar o projeto

### 1. Clonar o repositório

```bash
git clone https://github.com/JMPR-Tech/jmpr-ml.git
cd jmpr-ml
```

### 2. Criar e ativar o ambiente virtual

No Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 4. Iniciar a API

```bash
uvicorn app.main:app --reload
```

### 5. Acessar a documentação

Com a API em execução, acesse:

http://127.0.0.1:8000/docs

## Endpoints

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/health` | Verifica se a API está ativa. |
| POST | `/predict` | Recebe uma transação Pix e retorna a análise de risco. |

## Validação e tratamento de erros

O endpoint `/predict` valida os dados recebidos e aceita apenas as categorias previstas pelo modelo. Valores inválidos retornam HTTP 422 (Unprocessable Entity).

Erros do tipo `ValueError` identificados durante a previsão também são tratados pela API e retornam HTTP 422.

## Resposta da API

O endpoint `/predict` retorna:

- `suspeita`: indica se a transação foi classificada como suspeita.
- `probabilidade`: probabilidade estimada de fraude pelo modelo.

Exemplo de resposta:

```json
{
  "suspeita": true,
  "probabilidade": 0.79
}
```

**Observação:** a classificação como suspeita é um alerta do modelo e não representa a confirmação de fraude.

## Testes automatizados

O projeto utiliza Pytest para validar o carregamento do modelo.

Para executar os testes:

```bash
python -m pytest -v
```

Os testes verificam:

- Ausência do arquivo do modelo.
- Ausência do arquivo de colunas.
- Falha no carregamento dos arquivos.
- Incompatibilidade na quantidade de colunas.
- Incompatibilidade nos nomes das colunas.
