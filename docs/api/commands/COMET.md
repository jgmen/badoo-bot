# Canal em tempo real (comet / `pcomet`)

**Status:** observado (tráfego do navegador via CDP e 2 GETs fora do navegador, sessão 2, 2026-11-13) + análise estática. Não é um comando `mwebapi`: é um canal HTTP separado configurado por `CLIENT_COMET_CONFIG` (383).

## Configuração

`SERVER_APP_STARTUP` devolve `CLIENT_COMET_CONFIG` (383), campo `comet_configuration` (`badoo.bma.CometConfiguration`):

| campo | exemplo (anonimizado) | uso |
|---|---|---|
| `path` | `/pcomet/<N>/<N>/` (obs: dois números curtos, por exemplo nó/shard) | base relativa ao host regional |
| `sequence` | string de 20 dígitos | número de sequência inicial (`seq`) |

Código: `app-init.*.js`/`phone-confirmation-story.*.js`, módulo webpack `15680` (guarda `cometConfiguration` ao receber 383) e módulo `16427` (classe `Comet`, singleton). O cliente de baixo nível é o módulo `80294` em `1379.*.js` (`comet.Base`, `comet.EventSource`, `comet.LongPolling`, `comet.Polling`).

## Conexão

```
GET https://<host-regional>/pcomet/<N>/<N>/init?im=mid:0&comet=mode:master,ua:m,type:5&seq=<SEQ>&auth=uid:<USER_ID>&t=<ID_DA_CONEXAO>
Accept: text/event-stream
Cookie: session=<REDACTED>
```

- Os parâmetros saem de `get_params`/`qs_params` (módulo `80294`): cada canal vira `nome=chave:valor,...`. `im=mid:0` é o canal de mensagens instantâneas (registrado em `configureComet_` com `channel("im",{mid:0})`). `comet=mode:<master|slave|normal>,ua:m,type:<5|7|8>`. `seq` é a última sequência entregue. `auth=uid:<id do usuário logado>` (o front tira esse valor da chave 19 das app settings, `N(t)=f.A(t,19)`).
- `type`: 5 = `EventSource` (padrão quando o navegador suporta), 7 = long polling por XHR (frames separados por `\r\n`), 8 = polling simples (usado no modo `slave`).
- `t` = `<timestamp de carga>_<ms desde a carga>.<contador>`, gerado no cliente (identifica a conexão).
- Resposta: `200 text/event-stream`. Cada frame `data:` é um JSON (o cliente faz `JSON.parse("["+data+"]")`). Frames vazios são keep-alive.

## Frames (`cmd`)

| `cmd` | efeito no cliente | origem |
|---|---|---|
| `master` | esta conexão vira a principal da conta (`comet_master`) e reconecta | js |
| `slave` | já existe outra conexão `master` para o usuário. O cliente vira `slave` e reconecta em 1–3 s | **obs** (navegador e fora dele) |
| `unauth` | para o canal (`stop`) | js |
| `error` | `{"cmd":"error","reconnectTimeout":5000}`: fecha e reconecta depois de `reconnectTimeout` ms | **obs** (GET **sem** cookie) |
| `ev` | evento com `seq`, `data` e `nd`. `data[0]` é o nome do evento. Se `seq` não for `seq_anterior+1`, o cliente faz `soft_reconnect` (exceto `spl:diff`/`update`) | js |
| outros | `fire(cmd, ...data)` | js |

Eventos que o front assina (módulo `16427`):

| evento | ação |
|---|---|
| `im:new_msg` | `Kj.send(payload)`: injeta o payload no barramento RPC como se fosse uma resposta `mwebapi`. **Inferido:** é um `BadooMessage` com `CHAT_MESSAGE` (105) ou equivalente |
| `im:writing` | evento "digitando" (`CHAT_IS_WRITING`, 110) |
| `gpb:push` | `Kj.send(payload)`: push genérico em formato GPB (notificações, contadores, etc.) |
| `unauth`, `start`, `stop`, `open`, `close` | ciclo de vida |

Os tipos que o barramento trata como push (`4449.*.js`): `NOTIFICATION:158, INAPP_NOTIFICATION:440, PERSON_NOTICE:138, CHAT_MESSAGE:105, CHAT_SETTINGS:360, CHAT_MESSAGE_READ:556, CHAT_IS_WRITING:110, CHAT_MESSAGE_RECEIVED:151, COMET_CONFIG:383, SYSTEM_NOTIFICATION:361, SERVER_ERROR:1, SESSION_FAILED:124`.

**Confirmação de entrega:** quando o frame traz `nd`, o cliente faz `GET <path>delivered?seq=<seq>&t=<id>` (debounce de 50 ms). **Log:** `GET <path>log?msg=…` (telemetria do comet).

**Ping:** a cada 10 min com o canal ativo, o front manda um request `mwebapi` com `message_type` **0** e corpo vazio (`new Ay(0,null)`). Ao recuperar a conexão depois de uma queda, manda `SERVER_UPDATE_SESSION` (199) com `background_session:false`.

## O que foi observado

- **No navegador** (`/connections`, 45 s): o EventSource reconectou a cada ~2,3 s. Cada conexão recebia um frame vazio e depois `{"cmd":"slave"}`. Então havia outra conexão `master` ativa para a conta (outra aba, outro dispositivo ou o app). Nenhum evento `ev` chegou no período, porque não houve atividade.
- **Fora do navegador** (`requests`, cookie `session` + UA de Chrome, URL copiada da aba com `t` trocado): `200 text/event-stream`, frame vazio e depois `{"cmd":"slave"}` em ~1,3 s. **Sem cookie:** `{"cmd":"error","reconnectTimeout":5000}`.

## Dá para usar fora do navegador?

**Sim, para conectar** (observado): basta o cookie `session` e o `uid` do usuário logado. Não precisa de `X-Pingback`. **Não confirmado:** receber eventos `ev` reais. Para isso é preciso (a) ser `master`, ou seja, não ter outra aba ou dispositivo como master, ou tratar o modo `slave`/polling, e (b) acontecer algo na conta. Alternativa garantida: polling de `SERVER_GET_USER_LIST` folder 56 com `sync_token` + `direction:2`, respeitando `delay_sec` (veja `SERVER_GET_USER_LIST.md`).
