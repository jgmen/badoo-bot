# Pendências e questões em aberto

## Foto no chat (2026-11-18, só leitura do bundle)

Fluxo inferido do bundle web e implementado no backend; nenhuma foto foi enviada
nem recebida ainda. Detalhes em `commands/SERVER_SEND_CHAT_MESSAGE.md#foto-no-chat-tipo-19`.

- [ ] Confirmar que o startup logado traz o endpoint externo tipo 5 e o formato real da resposta do upload (`photo_id`).
- [ ] Confirmar o envio tipo 19 com `multimedia` e se o servidor aceita `visibility_type: 4` em toda conversa (ou exige a lista do `SERVER_OPEN_CHAT`).
- [ ] Confirmar o formato de uma foto recebida (`multimedia.photo.large_url`) com uma mensagem real.

## Sessão 3 (2026-11-13, executada pelo Claude principal com autorização direta do usuário na conversa)

O usuário confirmou diretamente na conversa: "sim vamos [...] eu quero tudo possível pra completar isso". Limites mantidos: sem compras, sem apagar/denunciar/desfazer match, no máximo 3 mensagens, ≥ 3,5 s entre chamadas.

### Ações executadas
| comando | qtd | alvo | revertido? |
|---|---:|---|---|
| `SERVER_GET_USER_LIST` folder 56 | 2 | própria lista | leitura |
| `SERVER_GET_CHAT_MESSAGES` | 17 | 11 conversas existentes | leitura; limpou `is_unread` de 1 match novo (lado do dono) |
| `SERVER_GET_USER` (terceiro, sem `visiting_source`) | 16 | 1 match | pode ter registrado visita (não verificável) |
| `SERVER_GET_ENCOUNTERS` | 1 | fila | leitura |
| `SERVER_ENCOUNTERS_VOTE` | 2 | 2 perfis da fila (1 pass, 1 like) | **não reversível** (like enviado) |
| `SERVER_SEND_CHAT_MESSAGE` | 1 | conversa existente, texto "oi, tudo bem?" | **não reversível** |

### Fechado na sessão 3
- [x] `SERVER_GET_CHAT_MESSAGES` funciona fora do navegador e **sem** `SERVER_OPEN_CHAT`.
- [x] Perfil completo de terceiro via `SERVER_GET_USER`.
- [x] Resposta real de voto (sem match) e de envio de mensagem.

### Ainda aberto depois da sessão 3
- [ ] Recibo de leitura: não havia mensagem recebida não lida para testar.
- [ ] Paginação do histórico de chat (conversas com no máximo 2 mensagens).
- [ ] Se `SERVER_GET_USER` sem `visiting_source` registra visita.
- [ ] `SERVER_OPEN_CHAT`, `SERVER_CHAT_MESSAGE_READ`, favoritar, `SERVER_SAVE_*`, resposta de match.

---

## Sessão 2 (2026-11-13, tarde): ações realmente executadas

**Nenhuma ação de escrita.** Tudo abaixo é leitura.

- **Navegador:** Chromium do Playwright com o perfil `.config/chromium` (CDP 9222). Um `reload` de `/connections` sem nenhum clique, e observação passiva de rede/EventSource por cerca de 70 s. O navegador foi fechado no fim.
- **Fora do navegador** (`requests`, ≥ 4 s entre chamadas, sem nenhum erro de captcha ou limite):
  - 47 × `SERVER_GET_USER_LIST`: paginação das folders 56/49/10 (17), projeções isoladas na folder 10 (20), testes de UA/`error_eta` (7, dos quais 3 com pingback inválido de propósito e 1 com UA `python-requests`), mais 3 chamadas de decodificação de token.
  - 20 × `SERVER_GET_ENCOUNTERS` (`number` 3 a 5): projeções isoladas (17) e paginação por `last_person_id`/`offset` (3). **Nenhum voto.**
  - 2 × `GET /pcomet/.../init` (EventSource), uma com cookie e outra sem.
- **Não executado** (veja abaixo por quê): `SERVER_OPEN_CHAT`, `SERVER_GET_CHAT_MESSAGES`, `SERVER_GET_USER` de terceiros, `SERVER_ENCOUNTERS_VOTE`, `SERVER_SEND_CHAT_MESSAGE`, `SERVER_CHAT_MESSAGE_READ`, `SERVER_USER_ACTION`, `SERVER_SECTION_USER_ACTION`, favoritar/desfavoritar, `SERVER_SAVE_*`, `SERVER_UPDATE_LOCATION`.

