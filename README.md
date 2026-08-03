Claro — removi qualquer referência à empresa e deixei como projeto pessoal.

# Inadimplência AI Control

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Status](https://img.shields.io/badge/status-em%20desenvolvimento-246BFD)

Projeto pessoal de uma plataforma web para controle, análise e conciliação de inadimplência.

## Funcionalidades

- Dashboard financeiro;
- Controle de pagamentos e negociações;
- Painel individual por operadora;
- Conciliação entre a BASE e o relatório do BI;
- Identificação de divergências;
- Simulação antes da aprovação;
- Assistente para consultas financeiras;
- Auditoria e rastreabilidade;
- Controle de acesso por perfil;
- Backup automático;
- Tema claro e escuro;
- Interface responsiva.

## Tecnologias

- Python e FastAPI;
- HTML, CSS e JavaScript;
- Jinja2;
- Pandas e OpenPyXL;
- RapidFuzz;
- SQLite;
- Pytest.

## Instalação

```bash
git clone https://github.com/SEU_USUARIO/SEU_REPOSITORIO.git
cd Inadimplencia_py

python -m venv .venv
```

### Windows

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

### Linux ou macOS

```bash
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Configuração

Edite o arquivo `.env`:

```env
APP_NAME=Inadimplencia AI Control
ENVIRONMENT=development
AUTH_MODE=dev
SESSION_SECRET=gere-uma-chave-segura
BASE_EXCEL_PATH=data/BASE_INADIMPLENCIA.xlsm
DEFAULT_BI_PATH=data/RELATORIO_BI.xlsx
BACKUP_DIR=backups
LOGS_DIR=logs
MAX_UPLOAD_MB=20
```

## Executando

```bash
python run.py
```

Acesse:

```text
http://127.0.0.1:8000/
```

Documentação da API:

```text
http://127.0.0.1:8000/docs
```

## Planilha do BI

A aba ativa deve possuir os seguintes cabeçalhos:

```text
OPERADORA
CLIENTE
CNPJ
NF
PEDIDO
PARCELA
VALOR_ABERTO
VENCIMENTO
```

São aceitos arquivos `.xlsx` e `.xlsm` de até 20 MB.

## Resultados da conciliação

| Resultado | Descrição |
|---|---|
| `EM ABERTO` | Correspondência forte |
| `EM ABERTO (PROVÁVEL)` | Correspondência provável |
| `DIVERGENTE` | Diferença financeira encontrada |
| `REVISAR` | Correspondência de baixa confiança |
| `SEM BI` | Registro da BASE ausente no BI |

## Perfis de acesso

- `INAD_READ`: consulta;
- `INAD_ANALYST`: análise e simulação;
- `INAD_OPERATOR`: operação;
- `INAD_APPROVER`: aprovação de lotes;
- `INAD_AUDITOR`: auditoria;
- `INAD_ADMIN`: acesso completo.

## Testes

```bash
pytest -q
```

## Estrutura

```text
app/
├── routes/       # Páginas e API
├── security/     # Autenticação e segurança
├── services/     # Regras de negócio
├── static/       # CSS e JavaScript
└── templates/    # Páginas HTML

data/             # Planilhas
backups/          # Backups
logs/             # Auditoria
tests/            # Testes automatizados
```

## Segurança

O sistema possui controle por perfil, proteção CSRF, restrição por rede, cabeçalhos HTTP de segurança, auditoria, hashes de integridade e backups automáticos.

> Não publique arquivos `.env`, planilhas reais, backups, bancos de auditoria, logs ou credenciais.

## Licença

Projeto pessoal desenvolvido para fins de estudo, portfólio e evolução profissional.
