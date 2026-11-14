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
| `GET /api/v1/search-settings` | Lê os filtros do feed de Encontros e o formulário (gênero, idade, distância, intenção e filtros estendidos, com os bloqueados por premium marcados) | `SERVER_GET_SEARCH_SETTINGS` |
| `POST /api/v1/search-settings` | Salva só as alterações enviadas; recusa filtros bloqueados antes de gravar | `SERVER_SAVE_SEARCH_SETTINGS` |
| `GET /api/v1/locations` | Busca cidades por nome (`q`, `limit`); devolve `city_id` para a próxima rota | `SERVER_SEARCH_LOCATIONS` |
| `POST /api/v1/location` | Define a localização de busca por `city_id`. **Muda a localização real da conta** | `SERVER_SAVE_LOCATION` |

Todos os parâmetros, modelos e respostas de sucesso são gerados a partir dos endpoints. Cada operação descreve o comportamento de consulta. A pesquisa mais ampla permanece em [`docs/api/`](../docs/api/README.md): um comando documentado ali não fica automaticamente disponível neste serviço.

**Filtros de busca server-side (SearchSettings), compartilhados por Encontros e Por perto.** `GET/POST /api/v1/search-settings` lê e grava os filtros reais da conta: gênero, idade, distância, intenção e os filtros estendidos (idiomas, sexualidade, status, e os bloqueados por premium como altura, filhos, bebida, fumo). O formulário e as opções vêm do próprio servidor, então o catálogo é o que a conta tem — não há lista fixa no código. O POST relê o estado atual, aplica só as alterações enviadas (ida e volta, confirmado ao vivo em 2026-11-13, inclusive para filtros estendidos via `extended_settings.options[].selected`) e recusa filtros bloqueados antes de gravar. **Aplicar é uma escrita na conta** (reversível).

As SearchSettings valem **nos dois feeds**: confirmado ao vivo que salvar gênero/idade muda o que o Por perto (folder 10) devolve — por exemplo, idade 18–25 passou a leva de (20,40) para (18,25), e gênero alternou homens/mulheres. No frontend, o funil das abas Por perto e Encontros abre o mesmo editor; aplicar recarrega a lista já filtrada pelo servidor.

**Só gênero, idade e localização são aplicados numa conta grátis.** Medido ao vivo: o raio/distância e **todos os filtros estendidos** (idiomas, sexualidade, status, altura, filhos, bebida, fumo) são aceitos no save mas **não têm efeito** na busca — ex.: com `languages=English` ativo, a proporção de quem fala inglês nos Encontros ficou 6/60 → 6/60. É enforcement premium ("Get Badoo Premium to use them all"). Por isso o editor envia só gênero/idade/intenção e mostra os demais na seção "Badoo Premium", desabilitados; a localização usa a rota própria abaixo.

**Localização e raio NÃO são editáveis pelas SearchSettings** (no plano grátis o servidor aceita na resposta mas reverte; é recurso de premium). Para mudar a localização de busca existe uma rota própria: `POST /api/v1/location` com um `city_id` (resolvido por `GET /api/v1/locations`). Ela chama `SERVER_SAVE_LOCATION` e **muda a localização real da conta** — confirmado ao vivo que persiste e reorienta os Encontros (ex.: Itaboraí → Rio de Janeiro move a fila para perfis do Rio); o Por perto também segue, de forma menos nítida. Como isso faz as outras pessoas verem o usuário na nova cidade (falsear localização), a interface mostra um aviso explícito e o operador confirma. Não há como saber as coordenadas originais do aparelho pela API; para voltar, escolha a cidade de origem de novo.

A projeção da folder 10 ainda traz, por pessoa, idade, cidade, distância, status online, idiomas e interesses — usados nos cartões.

## Sessão e proteção dos dados

- O servidor exige a chave do operador para configuração, dados e documentação. Sem chave configurada, essas rotas ficam indisponíveis.
- HTTPX mantém a conexão e acompanha mudanças do valor do cookie durante a execução. A configuração inicial vem de `.env`; mudanças em memória não reescrevem esse arquivo. Ao trocar o cookie configurado, reinicie o backend.
- O destino é restrito a `badoo.com` e hosts regionais. O servidor não segue redirects nem aceita URLs ou comandos arbitrários do consumidor.
- Todas as chamadas compartilham um controle com intervalo mínimo de 3,5 segundos após a conclusão da chamada anterior e até oito chamadas admitidas em andamento/espera. Não há retry automático ou polling.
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
