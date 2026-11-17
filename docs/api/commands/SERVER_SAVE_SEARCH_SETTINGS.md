# SERVER_SAVE_SEARCH_SETTINGS

**Status:** **observado** (sessão 4, 2026-11-13: alterou a idade máxima de 40 para 41 e restaurou; estado final idêntico ao original, conferido).

## Resultado real (sessão 4)

- **Ler antes:** `SERVER_GET_SEARCH_SETTINGS` (502) `{context_type:1}` → **504** `client_search_settings {context_type, current_settings, extended_settings, settings_form, promo_blocks}`. `current_settings` é um `SearchSettingsValues`: `{gender:[2], age:{start,end}, distance:{end}, location_id, tiw_phrase_id}`.
- **Salvar:** mande o `current_settings` **completo**, com a alteração, em `settings`. A resposta é o envelope **6004** com `CLIENT_SEARCH_SETTINGS` (504) já atualizado, 3 × `CLIENT_PERSON_NOTICE` (138, contadores) e um corpo 455 sem payload (inf: sinal de "lista de encontros invalidada").
- **Restaurar:** salve o `current_settings` original. Foi conferido campo a campo.

### Sessão 6 (2026-11-17): filtros avançados funcionam na conta grátis — observado no cliente oficial

**Correção das sessões anteriores.** A conclusão "filtros estendidos e raio são premium/ignorados no grátis" estava **errada**. O cliente deste projeto anunciava um `SERVER_APP_STARTUP` desatualizado e, por isso, o servidor devolvia o **formulário legado**: 7 filtros (4 com `is_locked:true`), distância em valores fixos (`fixed_end`) e filtros que salvavam sem efeito. O cliente oficial (web, `app_version 6.2928.0`), na mesma conta grátis, recebe o formulário novo e os filtros são aplicados.

Como foi observado: Chromium com perfil do projeto + CDP, escuta passiva da `mwebapi` (Playwright, corpos de request/resposta) enquanto se navegava no painel oficial (`[data-qa="navbar-icon"]` → `filters-selector` "More options" → `advanced-filters-selector` → `filters-modal-selection-button` → `button[data-qa=button]` "Apply Filters"), seguido de reprodução fora do navegador. Capturas com segredos ficaram fora do repositório.

#### O que destrava o formulário novo: `supported_minor_features` no startup

O `ServerGetSearchSettings` do cliente oficial é idêntico ao nosso (`{context_type:1}`). A diferença está no startup da sessão: o cliente oficial manda 235 flags em `supported_minor_features`; o projeto não mandava nenhuma. Medição com cada flag isolada (startup → `SERVER_GET_SEARCH_SETTINGS`, só leitura, host `usc1.badoo.com`):

| `supported_minor_features` | filtros | travados (`is_locked`) | distância |
|---|---|---|---|
| nenhuma (cliente antigo do projeto) | 7 | 4 (`height, children, drinking, smoking`) | fixa `fixed_end: "a_12_1917_<cidade>_50_Km"` |
| `[39]` | 7 | 4 | **numérica** `end: 12` |
| `[725]` | 7 | **0** | fixa |
| `[675]` | 12 | 9 | fixa |
| `[39, 674, 725]` | 9 | 0 | numérica |
| `[39, 675, 725]` | 12 | 0 | numérica |
| `[39, 674, 675]` | 14 | 9 | numérica |
| **`[39, 674, 675, 725]`** | **14** | **0** | **numérica** |
| as 235 do cliente oficial | 14 | 0 | numérica |

- **39** → distância numérica (`distance.end` em km; slider `min_value 2`, `max_value 161`, `unit_type 1`).
- **674** → adiciona `verified` e `user_intention`.
- **675** → adiciona `personality`, `zodiac`, `pet`, `education_level_array`, `belief`.
- **725** → tira o `is_locked` de todos os filtros.
- A versão do app (6.2925.0 × 6.2928.0) e o host (`badoo.com` × `usc1`) não mudam o resultado. `supported_features` do cliente oficial é igual ao do projeto.
- `max_filters` **não** depende das flags (com as 235 flags no nosso startup ele continua vazio na sessão do `.env`). Depende da sessão: ver "Limite de filtros ativos" abaixo. (O `3` que o backend do projeto exibia nas primeiras medições era um valor padrão do próprio backend, não do servidor.)
- Correção de uma bisseção anterior desta mesma sessão, que atribuiu tudo ao 674: o critério usado ("mais de 7 filtros **ou** nenhum travado") aceitava 9 filtros com 4 travados.

#### Catálogo observado (conta grátis, formulário novo)

`select_type`: **1 = escolha única** (radio na UI), **2 = múltipla** (checkbox), **3 = faixa** (dois selects). A caixa extra de cada diálogo, "See other people if I run out", é o campo `can_relax`.

