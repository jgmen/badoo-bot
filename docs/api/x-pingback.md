# Header `X-Pingback`

**Resumo:** o `X-Pingback` é `md5` (hex, minúsculo, 32 caracteres) do corpo JSON da requisição concatenado com uma constante fixa embutida no front:

```
X-Pingback = md5_hex( utf8( <corpo JSON exatamente como enviado> + "whitetelevisionbulbelectionroofhorseflying" ) )
```

- Não entra cookie, sessão, `message_id` separado, timestamp nem `device_id`. A única entrada variável é o próprio corpo, que já contém o `message_id`.
- **Dá para reproduzir fora do navegador: sim.** Validei comparando o valor real capturado com o calculado e repetindo chamadas com `requests` (evidência abaixo).
- O servidor **valida** o header. Se o hash não bate, a resposta é `ServerErrorMessage` com `error_code: "9012"`.

Script de referência: [`scripts/pingback.py`](scripts/pingback.py).

---

## 1. Onde está no JS (observado, análise estática)

Bundles do mobile web, build `6.2925.0`, servidos de `https://usc1.ecdn2.badoocdn.com/i/aco/usc1.badoo.com/v2/-/mobileweb/webdist/js/es5/`. Os nomes com hash mudam a cada deploy; os ids de módulo webpack costumam ficar estáveis entre builds próximos, mas isso não é garantido.

| Módulo webpack | Arquivo (build analisado) | Conteúdo |
|---|---|---|
| `81063` | `main.cb5a288f441e4ccf9354.js` | `e.X_HEADER_NAME = "X-Pingback"` |
| `59334` | `main.cb5a288f441e4ccf9354.js` | `getSecretString`, `setSecureString` e o `default` (que é o `getSecureHeader`) |
| `53846` | `main.cb5a288f441e4ccf9354.js` | Reexporta: `getSecureHeader = 59334.default`, `getSecretString`, `setSecureString`, `X_HEADER_NAME` |
| `83503` | `main.cb5a288f441e4ccf9354.js` | Implementação de MD5. É o pacote npm `md5` (constantes `1732584193`, `-271733879`… e `utf8.stringToBytes`) |

Código do módulo `59334`, desofuscado à mão (os nomes são meus; a lógica é idêntica):

```js
// 59334
var md5 = require(83503);          // npm "md5", entrada string -> UTF-8
var globals = require(95675);      // objeto global da app (window)

function getSecretString(useConstant) {
  if (useConstant) return "whitetelevisionbulbelectionroofhorseflying";
  var a = globals.$vars?.Apification?.rt, b = globals.$s?.rt, c = globals.$vars?.rt;
  return a || b || c || "whitetelevisionbulbelectionroofhorseflying";
}

function setSecureString(v) { /* grava v em $vars.Apification.rt, $s.rt e $vars.rt */ }

function getSecureHeader(body, secret) {          // export default
  var json;
  try { json = JSON.stringify(body || {}); } catch (e) { json = String(body); }
  return md5("" + json + (secret || getSecretString(true)));
}
```

### Pontos de chamada (onde o header é escrito)

1. **Transporte RPC genérico**, chunk `434.73728af84911df50950a.js`, classe `RpcRequest` (perto do offset 112455):

   ```js
   function RpcRequest(payload) {
     this._headers = { "Content-Type": "application/json" };
     this.payload = payload;                       // GpbMessagePlain
     var e = this.toJSON();                        // = payload.toJSON()
     this._headers[X_HEADER_NAME] = getSecureHeader(e);   // sem 2º argumento
   }
   RpcRequest.prototype.toString = function () { return JSON.stringify(this.toJSON()); };
   ```

   `GpbMessagePlain.toJSON()` monta `{$gpb:"badoo.bma.BadooMessage", body:[...], message_id, message_type, version, is_background}`. Essa ordem de chaves é a mesma vista no fio.

