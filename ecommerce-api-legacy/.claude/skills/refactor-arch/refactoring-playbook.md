# Playbook de refatoração

Aplique o padrão correspondente a cada anti-pattern. Os exemplos são ilustrativos e agnósticos: adapte nomes ao projeto. Preserve o contrato HTTP.

---

## T-01 — Extrair God Class / God Module para MVC

**Quando:** AP-01, AP-04.

**Antes (JS):**

```javascript
class AppManager {
  setupRoutes(app) {
    app.post('/api/checkout', (req, res) => { /* db + pagamento + resposta */ });
  }
}
```

**Depois (JS):**

```javascript
// models/courseModel.js — só persistência
async function findActiveById(db, id) {
  return db.get('SELECT * FROM courses WHERE id = ? AND active = 1', [id]);
}

// controllers/checkoutController.js — fluxo
async function checkout(req, res) {
  const result = await checkoutService.execute(req.body);
  return res.status(result.status).json(result.body);
}

// views/routes.js — só rotas
router.post('/api/checkout', checkoutController.checkout);
```

**Antes (Python):** um `models.py` com produto, usuário e pedido.

**Depois (Python):** `models/produto_model.py`, `models/usuario_model.py`, `models/pedido_model.py`.

---

## T-02 — Extrair configuração e remover segredos hardcoded

**Quando:** AP-02.

**Antes:**

```python
app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"
```

```javascript
const config = { paymentGatewayKey: "pk_live_..." };
```

**Depois:**

```python
# config/settings.py
import os
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
```

```javascript
// config/settings.js
module.exports = {
  port: Number(process.env.PORT || 3000),
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || "",
};
```

Health check deixa de devolver secret.

---

## T-03 — Parametrizar SQL e eliminar Injection

**Quando:** AP-03.

**Antes:**

```python
cursor.execute("SELECT * FROM produtos WHERE id = " + str(id))
cursor.execute("INSERT INTO usuarios (nome, email, senha) VALUES ('" + nome + "', '" + email + "', '" + senha + "')")
```

**Depois:**

```python
cursor.execute("SELECT * FROM produtos WHERE id = ?", (id,))
cursor.execute(
    "INSERT INTO usuarios (nome, email, senha) VALUES (?, ?, ?)",
    (nome, email, senha_hash),
)
```

Busca com LIKE:

```python
cursor.execute(
    "SELECT * FROM produtos WHERE nome LIKE ? OR descricao LIKE ?",
    (f"%{termo}%", f"%{termo}%"),
)
```

Endpoint de SQL arbitrário: manter método/path; rejeitar SQL que não seja leitura parametrizada **ou** restringir a um allowlist de consultas internas. Nunca executar string livre do cliente.

---

## T-04 — Proteger senhas e parar de serializá-las

**Quando:** AP-05.

**Antes:**

```python
self.password = hashlib.md5(pwd.encode()).hexdigest()
return {"email": self.email, "password": self.password}
```

```javascript
function badCrypto(pwd) { /* base64 truncado */ }
```

**Depois:**

```python
from werkzeug.security import generate_password_hash, check_password_hash
self.password = generate_password_hash(pwd)
return {"email": self.email, "role": self.role}  # sem password
```

```javascript
const crypto = require("crypto");
function hashPassword(pwd) {
  const salt = crypto.randomBytes(16).toString("hex");
  const hash = crypto.scryptSync(pwd, salt, 32).toString("hex");
  return `${salt}:${hash}`;
}
```

Atualize seeds para gravar hash. Login continua aceitando a senha em texto do cliente e comparando com o hash.

Se seeds antigos estavam em texto puro, no boot de desenvolvimento regrave hashes **ou** aceite texto puro só na migração única — prefira atualizar o seed.

---

## T-05 — Afinar Controllers e Routes

**Quando:** AP-06.

**Antes:**

```python
def criar_pedido():
    dados = request.get_json()
    # valida, calcula total, baixa estoque, "envia email", devolve JSON
```

**Depois:**

```python
# views/routes.py
bp.add_url_rule("/pedidos", view_func=pedido_controller.criar, methods=["POST"])

# controllers/pedido_controller.py
def criar():
    payload = request.get_json() or {}
    erro = validar_pedido(payload)
    if erro:
        return jsonify({"erro": erro, "sucesso": False}), 400
    resultado = pedido_model.criar(payload["usuario_id"], payload["itens"])
    return jsonify({"dados": resultado, "sucesso": True}), 201
```

A regra de estoque e total fica no Model.

---

## T-06 — Remover estado global e inverter dependências

