# Anti-bot, limites e ritmo recomendado

Sessão 4 (2026-11-13). Reúne o que o front faz com cada sinal de bloqueio e o que foi observado nas sessões 1 a 4. Nada foi forçado de propósito: nenhum teste de carga, rajada ou captcha provocado.

## Sinais que o servidor manda

Todos chegam com HTTP 200, dentro do envelope. Fonte: o handler global em `1379.*.js` (`Kj.on(1, …)`, `Kj.on(124, …)`, `Kj.on(176, …)`), `app-init.*.js`, `8060.*.js` (`shouldRedirectToBlocked`) e os handlers de tela.

| sinal | onde aparece | o que significa / o que o front faz | origem |
|---|---|---|---|
| envelope `1`, `server_error_message.type = 9012` | qualquer chamada | `X-Pingback` inválido ou ausente. Se acontecer em **todas** as chamadas, a constante mudou: rode `scripts/fetch_pingback_secret.py` | obs |
| envelope `124` (`CLIENT_SESSION_FAILED`) | qualquer chamada | Sessão inválida ("Session not found") ou UA de biblioteca bloqueado ("Authorization required"). O front derruba a sessão local | obs + js |
| `type = 15` | qualquer chamada | **Captcha.** O front navega para a rota `captcha` com `captchaId = error_id`. A tela usa `SERVER_GET_CAPTCHA` (340) → `CLIENT_GET_CAPTCHA` (341, imagem) e `SERVER_CAPTCHA_ATTEMPT` (342) → 343. Também existe `SERVER_GET_CAPTCHA_BY_CONTEXT` (406) / `CLIENT_CAPTCHA_SETTINGS` (407). Depois de resolver: broadcast `captcha-solved` | js |
| `type = 51` | qualquer chamada | **Checagem de segurança.** O front chama `SERVER_GET_SECURITY_PAGE` (523) e recebe `CLIENT_SECURITY_PAGE` (524), que leva a uma das telas: rede social (1), e-mail (2), ligação (4), SMS (5), completar telefone (6) ou completar e-mail (7) | js |
| `type = 25`, ou `type = 72` sem `behaviour = 5` | qualquer chamada | **Conta bloqueada.** O front navega para `ACCOUNT_BLOCKED` com `explanation.header/mssg` | js |
| `type = 80` | qualquer chamada | Só uma notificação de erro na tela (`error_message`) | js |
| `type = 10002` | fluxos de login/cadastro | Erro de formulário | js |
| `error_eta` | todo `ServerErrorMessage` | Segundos até o front tentar de novo sozinho na tela de erro genérica (padrão 480). Vem até em erros que não são de limite | js + obs |
| `CLIENT_USER_DATA_INCOMPLETE` (176) | qualquer chamada | O front leva o usuário a completar o perfil | js |
| `delay_sec` em `CLIENT_USER_LIST` | folder 56 | `1` na carga e `10` no polling por `sync_token`. Intervalo de polling sugerido pelo servidor | obs |
| `vote_response_type = 5` com `feature.required_action` 4 ou 9 | `SERVER_ENCOUNTERS_VOTE` | Cota de likes esgotada (`VOTE_QUOTA_REACHED`). Veja `commands/SERVER_ENCOUNTERS_VOTE.md` | js |

O bundle não tem um código de "rate limit" explícito. O freio do servidor, quando existe, aparece como captcha (15), checagem de segurança (51) ou bloqueio (25/72).

## User-Agent

Só os UAs padrão de bibliotecas (como `python-requests/x`) são recusados, com `124` "Authorization required". UAs de navegador, `curl` e até UA vazio passaram (sessão 2). Use sempre um UA de Chrome atual.

## Volume observado sem nenhum sinal de bloqueio

Sessões 1 a 4, todas no mesmo dia, sem captcha, sem erro 51 e sem bloqueio:
- cerca de 230 chamadas `mwebapi`, com intervalo de 3,5 a 4 s;
- 3 votos e 1 mensagem enviada.

Isso **não** é um limite medido: é só o que se sabe que passou.

## Ritmo recomendado (conservador)

| tipo de chamada | ritmo |
|---|---|
| Leitura (listas, perfis, histórico) | ≥ 3 s entre chamadas, em série, nunca em paralelo |
| Polling de conversas | folder 56 com `sync_token`, respeitando o `delay_sec` (≥ 10 s), ou usar o comet (`commands/COMET.md`) |
| Votos | ritmo humano, de 5 a 15 s entre votos, com variação aleatória. Pare quando `quota.yes_votes_quota` (em `SERVER_GET_ENCOUNTERS`) chegar a 0 |
| Mensagens | poucas por hora e nunca o mesmo texto em massa. Mensagens repetidas são o gatilho clássico de moderação (`offensive`/`is_likely_offensive` existem no `ChatMessage`) |
| Ao receber `type` 15, 51, 25 ou 72 | **pare tudo** e avise o operador. Resolver no navegador. Não tente de novo automaticamente |
| Ao receber `124` | pare e renove o cookie (veja `auth.md`) |