2. **Bootstrap do `SERVER_APP_STARTUP`** em `main.*.js` (perto do offset 205388). Ele usa um `XMLHttpRequest` cru, antes de o app carregar:

   ```js
   var u = {version:1, message_type:2, message_id:1, body:[{message_type:2, server_app_startup:{...}}], is_background:false};
   headers = {"Content-Type":"json", "X-Message-type":2, "X-Use-Session-Cookie":1, "X-User-Agent":navigator.userAgent};
   headers[X_HEADER_NAME] = getSecureHeader(u);
   xhr.send(JSON.stringify(u));
   ```

   Por isso o corpo do `SERVER_APP_STARTUP` começa com `{"version":1,...` e não tem `$gpb`.

Em nenhum dos dois pontos se passa o 2º argumento (`secret`). Então `getSecretString(true)` sempre devolve a constante. Os caminhos `$vars.Apification.rt` / `$s.rt` / `$vars.rt` só seriam lidos se alguém chamasse `getSecretString()` sem argumento, e isso não acontece no build analisado. Em runtime conferi que `window.$vars` não existe e `window.$s.rt` está indefinido (**observado**).

## 2. Validação contra tráfego real (observado)

Capturei com Playwright (CDP), no perfil logado, 8 requisições de 6 comandos diferentes e recalculei o hash sobre o `postData` exato:

```
$ python -I docs/api/scripts/pingback.py --verify cap1.jsonl
OK  SERVER_APP_STARTUP            reserialize_identico=True
OK  SERVER_CHECK_BALANCE          reserialize_identico=True
OK  SERVER_GET_NEXT_PROMO_BLOCKS  reserialize_identico=True
OK  SERVER_GET_USER               reserialize_identico=True
OK  SERVER_GET_USER_LIST          reserialize_identico=True
OK  SERVER_GET_USER_LIST          reserialize_identico=True
OK  SERVER_REQUEST_PERSON_NOTICE  reserialize_identico=True
OK  SERVER_SYNC_INSTANT_PAYWALLS  reserialize_identico=True
8 iguais, 0 diferentes
```

`reserialize_identico=True` quer dizer que `json.dumps(obj, separators=(",",":"), ensure_ascii=False)` em Python reproduz byte a byte o texto que o navegador enviou. Isso vale para esses corpos, que não têm floats nem caracteres que o `JSON.stringify` escape de outro jeito.

Depois disso, todas as chamadas que fiz fora do navegador (mais de 80, todas de leitura) usaram o hash calculado pelo script e foram aceitas.

## 3. Testes fora do navegador (observado)

Comando: `SERVER_GET_USER_LIST` (só leitura, `folder_id: 49`), via `requests`, com intervalo de 4 s entre as chamadas. Cada linha é uma requisição:

| # | Corpo | X-Pingback | Cookies | Outros headers | Resultado |
|---|---|---|---|---|---|
| A | idêntico ao capturado | o capturado | todos | `X-Message-type`, `X-Use-Session-Cookie`, `X-User-Agent`, UA do navegador | **OK**: `CLIENT_USER_LIST` (246) |
| B | alterado (`message_id`, `preferred_count`) | recalculado | todos | idem | **OK**: 246, `message_id` ecoado |
| C | alterado | o antigo (não bate) | todos | idem | **Erro** 9012 |
| D | alterado | ausente | todos | idem | **Erro** 9012 |
| E | alterado | `000…0` | todos | idem | **Erro** 9012 |
| F | alterado | recalculado | só `session` | idem | **OK** |
| G | alterado | recalculado | nenhum | idem | **Erro** `CLIENT_SESSION_FAILED` (124), `error_code "1"`, "Session not found" |
| H | JSON *pretty-printed* (`indent=2`) | md5 do texto pretty | só `session` | idem | **OK**: o servidor faz o hash dos bytes crus do corpo |
| I | compacto | recalculado | só `session` | só `Content-Type` + `X-Pingback` | **Erro** 124 "Session not found" (sem `X-Use-Session-Cookie` o cookie é ignorado) |
| J | compacto | recalculado | só `session` | + `X-Use-Session-Cookie: 1` (UA padrão do `python-requests`) | **Erro** 124 "Authorization required" |
| K | compacto | recalculado | só `session` | + `X-Use-Session-Cookie: 1` + `User-Agent` do navegador | **OK** |
| L | compacto | recalculado | só `session` | + `X-Use-Session-Cookie: 1` + `X-Message-type` (UA padrão `python-requests/x`; sessão 2: curl, Firefox e UA vazio **passam**, então é bloqueio desse UA, não exigência de navegador) | **Erro** 124 "Authorization required" |
| M | compacto | recalculado | só `session` | + `X-Use-Session-Cookie: 1` + UA de *outro* Chrome (v120) | **OK** |