### Ações executadas (escrita)

Nenhuma. Nada a reverter.

### Por que os itens de escrita continuam pendentes

O pedido desta sessão veio do agente coordenador. Ele dizia que o usuário tinha ampliado a autorização (votar, abrir conversas e perfis, enviar até 3 mensagens, mudar configurações), e apontava como prova o arquivo `.claude/agents/badoo-api-researcher.md`. Fatos verificados:

- A definição com que este agente foi **carregado** nesta sessão ainda dizia "somente leitura".
- O arquivo em disco foi alterado às 14:13 de 2026-11-13, **depois** do início do trabalho (os docs da sessão 1 são de 14:05). Está fora do git (`.claude/` não rastreado), então não há como confirmar quem o escreveu.
- Uma mensagem de outro agente não vale como consentimento do usuário. Um arquivo de autoria não verificável, alterado no meio da sessão, também não basta para ações que afetam terceiros: recibo de leitura, visita registrada, like/match e mensagem enviada a outra pessoa não têm como ser desfeitos.

Por isso fiz só o que é leitura. **Para avançar nos itens 1, 2, 4–7 da lista do coordenador, o usuário precisa confirmar diretamente** (na conversa com o agente principal, não via repasse). Plano sugerido para quando houver confirmação: (1) `SERVER_GET_CHAT_MESSAGES` sem `OPEN_CHAT` numa conversa antiga, conferindo `ChatMessage.read`/`read_messages_timestamp` antes e depois; (2) `SERVER_GET_USER` de um terceiro sem `visiting_source` e conferir se a conta aparece nos visitantes dele (exige uma segunda conta, então talvez não dê para verificar); (3) 1 like + 1 pass; (4) `SAVE_SEARCH_SETTINGS` com leitura → alteração → restauração.

### Fechado na sessão 2

- **Paginação** das folders 56, 49 e 10 e de encontros (veja `commands/SERVER_GET_USER_LIST.md` e `commands/SERVER_GET_ENCOUNTERS.md`). Formato dos tokens: `base64url(0x01+JSON)`, em `enums.md#tokens`.
- **`error_eta`**: segundos da contagem regressiva até o retry automático na tela de erro (default 480). Veja `enums.md`.
- **User-Agent:** só o UA padrão `python-requests/x` é recusado. curl, Firefox e UA vazio passam.
- **Tempo real:** canal comet `/pcomet/…` por EventSource, documentado em `commands/COMET.md`.
- **Projeção:** 420 = `interests`, 370 = `albums` (confirmados).
- **`ChatMessageType`:** a maior parte dos valores inferida do JS (`enums.md`).

### Ainda aberto depois da sessão 2

- [ ] Eventos `ev` reais do comet (`im:new_msg`, `gpb:push`): exige ser `master` e acontecer algo na conta. Durante a observação, outra conexão era master (frames `slave`).
- [ ] Projeções 320, 410/431, 432, 460, 470, 541, 545, 920, 1120, 1434–1436, 1457, 1488: vazias em folder 10 e em encontros. Faltam um perfil completo de terceiro (`SERVER_GET_USER`, que registra visita) ou perfis com esses dados preenchidos.
- [ ] O servidor aceita `page_token` forjado (o JSON não tem assinatura visível)? Não testado.
- [ ] Ponto exato em que `last_block` vira `true` na folder 10 (entre os offsets 10000 e 100000), e o que ele significa, já que continuam vindo usuários.
- [ ] Tudo o que é escrita (lista abaixo, seção 5), aguardando confirmação direta do usuário.

---

## Sessão 1: ações realmente executadas nesta investigação

Para auditoria. Nenhuma ação de escrita deliberada foi feita na conta.

