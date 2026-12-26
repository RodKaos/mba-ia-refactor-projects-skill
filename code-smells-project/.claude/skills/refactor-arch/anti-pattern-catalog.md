# Catálogo de anti-patterns

Cruze o código com cada item. Um finding exige sinal concreto, arquivo e linhas. Severidade fixa por item, salvo evidência mais grave (ex.: SQL Injection é sempre CRITICAL).

---

## AP-01 — God Class / God Module

- **Severidade:** CRITICAL
- **Sinais:**
  - um arquivo ou classe declara rotas, abre conexão, executa SQL e implementa regra de negócio;
  - um `models.*` com centenas de linhas cobrindo vários domínios (produto + usuário + pedido);
  - `AppManager`, `Manager`, `Utils` ou equivalente que faz bootstrap + HTTP + persistência.
- **Impacto:** impossível testar em isolamento; qualquer mudança afeta o sistema inteiro.
- **Recomendação:** separar Models, Views/Routes e Controllers por domínio.

## AP-02 — Credenciais e segredos hardcoded

- **Severidade:** CRITICAL
- **Sinais:**
  - `SECRET_KEY = "..."`, `password = "..."`, `apiKey`, `paymentGatewayKey`, `dbPass` literais;
  - SMTP user/password no construtor;
  - endpoint de health ou debug que devolve secret, senha ou connection string.
- **Impacto:** vazamento de credenciais no repositório e em respostas HTTP.
- **Recomendação:** módulo de config lendo variáveis de ambiente, com defaults apenas para desenvolvimento local não secreto.

## AP-03 — SQL Injection / query dinâmica insegura

- **Severidade:** CRITICAL
- **Sinais:**
  - SQL concatenado com input: `"WHERE id = " + str(id)`, template string com variável de request, `LIKE '%" + termo`;
  - endpoint que executa SQL arbitrário enviado pelo cliente;
  - `execute(query)` / `cursor.execute(sql)` sem placeholders.
- **Impacto:** leitura ou destruição do banco por um atacante.
- **Recomendação:** queries parametrizadas (`?` / `%s` / bind ORM). Nunca concatenar input.

## AP-04 — Quebra completa de MVC / ausência de camadas

- **Severidade:** CRITICAL quando rotas + dados + regra estão no mesmo lugar; HIGH quando há pastas mas a responsabilidade continua misturada.
- **Sinais:**
  - handler HTTP abre cursor e monta SQL;
  - inexistência de Models e Controllers em um monólito;
  - entry point implementa casos de uso admin.
- **Impacto:** MVC inexistente; manutenção e testes inviáveis.
- **Recomendação:** aplicar as guidelines de MVC.

## AP-05 — Senhas inseguras ou vazadas

- **Severidade:** CRITICAL se texto puro, hash reversível ou hash devolvido na API; HIGH se algoritmo fraco (MD5/SHA1) sem salt.
- **Sinais:**
  - coluna/campo `senha`/`password`/`pass` em texto puro;
  - `to_dict` / JSON de usuário inclui senha ou hash;
  - `hashlib.md5`, Base64 usado como “hash”, função `badCrypto`;
  - login compara senha concatenada em SQL.
- **Impacto:** contas comprometidas.
- **Recomendação:** hash forte com salt (`werkzeug.security`, `bcrypt`, `crypto.scrypt`); nunca serializar senha.

## AP-06 — Lógica de negócio pesada em Controllers/Routes

- **Severidade:** HIGH
- **Sinais:**
  - validação longa, cálculo de totais, mudança de estoque, pagamento ou matrícula dentro do handler HTTP;
  - rota que decide regra de domínio em vez de delegar ao controller/model.
- **Impacto:** MVC violado; regra duplicada e difícil de testar.
- **Recomendação:** Routes só HTTP; Controllers orquestram; Models persistem e encapsulam invariantes.

## AP-07 — Acoplamento forte / falta de injeção de dependência / estado global mutável

- **Severidade:** HIGH
- **Sinais:**
  - `global db_connection`, `let globalCache = {}`, singleton implícito;
  - models/controllers importam conexão concreta em vez de recebê-la;
  - cache ou receita global exportada e mutada por qualquer módulo.
- **Impacto:** testes frágeis, efeitos colaterais, violação de DIP.
- **Recomendação:** composition root injeta dependências; estado de request não fica em global mutável.

## AP-08 — APIs deprecated

- **Severidade:** MEDIUM (HIGH se a API deprecated também for insegura)
- **Sinais e equivalentes modernos:**

| Sinal deprecated | Equivalente moderno |
|---|---|
| SQLAlchemy `Model.query.get(id)` / `Query.get()` | `db.session.get(Model, id)` (SQLAlchemy 2.x) |
| `datetime.utcnow()` / `datetime.utcfromtimestamp()` | `datetime.now(datetime.UTC)` |
| Flask `@app.before_first_request` | inicialização no factory / `with app.app_context()` |
| Node `new Buffer()` | `Buffer.from()` / `Buffer.alloc()` |
| Express `bodyParser` separado em apps atuais | `express.json()` |
| sqlite3 só com callbacks aninhados | API promisificada / `async` no controller, mantendo o driver |
| `crypto.createCipher` | `crypto.createCipheriv` |

