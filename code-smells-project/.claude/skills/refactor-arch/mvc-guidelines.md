# Guidelines de arquitetura MVC

Alvo da Fase 3. Adapte nomes à linguagem (`models/` vs `models`, `routes` vs `views`), mas preserve as responsabilidades.

## Estrutura alvo

### Python / Flask

```
src/                         # ou raiz, se o projeto já for plano — prefira src/ em monólitos
├── config/settings.py
├── models/
├── views/routes.py          # ou routes/
├── controllers/
├── middlewares/error_handler.py
└── app.py                   # composition root
```

Manter `app.py` na raiz é aceitável se o boot original for `python app.py`. O importante é o composition root importar config, registrar rotas e error handler.

### Node.js / Express

```
src/
├── config/settings.js
├── models/
├── views/routes.js          # ou routes/
├── controllers/
├── middlewares/errorHandler.js
└── app.js                   # composition root
```

`package.json` `"start"` deve continuar subindo a aplicação.

## Responsabilidades

### Models

- Único lugar com SQL/ORM e mapeamento de tabelas.
- Encapsulam persistência e invariantes de dados (estoque, hash de senha, cascade).
- Não importam `request`/`response`, `req`/`res`, nem conhecem status HTTP.
- Usam queries parametrizadas ou API do ORM.
- Não leem `SECRET_KEY` nem montam JSON de resposta HTTP.

### Views / Routes

- Declaram método + path e delegam ao controller.
- Extraem body, params e query.
- Não executam SQL, não calculam regra de negócio, não hasheiam senha.
- Em API, “View” é a camada de roteamento/apresentação HTTP.

### Controllers

- Orquestram o fluxo: validar entrada → chamar model/service → devolver resposta.
- Concentram o fluxo da aplicação, não a persistência.
- Não concatenam SQL.
- Podem chamar services (notificação, pagamento) injetados ou importados a partir do composition root.

### Config

- `SECRET_KEY`, paths de banco, porta, debug, chaves de gateway, SMTP.
- Lê ambiente (`os.environ`, `process.env`) com fallback só para valores não secretos de desenvolvimento.
- Nenhum segredo hardcoded no restante do código.
- Health check **não** devolve secret, senha ou connection string.

### Middlewares / error handling

- Um handler central converte exceções em resposta HTTP.
- 404 e 500 padronizados.
- Controllers não repetem o mesmo `try/except` genérico em todo handler.

### Entry point (composition root)

- Cria o app, carrega config, inicializa banco, registra rotas e error handler.
- Não contém regra de negócio nem SQL de caso de uso.
- É o único lugar que “liga” as camadas.

### Services (quando já existirem)

- Permanecem como apoio de domínio (email, pagamento).
- Controllers os usam; routes não.
- Segredos de service vêm de config.

## Adaptação ao contexto

| Estado atual | O que a Fase 3 faz |
|---|---|
| Monólito em poucos arquivos | Criar pastas MVC, mover responsabilidades, apagar God Modules depois de migrar |
| God Class com rotas internas | Extrair models, controllers e router; classe deixa de existir ou vira só bootstrap |
| Pastas `models/` e `routes/` já existem | Introduzir `controllers/`, enxugar routes, corrigir models (hash, to_dict), config e errors |
| `services/` e `utils/` já existem | Passar a usá-los de verdade; remover duplicação nas routes |

Não reescreva o domínio. Não troque Flask por FastAPI nem Express por Nest. Não mude paths.

## Contrato HTTP

- Mesmos métodos e paths.
- Mesmos campos de request/response observáveis, salvo campos que vazavam segredo (`secret_key`, senha). Remover campo secreto de health/listagem é correção de segurança; documente no relatório da Fase 3.
- Seeds e bancos em memória devem continuar permitindo exercitar os endpoints.

## Critério de MVC mínimo

- [ ] Config extraída, sem segredo hardcoded
- [ ] Models abstraem dados
- [ ] Views/Routes só roteiam
- [ ] Controllers concentram o fluxo
- [ ] Error handling centralizado
- [ ] Entry point claro
- [ ] Aplicação sobe e endpoints originais respondem