**Quando:** AP-07.

**Antes:**

```python
db_connection = None
def get_db():
    global db_connection
```

```javascript
let globalCache = {};
```

**Depois:**

```python
# database.py
def get_connection(db_path):
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn
```

```javascript
function createCache() {
  const store = new Map();
  return {
    set: (k, v) => store.set(k, v),
    get: (k) => store.get(k),
  };
}
```

O composition root cria conexão/cache e passa aos models/controllers.

---

## T-07 — Substituir APIs deprecated

**Quando:** AP-08.

**Antes:**

```python
user = User.query.get(user_id)
created_at = db.Column(db.DateTime, default=datetime.utcnow)
```

**Depois:**

```python
user = db.session.get(User, user_id)
created_at = db.Column(db.DateTime, default=lambda: datetime.now(UTC))
```

**Antes (Node):** callbacks sqlite3 aninhados.

**Depois:** encapsular o driver em models com Promise/`util.promisify`, controllers `async`. Paths HTTP iguais.

---

## T-08 — Eliminar N+1

**Quando:** AP-09.

**Antes:**

```python
for pedido in pedidos:
    itens = cursor.execute("SELECT * FROM itens_pedido WHERE pedido_id = " + str(pedido.id))
    for item in itens:
        nome = cursor.execute("SELECT nome FROM produtos WHERE id = " + str(item.produto_id))
```

**Depois:**

```python
cursor.execute(
    """
    SELECT p.id, p.status, i.produto_id, i.quantidade, pr.nome
    FROM pedidos p
    LEFT JOIN itens_pedido i ON i.pedido_id = p.id
    LEFT JOIN produtos pr ON pr.id = i.produto_id
    WHERE p.usuario_id = ?
    """,
    (usuario_id,),
)
```

ORM:

```python
tasks = Task.query.options(joinedload(Task.user), joinedload(Task.category)).all()
```

---

## T-09 — Validar na borda

**Quando:** AP-10.

**Antes:**

```javascript
if (!u || !e || !cid || !cc) return res.status(400).send("Bad Request");
```

**Depois:**

```javascript
function validateCheckout(body) {
  if (!body.usr || !body.eml || !body.c_id || !body.card) return "Bad Request";
  if (!String(body.eml).includes("@")) return "Bad Request";
  return null;
}
```

Mantenha o status e o body que o cliente original já espera.

---

## T-10 — Centralizar error handling

**Quando:** AP-11.

**Antes:** cada handler `try/except Exception`.

**Depois (Flask):**

```python
# middlewares/error_handler.py
def register_error_handlers(app):
    @app.errorhandler(Exception)
    def handle(err):
        return {"erro": "Erro interno"}, 500
```

**Depois (Express):**

```javascript
function errorHandler(err, req, res, next) {
  res.status(500).json({ error: "Erro interno" });
}
app.use(errorHandler);
```

Não engolir erro com `except:` nu.

---

## T-11 — Integridade em exclusões

**Quando:** AP-12.

**Antes:**

```javascript
db.run("DELETE FROM users WHERE id = ?", [id], () => {
  res.send("Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.");
});
```

**Depois:**

```javascript
async function deleteUserCascade(db, id) {
  await db.run("BEGIN");
  await db.run("DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)", [id]);
  await db.run("DELETE FROM enrollments WHERE user_id = ?", [id]);
  await db.run("DELETE FROM users WHERE id = ?", [id]);
  await db.run("COMMIT");
}
```

Preserve o path `DELETE`. Se o body original era texto, pode manter o status 200; prefira não anunciar corrupção.

---

## T-12 — Extrair constantes e melhorar nomes

**Quando:** AP-15, AP-16, AP-17.

**Antes:**

```python
if faturamento > 10000:
    desconto = faturamento * 0.1
```

```javascript
let u = req.body.usr;
let cc = req.body.card;
```

**Depois:**

```python
DISCOUNT_TIERS = ((10000, 0.10), (5000, 0.05), (1000, 0.02))
```

```javascript
const username = req.body.usr;
const cardNumber = req.body.card;
```

Remova imports mortos. Não logue cartão nem senha.

---

## Ordem sugerida na Fase 3

1. T-02 config
2. T-01 / T-05 estrutura MVC
3. T-03 SQL
4. T-04 senhas
5. T-06 estado global
6. T-07 deprecated
7. T-08 N+1
8. T-09 validação
9. T-10 errors
10. T-11 integridade
11. T-12 limpeza LOW
12. Validar boot + endpoints

Se o projeto já tem pastas, não recrie tudo: aplique só os padrões que faltam.