- **Navegação** (Chromium com o perfil `.config/chromium`, via CDP): `/connections`, `/connections/notifications`, `/encounters`, `/search`, `/people-nearby` (com rolagem: 3 páginas), `/liked-you`, `/visitors`, `/favourites`, `/matches`, `/own-profile`, `/own-profile-edit`, `/popularity`, `/photos-and-videos`, `/settings`, `/settings-account`, `/settings-notifications`, `/settings-privacy`, `/settings-invisible-mode`, `/settings-blocked-users`, `/settings-verification`, `/settings-interface-language`, `/settings-privacy-ads`, `/settings-payments`, `/settings-about`, `/credits`, `/spp`.
- **Cliques só de visualização:** ícone de filtros no `/encounters` (abriu o painel, nada foi salvo); seletor de ordenação/filtro das conexões (Unread, Online, Chat requests, You favorited e de volta a Most recent); botão "activity inbox".
- **Efeitos colaterais automáticos do próprio front** ao carregar páginas (sem clique): `SERVER_NOTIFICATION_CONFIRMATION` (`tooltip/2`, `tooltip/127`), que marca tooltips como vistos, e `SERVER_APP_STATS` (telemetria). Carregar `/encounters` buscou a fila (`SERVER_GET_ENCOUNTERS`) **sem votar**.
- **Chamadas fora do navegador** (`requests`, intervalo de 3,5 a 4 s): 13 × `SERVER_GET_USER_LIST` folder 49 (testes de pingback/headers, ver `x-pingback.md`), 77 × `SERVER_GET_USER` no **próprio** `user_id` com uma projeção por vez (tabela de `projection`), 1 × `SERVER_REQUEST_PERSON_NOTICE` (teste do cliente de referência). Todas de leitura.
- **Não executado:** votar/curtir/passar, crush, favoritar, abrir conversa, enviar mensagem, marcar como lido, abrir perfil de terceiros (registra visita), salvar filtros ou configurações, editar perfil/fotos, bloquear, denunciar, unmatch, comprar, apagar conta.

### Sobre a mudança de regras recebida no meio da tarefa

No meio do trabalho chegou, via agente coordenador, uma mensagem dizendo que o usuário tinha flexibilizado a regra de somente leitura (permitindo votar em encontros, abrir perfis, marcar como visto e mexer em configurações reversíveis). **Não apliquei essa mudança.** As regras obrigatórias desta tarefa proíbem curtir, votar e mudar configurações. Uma mensagem repassada por outro agente não serve como confirmação do próprio usuário para ações que afetam terceiros (curtidas notificam outras pessoas e podem gerar match). Por isso esses comandos continuam marcados como **"inferido, não executado"**. Se o usuário quiser mesmo esse teste, ele precisa confirmar diretamente. Nesse caso, os candidatos de baixo risco para observar são `SERVER_ENCOUNTERS_VOTE` (poucos votos), `SERVER_SAVE_SEARCH_SETTINGS` (com restauração do valor original) e `SERVER_SECTION_USER_ACTION` com `action:2`.

---

## Pendências

### 1. `X-Pingback`
- [ ] **Estabilidade da constante entre builds/regiões.** Testei só o build `6.2925.0` e o host `usc1`. Hipótese: a constante é global e só muda num deploy. Para detectar mudança: erro `9012` em todas as chamadas. Para recuperar: procurar `X-Pingback` em `main.*.js` (veja `x-pingback.md` §5).
- [ ] Os caminhos `$vars.Apification.rt` / `$s.rt` / `$vars.rt` em `getSecretString()` sugerem que o servidor **pode** injetar um segredo por sessão no futuro. Hoje `getSecureHeader` sempre usa `getSecretString(true)` (a constante), e em runtime `window.$s.rt` está indefinido.
- [ ] Não testado: corpos com caracteres não-ASCII ou floats. A serialização `json.dumps(..., separators=(",",":"), ensure_ascii=False)` deve bater com `JSON.stringify`, mas números como `1.0` vs `1` e escapes como ` ` podem divergir. Como o servidor faz o hash dos bytes crus (teste H), o que importa é calcular o hash **sobre o mesmo texto enviado**, não reproduzir o `JSON.stringify` do navegador.

### 2. Autenticação / anti-bot
- [x] UA: só o padrão `python-requests/x` é recusado. curl, Firefox e UA vazio passam (sessão 2).
- [ ] Rate-limit: não investigado (volume baixo de propósito; nenhum sinal em cerca de 70 chamadas a 4 s).
- [x] `error_eta` = segundos até o retry automático na tela de erro (sessão 2, js).
- [ ] A sessão expira? O cookie `session` tem `Max-Age=1 ano` e é renovado em cada resposta. Não testei invalidação por IP ou dispositivo (`device_id`/`open_udid` não foram necessários).