Corpo da resposta de erro 9012 (anonimizado):

```json
{"$gpb":"badoo.bma.BadooMessage","message_type":1,"message_id":77,
 "body":[{"$gpb":"badoo.bma.MessageBody","message_type":1,
   "server_error_message":{"$gpb":"badoo.bma.ServerErrorMessage",
     "error_code":"9012","error_message":"","error_id":"0030-3001-0082",
     "error_eta":261,"type":9012}}]}
```

O HTTP continua `200` em todos os casos. O erro vem no envelope (`message_type: 1` = `CLIENT_SERVER_ERROR`, ou `124` = `CLIENT_SESSION_FAILED`).

### Requisito mínimo observado para uma chamada autenticada fora do navegador

- `POST https://<host-regional>/mwebapi.phtml?<COMANDO>`
- Cookie `session=<REDACTED>`. Os outros cookies não foram necessários.
- `Content-Type: application/json`
- `X-Use-Session-Cookie: 1`. Sem ele, "Session not found".
- `User-Agent` de navegador. Não precisa ser o mesmo da sessão (o teste M passou com Chrome 120). Com o UA do `python-requests` deu "Authorization required". **Inferido:** há um filtro de UA/bot no servidor.
- `X-Pingback = md5(corpo + constante)`.
- `X-Message-type` e `X-User-Agent` não foram necessários para `SERVER_GET_USER_LIST`, mas o front sempre envia os dois; mantenha.

## 4. Grau de confiança

| Afirmação | Tipo | Confiança |
|---|---|---|
| Algoritmo = md5(JSON + constante) | estático + validado em tráfego (8/8) e em mais de 80 chamadas aceitas | alta |
| Constante `whitetelevisionbulbelectionroofhorseflying` | estático (literal no bundle) + validado | alta |
| O servidor faz o hash dos bytes crus do corpo, não de uma re-serialização | teste H | alta |
| O servidor rejeita pingback inválido ou ausente (9012) | testes C/D/E | alta |
| A constante não depende da conta, do host regional ou da sessão | só uma conta e um host (`usc1`) testados | média |
| A constante pode mudar em deploys futuros. Para recuperar, procure `X_HEADER_NAME` / `getSecretString` no `main.*.js` | inferido | — |

## 5. Como recalcular quando o build mudar

**Automático (sessão 4):** `python -I scripts/fetch_pingback_secret.py` baixa `https://badoo.com/en-us/signin`, acha o `main.<hash>.js` e extrai o literal de `getSecretString(!0)`, sem cookie. Testado no build atual (`main.cb5a288f441e4ccf9354.js`): devolveu a mesma constante. Ele sai com erro se o padrão mudar; aí siga os passos manuais abaixo.

1. Baixe o `main.*.js` atual (a URL está nos `<script>` da página) e procure `X-Pingback`. Isso leva ao módulo `X_HEADER_NAME`; a partir dele, procure quem reexporta (`getSecureHeader`) e leia o `default` do módulo vizinho.
2. Confira o literal devolvido por `getSecretString(!0)`.
3. Rode `python -I docs/api/scripts/pingback.py --verify <captura.jsonl>` sobre uma captura nova (formato JSONL com `post`, `url`, `req_headers`).