| `id` | rótulo na UI | `select_type` | opções |
|---|---|---|---|
| `verified` | Photo verified | 1 | 1 ("Photo verified only") |
| `height` | Height | 3 | mínimo em `options` (9: `-1`=sem mínimo, `2`=150 … `9`=220), máximo em `additional_options` (10: `-1`=sem máximo, `1`=139 … `9`=219) |
| `sexuality` | Sexuality | 2 | 4 |
| `user_intention` | Here for | 2 | 3 |
| `zodiac` | Star sign | 2 | 12 |
| `languages` | Language | 1 | 96 (ids ISO: `en`, `pt`, `de`…) |
| `children` | Children | 1 | 3 |
| `pet` | Pets | 2 | 5 |
| `smoking` | Smoking | 1 | 2 |
| `drinking` | Drinking | 2 | 4 |
| `education_level_array` | Education | 2 | 5 |
| `belief` | Religion | 2 | 14 |
| `relationship` | Relationship | 1 | 3 |
| `personality` | Personality | 2 | 3 |

Nenhum veio com `is_locked` ou `is_free`. A ordem/agrupamento da UI (Popular / Lifestyle) não está no payload.

#### Formato do save do cliente oficial (observado)

```json
{"context_type": 1,
 "settings": {"age": {"start": 18, "end": 80}, "distance": {"start": 1, "end": 12},
              "gender": [2], "location_id": 1458304},
 "extended_settings": {"filters": [
   {"id": "languages", "options": [{"id": "en", "selected": true}], "can_relax": true},
   {"id": "height", "options": [{"id": "3", "selected": true}],
    "additional_options": [{"id": "5", "selected": true}], "can_relax": true}]}}
```

- `settings` leva só `age`, `distance` (`start: 1` + `end` em km), `gender` e `location_id`. O cliente oficial **não** reenvia `tiw_phrase_id` (a intenção do próprio perfil continua intacta).
- `extended_settings.filters` leva **só os filtros ativos e só as opções escolhidas**, e **todos** os ativos a cada save: a lista substitui o estado anterior (um filtro que não vai na lista é desativado). `[]` limpa tudo ("Clear All" faz isso).
- Resposta: envelope 6004 com 504 + 3 × 138 + 455. Depois o cliente oficial chama `SERVER_GET_COMMON_SETTINGS` e `SERVER_GET_ENCOUNTERS` (fila nova).
- Mandar o catálogo inteiro de volta com `selected` (formato usado antes por este projeto) também é aceito, mas é desnecessário.

#### Os filtros são aplicados (medido)

| teste | resultado |
|---|---|
| cliente oficial, `languages=en`, fila devolvida em seguida | **6/6** falam inglês |
| nosso cliente com `[39,674]` (`languages` já vinha destravado), sem filtro | 0/20 falam inglês |
| nosso cliente, `languages=en` (formato oficial) | **6/6** falam inglês (fila menor) |
| nosso cliente, `distance.end=5` | GET seguinte devolve `end: 5` (persistiu; restaurado para 12) |
| nosso cliente, 4 filtros (`languages, smoking, verified, relationship`) | ficaram 3; `smoking` descartado. **Inconclusivo:** esse startup só tinha `[39,674]` e o `smoking` estava `is_locked`. Refeito abaixo |

Compare com o formulário legado (sessão 5): `languages=en` deu 6/60 → 6/60, efeito nulo.

#### Limite de filtros ativos ("Os 3 primeiros são de graça")

Medido de novo em 2026-11-17, com o startup do projeto `[39, 674, 675, 725]` (nada travado):

**No cliente oficial (UI).** O GET traz `max_filters: 3` e `max_filters_explanation: "Os 3 primeiros são de graça! Ative o Badoo Premium para usar todos."`. Com 3 filtros escolhidos em "More options", tocar num 4º (Idioma) **não abre as opções**: abre um paywall, *"Desbloquear filtros — Use todos os filtros ao mesmo tempo com o Badoo Premium em vez de usar apenas 3. Obter Badoo Premium / Mais tarde"*. Nada foi aplicado nem comprado nesse teste.

**No servidor, depende da sessão:**

| sessão | `max_filters` no GET | enviei 5 filtros | aplicados à fila |
|---|---|---|---|
| sessão do navegador (criada pelo cliente oficial) | `3` (mesmo depois de um startup feito pelo nosso cliente) | guardou **3**, descartou 2 sem erro | só os 3 guardados (com `languages=en` e `verified` descartados: 0/20 falam inglês) |
| sessão do `.env` (criada pelo `make connect`) | ausente (inclusive com as 235 flags do cliente oficial no startup) | guardou **os 5** (e 6 num teste à parte) | **todos**: com `relationship, zodiac, pet, languages=en, verified`, a fila teve 6/6 falando inglês e 6/6 verificados |