- **Impacto:** código quebra em versões novas; manutenção mais cara.
- **Recomendação:** substituir pelo equivalente moderno sem mudar o contrato HTTP.

## AP-09 — Queries N+1

- **Severidade:** MEDIUM
- **Sinais:**
  - `for` / `forEach` que dispara SELECT por item;
  - ORM: acessar relação lazy dentro de loop (`User.query.get` para cada task);
  - relatório que, para cada pai, busca filhos e netos em queries separadas.
- **Impacto:** latência cresce com o volume de dados.
- **Recomendação:** JOIN, `IN (...)`, eager loading (`joinedload`/`selectinload`) ou agregação única.

## AP-10 — Validação ausente ou inadequada nas rotas

- **Severidade:** MEDIUM
- **Sinais:**
  - POST/PUT sem checar body;
  - conversão `float()` / `int()` sem tratamento;
  - checkout sem validar email/cartão;
  - confiar em `req.body` sem defaults seguros.
- **Impacto:** 500 evitáveis e dados inconsistentes.
- **Recomendação:** validar na borda (route/controller) antes de chamar o model.

## AP-11 — Tratamento de erro ausente, duplicado ou `except` nu

- **Severidade:** MEDIUM
- **Sinais:**
  - cada handler com `try/except` copiado;
  - `except:` / `catch (e) {}` vazio;
  - inexistência de middleware/error handler central.
- **Impacto:** falhas silenciosas e respostas inconsistentes.
- **Recomendação:** error handler centralizado; capturar exceções específicas.

## AP-12 — Integridade de dados / exclusão incompleta

- **Severidade:** MEDIUM
- **Sinais:**
  - DELETE de pai sem remover ou desassociar filhos;
  - comentário ou resposta admitindo registros órfãos;
  - falta de transação em operação com vários writes.
- **Impacto:** banco inconsistente.
- **Recomendação:** Model encapsula a exclusão em transação, com cascade ou bloqueio explícito.

## AP-13 — Endpoint sensível sem autenticação

- **Severidade:** HIGH se admin/financeiro/destrutivo; MEDIUM se apenas leitura interna.
- **Sinais:**
  - `/admin/*`, `/financial-report`, reset de banco, delete de usuário sem auth;
  - token falso (`fake-jwt-token`).
- **Impacto:** abuso trivial da API.
- **Recomendação:** preservar o path; restringir com auth/config quando o contrato permitir. Se o contrato original não tinha auth, no mínimo remover vazamento de segredo e SQL arbitrário destrutivo **sem** mudar método/path; documentar o risco residual.

## AP-14 — Duplicação de código

- **Severidade:** MEDIUM
- **Sinais:**
  - mesma serialização copiada em várias funções;
  - mesma regra de overdue/validação em model e routes;
  - helpers existem mas não são usados.
- **Impacto:** correções divergentes.
- **Recomendação:** extrair para Model, helper ou serializer único.

## AP-15 — Magic numbers

- **Severidade:** LOW
- **Sinais:** literais numéricos de regra (`10000`, `0.1`, `10000` iterações, porta, limites `1`/`5`) sem constante nomeada.
- **Impacto:** legibilidade.
- **Recomendação:** constantes em config ou no domínio.

## AP-16 — Nomenclatura ruim

- **Severidade:** LOW
- **Sinais:** `u`, `e`, `p`, `cc`, `cid`; parâmetro `id` sombreando builtin; nomes que não revelam intenção.
- **Impacto:** leitura lenta e erros bobos.
- **Recomendação:** nomes descritivos (`username`, `email`, `cardNumber`).

## AP-17 — Imports mortos, prints e logging inadequado

- **Severidade:** LOW
- **Sinais:** imports não usados; `print`/`console.log` de cartão, senha ou fluxo; `type(x) == list`.
- **Impacto:** ruído; em logs, pode virar problema de segurança (trate log de cartão/senha como CRITICAL via AP-02).
- **Recomendação:** remover imports mortos; logger sem dados sensíveis; `isinstance`.

## AP-18 — Respostas HTTP inconsistentes

- **Severidade:** LOW
- **Sinais:** misturar texto puro e JSON no mesmo API; códigos diferentes para o mesmo erro.
- **Impacto:** clientes frágeis.
- **Recomendação:** padronizar JSON e status, **sem** quebrar clientes que já dependem do body original. Se o contrato observável usa texto, preserve o body e apenas organize o código.

---

## Distribuição mínima

O catálogo cobre CRITICAL (AP-01 a AP-05), HIGH (AP-06, AP-07, AP-13), MEDIUM (AP-08 a AP-12, AP-14) e LOW (AP-15 a AP-18). Sempre reporte AP-08 quando o sinal existir.