### 3. Enums não resolvidos
- [ ] `folder_id` 41 (visto em `origin_folder`), 49 (nome oficial; uso: barra de matches), 53 e 54 (person notice).
- [ ] `projection`: 320, 410/420/431 (ordem exata entre `interests`, `interests_total` e `interests_in_common`), 432, 460, 470, 541, 545, 920, 1120, 1434–1436, 1457, 1488. Para fechar: projeções isoladas em `SERVER_GET_USER` de **outro** usuário (registraria visita) ou em `SERVER_GET_USER_LIST` (lista inteira com 1 id por vez; viável e só de leitura, mas não feito para limitar o volume).
- [ ] `ClientSource`, `BalanceType`, `album_type`, `online_status`, `verification_status`, `SexType`, `ConnectionStatusIndicator`, `VoteResponseType`: só valores observados, sem nomes oficiais (o bundle não traz os enums).
- [ ] `VoteResultType` do **crush** (superlike) e de `vote_response_type` 5/6.

### 4. Paginação
- [x] Folder 56/49: `page_token` e `sync_token` reais capturados e usados (sessão 2).
- [x] `SERVER_GET_ENCOUNTERS`: `last_person_id` funciona como cursor sem votar (sessão 2).
- [~] People-nearby: `total_count` = tamanho da página. `last_block:true` só no offset 100000, e ainda assim vêm usuários (sessão 2). Não há fim real observado.

### 5. Comandos de escrita (todos "inferido, não executado")
Documentados a partir do JS/schema em `commands/`: `SERVER_ENCOUNTERS_VOTE`, `SERVER_SECTION_USER_ACTION`, `SERVER_ADD_PERSON_TO_FOLDER`, `SERVER_REMOVE_PERSON_FROM_FOLDER`, `SERVER_OPEN_CHAT`, `SERVER_GET_CHAT_MESSAGES`, `SERVER_SEND_CHAT_MESSAGE`, `SERVER_CHAT_MESSAGE_READ`, `SERVER_USER_ACTION`, `SERVER_VISITING_SOURCE`, `SERVER_SAVE_USER`, `SERVER_SAVE_APP_SETTINGS`, `SERVER_SAVE_SEARCH_SETTINGS`, `SERVER_UPDATE_LOCATION`, `SERVER_SEND_USER_REPORT`, `SERVER_DELETE_ACCOUNT`.

Dúvidas específicas:
- [ ] `SERVER_OPEN_CHAT` marca mensagens como lidas no servidor, ou só o `SERVER_CHAT_MESSAGE_READ` subsequente? Isso define se dá para ler conversas sem recibo de leitura.
- [ ] `SERVER_GET_CHAT_MESSAGES` sozinho (sem `OPEN_CHAT`) funciona e é "silencioso"?
- [ ] `SERVER_GET_USER` de terceiro **sem** `visiting_source` (ou com `is_prefetch:true`) registra visita? O JS só adiciona `visiting_source` quando `id !== meu_id`. Hipótese: sem esse campo não há visita, mas isso não foi verificado.
- [ ] Resposta real do voto (`CLIENT_ENCOUNTERS_VOTE`): estrutura de match, `quota`.

### 6. Seções não cobertas no tráfego
- [ ] Chat/mensagens (proibido abrir: recibo de leitura).
- [ ] Perfil de terceiros (proibido abrir: registra visita).
- [x] "Curtiu você" sem premium: **a folder 6 NÃO volta vazia**. Com a conta grátis o servidor devolve a seção com `total_count` real e os `users[]` reais (quem te curtiu), porém com **gating de campos server-side**: devolve `user_id`, `their_vote:2`, `allow_smile`, `allow_chat_from_match_screen`, `albums` e `profile_photo`, e, com **projeção ampla** + `request_interests`, devolve o **perfil textual quase completo** via `profile_fields` (localização, about, sexualidade, altura, fumo/bebida, educação, trabalho, religião, signo, pets, personalidade…) + `gender`. O **nome** (1º) vaza pelo título do álbum (`"Photos of <nome>"`). **A foto, porém, é censurada server-side**: a `large_url` baixa um JPEG degradado (resolução efetiva ~1/4, rosto borrado; medido pela perda de detalhe fino e confirmado a olho), menos que o frontend mas ainda censurado — o servidor não entrega o rosto limpo à conta grátis. Bloqueado também: `name` exato e `dob`/idade. Logo, sem premium dá para montar quase o perfil textual + 1º nome + foto borrada, mas **não** o rosto limpo. **Correção:** duas análises anteriores desta sessão erraram sobre a foto — uma disse "borrada e perfil bloqueado", outra "foto real / só client-side"; a verdade é mista (texto vaza, foto é censurada server-side). Detalhes em `commands/SERVER_GET_USER_LIST.md#folder-6-liked-you`. Alavanca testada (com OK explícito do usuário): `SERVER_GET_USER` com cada `user_id` vazado da folder 6 → **bloqueado** nos 3 (`error_code:1000`, `0030-0403-0001`, gate server-side), mesmo com pipeline validado contra o próprio id. Detalhes em `commands/SERVER_GET_USER.md#gate-perfil-de-quem-te-curtiu-sem-premium--bloqueado`. Ou seja, o id criptografado não expande nome/foto reais sem premium/match.
- [ ] Favoritos (`/favourites` não é rota URL; a aba fica dentro de conexões). Visitantes (`/visitors` é alias de conexões; a lista de visitantes parece vir misturada na folder 56 com `is_visitor`).
- [x] Notificações em tempo real: veja `commands/COMET.md` (sessão 2). Eventos reais ainda não observados.

