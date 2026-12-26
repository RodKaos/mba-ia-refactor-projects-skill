# Heurísticas de análise de projeto

Use estas regras na Fase 1. Elas valem para Python/Flask, Node.js/Express e outras stacks de backend. Não assuma nomes de arquivos.

## 1. Linguagem

| Sinal | Linguagem |
|---|---|
| `requirements.txt`, `pyproject.toml`, `*.py`, `Pipfile` | Python |
| `package.json`, `*.js`, `*.mjs`, `*.cjs`, `*.ts` | JavaScript / TypeScript |
| `go.mod`, `*.go` | Go |
| `pom.xml`, `build.gradle`, `*.java` | Java |
| `Gemfile`, `*.rb` | Ruby |
| `composer.json`, `*.php` | PHP |

Se houver mais de uma, escolha a linguagem do entry point da aplicação.

## 2. Framework e versão

1. Leia o manifesto de dependências (`requirements.txt`, `package.json`, etc.).
2. Confirme no código: imports e construção do app.

| Sinal no código | Framework |
|---|---|
| `from flask import Flask` / `Flask(__name__)` | Flask |
| `require('express')` / `express()` | Express |
| `from fastapi import FastAPI` | FastAPI |
| `django` em settings/urls | Django |
| `@nestjs/core` | NestJS |

Versão: use a pinada no manifesto (`flask==3.1.1`, `"express": "^4.18.2"`). Se não houver pin, inspecione o pacote instalado ou declare a versão do manifesto.

Dependências: liste as de runtime (não dev), excluindo o próprio framework se já estiver em Framework.

## 3. Banco de dados

| Sinal | Banco |
|---|---|
| `sqlite3`, `sqlite:///`, arquivo `*.db` | SQLite |
| `psycopg`, `pg`, `postgres` | PostgreSQL |
| `mysql`, `pymysql` | MySQL |
| `mongoose`, `mongodb` | MongoDB |
| `SQLAlchemy`, `flask_sqlalchemy` | ORM; o dialeto vem da URI |
| `:memory:` | SQLite em memória |

Tabelas/coleções:

- `CREATE TABLE <nome>`
- `__tablename__ = '<nome>'`
- `db.Model` com nome de classe (inferir tabela)
- migrations / seeds com `INSERT INTO`

Se não houver persistência, `DB tables: n/a`.

## 4. Domínio

Infira pelo vocabulário de rotas, tabelas, models e mensagens:

- produtos, pedidos, carrinho, checkout de loja → E-commerce
- courses, enrollments, checkout de curso → LMS / educação
- tasks, categories, users de tarefas → Task Manager
- patients, appointments → saúde
- etc.

Descreva o domínio em uma linha, com os substantivos principais.

## 5. Arquivos a analisar

Conte apenas código de aplicação:

- incluir: entry point, rotas, controllers, models, services, utils, config, managers
- excluir: `.claude/`, `node_modules/`, venv, `__pycache__/`, testes se existirem, lockfiles, Markdown, `*.db`, `*.http`

`Source files: N files analyzed` deve bater com essa contagem.

## 6. Mapeamento de arquitetura

Classifique com evidência:

| Evidência | Arquitetura |
|---|---|
| 1–5 arquivos concentram rotas, SQL e regra de negócio | Monolítica / God Module |
| Uma classe registra rotas, abre banco e implementa casos de uso | God Class |
| Pastas `models/`, `routes/` ou `controllers/` existem, mas rotas ainda têm SQL e regra | Parcialmente organizada, MVC incompleto |
| Rotas finas, controllers orquestram, models persistem, views/routes só HTTP | MVC adequado |
| `services/` existe mas rotas não usam e ainda concentram domínio | Camadas nominais, responsabilidades misturadas |

Perguntas de mapeamento:

1. Onde as rotas são declaradas?
2. Quem executa SQL/ORM?
3. Quem valida entrada?
4. Quem aplica regra de negócio?
5. Existe config separada de segredos?
6. Existe error handler central?
7. Há estado global mutável?

Resuma em uma frase, por exemplo: `Monolítica — tudo em 4 arquivos, sem separação de camadas`.

## 7. Entry point e boot

| Sinal | Boot típico |
|---|---|
| `if __name__ == "__main__": app.run` | `python app.py` |
| `"start": "node src/app.js"` | `npm start` |
| `create_app()` factory | seguir o README do projeto |

Anote porta, se o banco é criado no boot e se existe seed obrigatório.

## 8. Saída

Preencha todos os campos do bloco `PHASE 1: PROJECT ANALYSIS`. Não invente tabelas nem framework. Se a versão não estiver disponível, use o nome do framework e a versão do manifesto.