- **Critério do descarte:** ficam os `max_filters` **primeiros na ordem do request**. Enviando `relationship, zodiac, pet, languages, verified` ficaram os 3 primeiros; na ordem inversa, `verified, languages, pet`. Com exatamente 3, todos ficam. Não há erro no envelope.
- **Por que as sessões diferem: não determinado.** Não são as `supported_minor_features` (testadas as 235). Pode ser teste A/B por sessão/aparelho, a idade da sessão ou outro campo do startup oficial; não foi isolado.
- **Consequência para o cliente:** usar o `max_filters` que o servidor devolve. Quando vier, validar antes de gravar (o servidor descartaria o excedente em silêncio); quando não vier, não impor limite próprio.

#### Onde os filtros ficam guardados

- `gender`, `age`, `distance` e `location_id` são **da conta**: as duas sessões (navegador e `.env`) viram os mesmos valores.
- Os **filtros estendidos não são da conta**: a sessão do navegador tinha `languages=en` enquanto a sessão do `.env` tinha `pt`, ao mesmo tempo. Cada cookie `session` tem o seu conjunto.
- Na sessão do navegador, os filtros **sobreviveram** a recarregar a página e a um startup feito pelo nosso cliente no host `usc1.badoo.com`.
- Na sessão do `.env`, os filtros **foram zerados por qualquer novo startup**, em `badoo.com` e em `usc1.badoo.com`, com startup mínimo ou com o startup oficial completo (cookies e headers replicados, inclusive `device_id`/`open_udid`). Com a sessão do navegador no host `badoo.com` também zerou. **Causa não determinada.** Durante os testes havia outro processo (backend do projeto, porta 8000) usando a sessão do `.env`, o que não foi isolado.
- Consequência prática: o cliente deve guardar os filtros que o operador escolheu e **reaplicar depois de cada startup**, em vez de confiar que o servidor os mantém.

#### People-nearby (folder 10)

Salvar as SearchSettings filtra também a folder 10 (sessão 5: idade 18–25 estreitou o Por perto para 18–25; gênero alternou homens/mulheres). Passar `search_settings`/`search_string` **inline** no request da folder 10 não funciona — é preciso salvar. Filtros estendidos na folder 10 não foram medidos nesta sessão.

#### Localização

A cidade de busca muda por `SERVER_SAVE_LOCATION` (32), não por `location_id` nas SearchSettings (o servidor ecoa e reverte). Ver [`../liked-you-photo-bypass.md`](../liked-you-photo-bypass.md).

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_SAVE_SEARCH_SETTINGS` |
| `message_type` (request) | **503** |
| campo no `body[0]` | `server_save_search_settings` |
| tipo protobuf do request | `badoo.bma.ServerSaveSearchSettings` |
| resposta(s) esperada(s) | 504 `CLIENT_SEARCH_SETTINGS` |
| seção | Encontros / busca |
| onde está no JS | `4169.*.js`, model `search-settings` (`get 502→504`, `set 503→504`); também `signup.*.js` (`new Ay(503, …setContext(223).setContextType(1).setSettings(…tiw_phrase_id))`) |
| efeito colateral | Altera a configuração da conta (reversível). Executado e restaurado nas sessões 4–6. |

## O que faz

Salva os filtros de busca (idade, distância, gênero, intenção…) de um `context_type` (1 = encounters, inferido). `settings` é `SearchSettingsValues` (veja `../reference/proto-messages.md`). Também existem `SERVER_SAVE_SEARCH_SETTINGS_AND_GET_ENCOUNTERS` (579) e `SERVER_SAVE_SEARCH_SETTINGS_AND_GET_USER_LIST` (420).

## Exemplo de request (montado a partir do JS/schema, valores fictícios)

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 503,
      "server_save_search_settings": {
        "$gpb": "badoo.bma.ServerSaveSearchSettings",
        "context_type": 1,
        "settings": {
          "$gpb": "badoo.bma.SearchSettingsValues",
          "age": {
            "$gpb": "badoo.bma.SliderValue",
            "start": 18,
            "end": 30
          }
        }
      }
    }
  ],
  "message_id": 17,
  "message_type": 503,
  "version": 1,
  "is_background": false
}
```

Monte o corpo, serialize compacto, calcule o `X-Pingback` sobre esse texto (`../scripts/pingback.py`) e envie com `X-Message-type` igual ao `message_type`.

## Schema de `ServerSaveSearchSettings` (bundle)

| campo | label | tipo | |
|---|---|---|
| `context_type` | opt | enum `SearchType` |
| `settings` | opt | message `SearchSettingsValues` |
| `extended_settings` | opt | message `ExtendedSearchSettings` |
| `encounters_request` | opt | message `EncountersRequest` |
| `user_field_filter` | opt | message `UserFieldFilter` |
| `context` | opt | enum `ClientSource` |
| `game_mode` | opt | enum `GameMode` |
| `reset` | opt | bool |
| `screen_context` | opt | message `ScreenContext` |
| `search_interest_form` | opt | message `SearchInterestForm` |
| `opt_out_filter_relaxation` | opt | bool |  |