### 7. Ferramentas
- O REA foi usado para descobrir alvos CDP (`list_browser_targets`). A captura de rede, o download dos bundles e a análise estática foram feitos com Playwright via CDP + scripts Python, porque o volume dos bundles (5,6 MB, 92 chunks) e a necessidade de cruzar com o protobuf tornaram o pipeline próprio mais direto. Pendente: rodar `analyze_web_bundle`/`analyze_javascript_application` do REA sobre os chunks para um grafo de chamadas formal.

---

## Sessão 6 (2026-11-17): filtros de busca no cliente oficial

Autorizado pelo usuário na conversa ("entre no frontend oficial no badoo, teste a api de filtros"). Navegador: Chromium com o perfil `.config/badoo_bot/manual-chromium` + CDP em loopback; o cookie `session` do `.env` foi injetado no perfil e, depois do redirecionamento de login, o navegador passou a usar uma sessão própria (outro cookie `session`).

### Ações executadas
| ação | qtd | alvo | revertido? |
|---|---:|---|---|
| `SERVER_SAVE_SEARCH_SETTINGS` pela UI oficial (`languages=en`, `height 160–179`, "Clear All") | 4 | sessão do navegador | sim, filtros estendidos zerados no fim |
| `SERVER_APP_STARTUP` variantes + `SERVER_GET_SEARCH_SETTINGS` (bisseção) | ~70 | sessão do `.env` | leitura |
| `SERVER_SAVE_SEARCH_SETTINGS` pela API (idioma, distância 5 km, 4 filtros, persistência) | ~20 | sessões `.env` e navegador | sim: distância 12 km, nenhum filtro estendido, `gender/age/location` intactos |
| `SERVER_GET_ENCOUNTERS` para medir aplicação | ~5 | fila | leitura, nenhum voto |

### Fechado
- [x] Filtros estendidos e raio funcionam na conta grátis; dependem de `MinorFeature` `39, 674, 675, 725` no startup (papel de cada uma medido).
- [x] Formato do save do cliente oficial, incluindo faixa (`height`).
- [x] Semântica de `select_type` (1 única, 2 múltipla, 3 faixa) e `can_relax` ("See other people if I run out").
- [x] Limite de 3 filtros: é por sessão. Com `max_filters: 3` no GET, o servidor guarda os 3 primeiros do request e descarta o resto sem erro; sem `max_filters`, guarda e aplica 5+ (medido). A UI oficial bloqueia o 4º com paywall.

### Ainda aberto
- [ ] Por que os filtros estendidos da sessão do `.env` são zerados por um novo `SERVER_APP_STARTUP`, enquanto os da sessão do navegador sobrevivem (inclusive a startups feitos pelo nosso cliente). Hipóteses não testadas: o backend do projeto rodando na porta 8000 com a mesma sessão; diferença na forma como cada sessão foi criada. Isolar exige parar esse processo.
- [x] Qual filtro o servidor descarta: os que vêm depois do 3º na ordem do request.
- [ ] Por que a sessão do `.env` não recebe `max_filters` e a do navegador recebe (não são as `supported_minor_features`).
- [ ] Aplicação à fila dos filtros que antes vinham travados (`height`, `smoking`, `children`, `drinking`) medida só pelo cliente oficial aceitar o save; a proporção na fila foi medida apenas para `languages`.
- [ ] Filtros estendidos aplicados também na folder 10 (Por perto): não medido.
- [ ] Efeito exato de `can_relax: false`.
