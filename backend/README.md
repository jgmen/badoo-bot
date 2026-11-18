# Backend e interface conectada

Um serviço FastAPI para um operador e uma conta Badoo. O cliente HTTPX chama `mwebapi.phtml` diretamente, monta o envelope e calcula `X-Pingback`. Nenhum navegador é aberto pelo backend.

## Executar

Na raiz, com Python 3.11 e Node disponíveis:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
npm --prefix frontend ci
make connect
```

O comando abre o Chrome/Chromium instalado no sistema, com um perfil exclusivo para o projeto. Faça login normalmente, incluindo as confirmações solicitadas pelo Badoo ou pelo Google. **Depois de entrar no Badoo, feche todas as janelas desse perfil.** O script importa o cookie e valida a sessão pela API HTTP antes de salvar. Cookies anônimos ou sessões inválidas não são salvos.

O script cria ou atualiza `.env` de forma atômica, com permissão `600`; o perfil fica em `.config/badoo_bot/manual-chromium/`, em diretórios de acesso restrito. Ambos estão ignorados pelo Git. O script não coleta a senha digitada. A chave da nossa API é gerada na primeira conexão e preservada nas seguintes. Ctrl+C, timeout de 15 minutos ou uma sessão inválida não substituem a configuração existente. `make connect` pode ser executado novamente para renovar a conexão; reinicie o backend em seguida.

É preciso ter Chrome ou Chromium instalado e um ambiente gráfico. Durante o login, o processo é iniciado normalmente, sem controle Playwright, depuração remota ou alterações de User-Agent. Depois que a janela fecha, o script cria uma cópia temporária somente dos cookies Badoo e dos metadados de criptografia. Playwright lê essa cópia com o chaveiro nativo, sem forçar `--password-store=basic` ou chaveiro simulado. O perfil original é aberto somente para leitura e não é reaberto pelo navegador de importação. A cópia é descartada ao terminar, inclusive em caso de erro.

O script não faz login no Google na etapa de importação. O cliente HTTP valida somente a própria sessão Badoo. O host é obtido das páginas do app no histórico do perfil exclusivo, aceitando tanto hosts regionais quanto `badoo.com` e ignorando redirecionadores de autorização. A configuração local é usada como alternativa.

Se o cookie existir mas não puder ser lido, confira se o chaveiro do sistema está desbloqueado. Essa falha não altera o perfil original. Perfis processados pelo importador anterior podem já estar sem cookies e exigir um novo login.

O Google informa que pode recusar navegadores controlados por software. O fluxo antigo continua disponível com `python -m backend.badoo_api.connect --mode automated`, mas não é o padrão para login pelo Google. Veja [a orientação do provedor](https://support.google.com/accounts/answer/7675428?hl=pt-BR). Não há garantia de aceitação de login pelo provedor; verificações adicionais continuam sendo concluídas pelo usuário no navegador.

Para configuração manual, as variáveis em `.env` continuam disponíveis:

- `APP_ACCESS_TOKEN`: chave aleatória de pelo menos 32 caracteres. Gere com `python3 -c 'import secrets; print(secrets.token_urlsafe(32))'`.
- `BADOO_SESSION`: somente o valor do cookie `session` de sua conta autenticada. Veja [a pesquisa de autenticação](../docs/api/auth.md).
- `BADOO_HOST`: host regional da sessão, padrão `usc1.badoo.com`.
- `BADOO_APP_VERSION`: versão do protocolo pesquisado, padrão `6.2925.0`.
- `BADOO_UA`: User-Agent utilizado pelo cliente HTTP, preenchido automaticamente.

Execute `make api` em um terminal e `make run` em outro. Os comandos utilizam `.venv` automaticamente quando esse ambiente existe. Abra http://127.0.0.1:5173 e clique em **Conectar conta**. Informe o valor de `APP_ACCESS_TOKEN` salvo em `.env`; o cookie Badoo nunca é solicitado no frontend. Desconectar remove a chave e os dados da conta da memória da interface; não encerra a sessão no Badoo.

Para servir frontend e API pelo mesmo processo, execute `make serve` e abra http://127.0.0.1:8000. O build React é detectado ao iniciar o backend. As rotas são da mesma origem; não há CORS aberto.

## Documentação executável

http://127.0.0.1:8000/api/docs usa autenticação Basic: usuário `operator`, senha `APP_ACCESS_TOKEN`. O schema `/api/openapi.json` também é protegido. Os endpoints aceitam Basic ou `Authorization: Bearer <APP_ACCESS_TOKEN>`. O Swagger apresenta **Authorize** para informar a credencial nas chamadas.

| Endpoint | Resultado | Operação Badoo |
| --- | --- | --- |
| `GET /api/health` | Disponibilidade local, sem dados de configuração | Nenhuma |
| `GET /api/v1/status` | Configuração da sessão e estado de pausa | Nenhuma |
| `GET /api/v1/me` | Perfil próprio | Startup para identificar a conta, depois `SERVER_GET_USER` |
| `GET /api/v1/connections` | Conexões e prévia de mensagem; `limit`, `cursor` | Folder 56 |
| `GET /api/v1/nearby` | Pessoas por perto, com idade, cidade, distância, status online, idiomas e interesses; `limit`, `offset` | Folder 10 |
| `GET /api/v1/encounters` | Fila e cota retornada; `limit`, `cursor` | `SERVER_GET_ENCOUNTERS` |
| `GET /api/v1/matches` | Barra de novos matches; `limit`, `cursor` | Folder 49 |
| `GET /api/v1/likes` | Quem curtiu você; `limit`, `offset`. Sem premium: foto censurada e idade oculta | Folder 6 |
| `GET /api/v1/profile` | Perfil completo de alguém já listado; `person_id` | `SERVER_GET_USER` sem `visiting_source` |
| `GET /api/v1/messages` | Histórico de uma conexão; `person_id`, `limit`, `cursor`/`before` | `SERVER_GET_CHAT_MESSAGES` |
| `POST /api/v1/messages` | Envia texto (`person_id`, `text` ≤ 1000) | `SERVER_SEND_CHAT_MESSAGE` |
| `POST /api/v1/messages/read` | Recibo de leitura (`person_id`, `timestamp`) | `SERVER_CHAT_MESSAGE_READ` |
| `POST /api/v1/encounters/vote` | `like`/`pass`; devolve `accepted`, `match`, `quota_reached`… | `SERVER_ENCOUNTERS_VOTE` |
| `POST /api/v1/favourites` | Favoritar/desfavoritar (`person_id`, `favourite`) | Folder 4 (comandos 63/62) |
| `GET /api/v1/search-settings` | Lê os filtros de busca e o formulário do servidor: gênero, idade, distância em km, intenção e os 14 filtros avançados (tipo, opções, `can_relax`) com o limite `max_filters` | `SERVER_GET_SEARCH_SETTINGS` |
| `POST /api/v1/search-settings` | Salva no formato do cliente oficial; `filters` é a lista completa dos filtros avançados ativos (até `max_filters`, quando o servidor informa). Valida antes de gravar | `SERVER_SAVE_SEARCH_SETTINGS` |
| `GET /api/v1/locations` | Busca cidades por nome (`q`, `limit`); devolve `city_id` para a próxima rota | `SERVER_SEARCH_LOCATIONS` |
| `POST /api/v1/location` | Define a localização de busca por `city_id`. **Muda a localização real da conta** | `SERVER_SAVE_LOCATION` |
| `GET /api/v1/inbox` | Estado do watcher e jobs pendentes/em processamento | Nenhuma |
| `POST /api/v1/inbox/claim` | Próximo job pronto (204 se não houver), com `claim_id` e lease | Nenhuma |
| `POST /api/v1/inbox/ack` | Confirma o job (`person_id`, `claim_id`) | Nenhuma |
| `POST /api/v1/inbox/release` | Devolve o job à fila depois de `retry_in` s | Nenhuma |
| `GET /api/v1/drafts` | Rascunhos do agente aguardando decisão (exige Redis) | Nenhuma |
| `POST /api/v1/drafts/decide` | Aprova, edita ou rejeita um rascunho; o envio é feito pelo agente | Nenhuma |
| `GET /api/v1/drafts/recent` | Últimos rascunhos com o resultado (enviado, rejeitado…) | Nenhuma |
| `/api/v1/agent/*` | Configuração do agente: revisão, modelo, prompts e pessoas analisadas ([agent/README.md](../agent/README.md)) | Nenhuma |

Todos os parâmetros, modelos e respostas de sucesso são gerados a partir dos endpoints. Cada operação descreve o comportamento de consulta. A pesquisa mais ampla permanece em [`docs/api/`](../docs/api/README.md): um comando documentado ali não fica automaticamente disponível neste serviço.

**Filtros de busca server-side (SearchSettings), compartilhados por Encontros e Por perto.** `GET/POST /api/v1/search-settings` lê e grava os filtros reais da conta: gênero, idade, distância (km, slider 2–161) e os filtros avançados (foto verificada, altura em faixa, sexualidade, está aqui para, signo, idioma, filhos, pets, fumo, bebida, escolaridade, religião, relacionamento, personalidade). O formulário e as opções vêm do servidor; não há catálogo fixo no código. **Aplicar é uma escrita na conta** (reversível).

Os filtros avançados **funcionam na conta grátis**. Isso depende do startup: o cliente anuncia `supported_minor_features: [39, 674, 675, 725]`, como o cliente web oficial; sem essas flags o servidor devolve um formulário legado com filtros travados que não são aplicados (foi o que levou à conclusão errada de "premium" numa versão anterior). Medido ao vivo: com `languages=en` a fila passou de 0/20 para 6/6 pessoas que falam inglês. O save segue o formato do cliente oficial: `settings` só com `age`, `distance`, `gender` e `location_id`, e `extended_settings.filters` com **todos** os filtros ativos (a lista substitui a anterior). O backend valida catálogo e escolha única/múltipla/faixa antes de gravar. O limite de filtros ativos é por sessão: quando o GET traz `max_filters` (3, "Os 3 primeiros são de graça"), o servidor guarda só os 3 primeiros do request e descarta o resto sem avisar, então o backend recusa o excedente com `TOO_MANY_FILTERS`; quando não traz, o servidor guarda e aplica todos (medido com 5 e 6) e o backend não impõe limite. Ele só envia a intenção (`tiw_phrase_id`, do próprio perfil) quando ela muda.

Os filtros avançados ficam guardados por sessão no Badoo e um novo `SERVER_APP_STARTUP` pode zerá-los. Por isso o backend grava a última lista aplicada em `BADOO_FILTERS_PATH` (padrão `.config/search-filters.json`, permissão 600, fora do Git) e, depois do startup, reaplica-a se o servidor tiver perdido. Detalhes e testes em [`SERVER_SAVE_SEARCH_SETTINGS.md`](../docs/api/commands/SERVER_SAVE_SEARCH_SETTINGS.md).

**A localização não é editável pelas SearchSettings** (o servidor ecoa `location_id` e reverte). Para mudar a localização de busca existe uma rota própria: `POST /api/v1/location` com um `city_id` (resolvido por `GET /api/v1/locations`). Ela chama `SERVER_SAVE_LOCATION` e **muda a localização real da conta** — confirmado ao vivo que persiste e reorienta os Encontros (ex.: Itaboraí → Rio de Janeiro move a fila para perfis do Rio); o Por perto também segue, de forma menos nítida. Como isso faz as outras pessoas verem o usuário na nova cidade (falsear localização), a interface mostra um aviso explícito e o operador confirma. Não há como saber as coordenadas originais do aparelho pela API; para voltar, escolha a cidade de origem de novo.

A projeção da folder 10 ainda traz, por pessoa, idade, cidade, distância, status online, idiomas e interesses — usados nos cartões.

## Watcher de conversas e fila do agente

Com `WATCHER_ENABLED=1`, o backend acompanha as conversas em segundo plano e coloca numa fila as mensagens recebidas que ainda não foram respondidas. O agente, em outro processo, consome essa fila pelas rotas `/api/v1/inbox`, uma conversa por vez. O código está em [`inbox/`](badoo_api/inbox/).

```bash
make redis    # Valkey/Redis em 127.0.0.1:6379, dados em .config/badoo_bot/redis
# no .env: WATCHER_ENABLED=1 e REDIS_URL=redis://127.0.0.1:6379/0
make api
```

**Detecção.** A cada início, uma carga da folder 56 registra as conversas, pega as não lidas e confere as `WATCHER_BACKFILL` mais recentes (padrão 20) mesmo se já lidas, para não perder mensagem aberta no celular e não respondida. Isso custa até 20 leituras de histórico por início, no ritmo normal. Depois disso, cada ciclo usa `direction:2` + `sync_token`, que devolve **só as conversas que mudaram**. O intervalo é o maior entre `WATCHER_POLL_SECONDS` (mínimo 10) e o `delay_sec` do servidor, com 0–30% de variação. O histórico (`SERVER_GET_CHAT_MESSAGES`, 20 mensagens) só é lido para conversa mudada com não lidas ou com job pendente. Sem novidade, o custo é uma chamada por ciclo. O `sync_token` fica salvo no Redis: depois de um reinício, o watcher retoma do ponto onde parou. Se o servidor recusar o token, o watcher refaz a carga inicial.

**O que entra na fila.** As mensagens recebidas depois da última mensagem da conta (a cauda sem resposta), sem as de sistema e as apagadas. Ids já enfileirados ficam em `seen` e não se repetem. Quando a conta responde (pelo agente, pela interface ou pelo celular), o job pendente daquela pessoa é cancelado. Conversa removida também cancela.

**Fila.** Existe um job por pessoa. Mensagens em rajada se juntam no mesmo job: ele fica pronto `WATCHER_DEBOUNCE_SECONDS` depois da última mensagem, sem passar de `WATCHER_MAX_WAIT_SECONDS` desde a primeira. `claim` entrega o job pronto mais antigo, com lease de `INBOX_LEASE_SECONDS`. Mensagens que chegam enquanto um job está em processamento formam outro job, liberado só depois do `ack`/`release`, então nunca há duas respostas em paralelo para a mesma pessoa. Lease vencido devolve o job à fila junto com o que chegou no meio. `ack` e `release` exigem o `claim_id`. As operações são scripts Lua atômicos. Sem `REDIS_URL`, a fila fica em memória e se perde ao reiniciar.

**Limites.** O watcher usa o mesmo controle de ritmo das outras rotas. Se as chamadas pausarem (captcha, sessão expirada, 429), ele para até o backend reiniciar. Ler o histórico pode limpar o "não lida" do lado da conta, sem recibo explícito ([SERVER_GET_CHAT_MESSAGES.md](../docs/api/commands/SERVER_GET_CHAT_MESSAGES.md)). O watcher só detecta e enfileira; ele não envia nada. Quem consome a fila é o [agente](../agent/README.md), que escreve rascunhos e só envia depois da sua aprovação. O canal comet ([COMET.md](../docs/api/commands/COMET.md)) traria o evento em tempo real, mas a entrega de eventos fora do navegador ainda não foi confirmada.

## Autolike do Encontros

Loop no próprio processo da API (`features/autolike.py`), configurado na aba
**Autolike** do frontend (`GET`/`PUT /api/v1/autolike`) e salvo em
`AUTOLIKE_PATH` (padrão `.config/badoo_bot/autolike.json`). Roda com o
navegador fechado e usa a mesma fila serial do `BadooClient`.

Ritmo conservador (veja `docs/api/anti-bot.md`): espera aleatória por perfil
(mín. 6 s), sessões curtas com pausas longas, janela de horário, meta diária
sorteada entre 80% e 100% do limite, reserva de likes para uso manual e uma
parte dos perfis aprovados recebe "passar". Qualquer sinal do Badoo (captcha,
checagem, bloqueio, sessão, assinatura ou "ação exigida" no voto) desliga o
autolike; três erros seguidos também. Ele só volta quando o operador religa.

Cada voto do autolike vai para o histórico (`autolike-history.jsonl`, ao lado
da configuração; só acrescenta linhas), consultado na aba **Autolike ›
Histórico** ou em `GET /api/v1/autolike/history?kind=likes|matches|passes|all`.

## Busca avançada (índice local de perfis)

O Badoo não busca texto em perfis de terceiros, então a busca é nossa
(`features/profile_index.py`). Todo perfil devolvido por Por perto (folder 10),
Curtiu você (folder 6) e Encontros, inclusive as filas do autolike, entra num
índice local (`PROFILE_INDEX_PATH`, padrão `.config/badoo_bot/profile-index.json`,
salvo a cada 20 s, expira em 30 dias). Só texto e links de foto.

- `POST /api/v1/search`: regra de texto em bio, interesses, intenção e nome;
  modos texto, curinga (palavra inteira, `*` e `?`) e regex; sem diferença de
  maiúsculas e acentos; "qualquer/todos", termos de exclusão, atalho de contato
  externo (@, insta, ig:, zap, telefone…) e hashtags. Não chama o Badoo.
- Regex com quantificador aninhado ou backreference é recusada (422), para
  não travar o processo com backtracking.
- `GET /api/v1/search/hashtags`, `GET`/`DELETE /api/v1/search/index`.
- `POST /api/v1/search/scan`: varredura manual do Por perto, até 10 páginas,
  com 6–14 s extras entre páginas. Use pouco.
- A mesma regra vira filtro do autolike (`text_rule`): quem não passa recebe o
  tratamento de "perfis filtrados" (passar ou pular).

## Sessão e proteção dos dados

- O servidor exige a chave do operador para configuração, dados e documentação. Sem chave configurada, essas rotas ficam indisponíveis.
- `POST /api/v1/session` (com a chave) grava o cookie `badoo_operator`: HttpOnly, `SameSite=Strict`, caminho `/api`, 30 dias, `Secure` em HTTPS. O valor é um HMAC derivado da chave, não a chave. Escritas autenticadas pelo cookie exigem `Origin` igual ao host. `DELETE /api/v1/session` apaga o cookie.
- HTTPX mantém a conexão e acompanha mudanças do valor do cookie durante a execução. A configuração inicial vem de `.env`; mudanças em memória não reescrevem esse arquivo. Ao trocar o cookie configurado, reinicie o backend.
- O destino é restrito a `badoo.com` e hosts regionais. O servidor não segue redirects nem aceita URLs ou comandos arbitrários do consumidor.
- Todas as chamadas compartilham um controle com intervalo mínimo de 3,5 segundos após a conclusão da chamada anterior e até oito chamadas admitidas em andamento/espera. Não há retry automático. O único polling é o do watcher de conversas, desligado por padrão (veja abaixo).
- Sessão inválida, captcha, checagem de segurança, bloqueio, assinatura rejeitada ou HTTP 429 pausam as próximas chamadas. O operador revisa a conta e reinicia o serviço; não há resolução automática de desafios.
- HTTP 200 remoto é interpretado pelo envelope e todos os seus corpos. Timeout vira 504; respostas incompatíveis ou falhas remotas viram 502; configuração ausente ou intervenção necessária vira 503. Os erros têm formato `{ "error": { "code": "...", "message": "..." } }`.
- As respostas expõem apenas os campos dos modelos. Email, telefone, headers, identificadores internos de sessão e payload bruto ficam fora da resposta. Fotos precisam ser HTTPS de domínios Badoo/CDN conhecidos; o navegador carrega essas fotos sem referer.
- A interface mantém a chave da nossa API e os dados reais em memória, usa `no-store` e mostra falhas sem substituir dados por personagens fictícios. A demonstração mantém seu próprio estado local separado.

As ações de escrita só aceitam ids que o próprio servidor recebeu numa listagem deste processo: mensagens e recibos exigem uma conexão/match carregado (folders 56/49), votos exigem um perfil da fila de encontros ainda não votado, e perfil/favoritos exigem um id de qualquer listagem. Depois de reiniciar o backend, recarregue as listas. Mensagens, curtidas e favoritos chegam de verdade às outras pessoas e não são desfeitos. Bloquear, denunciar, desfazer match, editar perfil, compras e apagar a conta continuam fora do serviço.

## Escopo operacional e validação

Execute **um único processo/worker**. O controle de chamadas e o estado da sessão ficam em memória; múltiplos workers ou instâncias exigem coordenação compartilhada antes de serem usados. O serviço inicia em loopback e foi preparado para uso local de um operador. Publicação e múltiplos usuários exigem revisar isolamento de sessões, HTTPS e gerenciamento de identidade.

```bash
make test
python -m playwright install chromium
make test-connected
# Em outro terminal com make run ativo:
make test-ui
```

Os testes do backend verificam autenticação, filtragem, protocolo, paginação, assinatura, pausa e serialização das chamadas usando `httpx.MockTransport`. O teste de integração inicia a aplicação HTTP real com esse transporte fictício e usa o navegador no frontend compilado. Não utiliza sessões, mensagens ou fotos da conta real.

Os testes de conexão verificam gravação atômica, permissões, preservação de configurações, rejeição de cookies anônimos e cancelamento. O fluxo automatizado usa respostas fictícias. O fluxo normal verifica os argumentos de inicialização e a importação de cookies persistidos com o Chromium instalado, tanto com o chaveiro nativo quanto com o armazenamento básico, usando uma validação HTTP fictícia. A comparação dos arquivos confirma que os cookies e o Local State originais permanecem idênticos mesmo quando a validação falha. Os testes não fazem login real no Google ou no Badoo.

O protocolo vem da pesquisa registrada em 13/11/2026. Além dos testes com respostas fictícias, a importação da sessão de uma conta real foi validada por HTTP, e `GET /api/v1/me` retornou 200 com o contrato preenchido. Essa verificação não exibiu dados pessoais nem credenciais. As demais operações da integração continuam dependendo de validação real específica.

O cookie de sessão pode conter `:`. A validação segue os caracteres `cookie-octet` do [RFC 6265](https://www.rfc-editor.org/rfc/rfc6265#section-4.1.1), preserva o valor exato no cabeçalho e rejeita controles e separadores que permitiriam injeção. Uma rejeição local do formato é reportada como falha de importação, sem instruir o usuário a repetir um login válido.
