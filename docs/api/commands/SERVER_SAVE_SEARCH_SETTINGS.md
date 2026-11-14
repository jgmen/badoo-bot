# SERVER_SAVE_SEARCH_SETTINGS

**Status:** **observado** (sessão 4, 2026-11-13: alterou a idade máxima de 40 para 41 e restaurou; estado final idêntico ao original, conferido).

## Resultado real (sessão 4)

- **Ler antes:** `SERVER_GET_SEARCH_SETTINGS` (502) `{context_type:1}` → **504** `client_search_settings {context_type, current_settings, extended_settings, settings_form, promo_blocks}`. `current_settings` é um `SearchSettingsValues`: `{gender:[2], age:{start,end}, distance:{end}, location_id, tiw_phrase_id}`.
- **Salvar:** mande o `current_settings` **completo**, com a alteração, em `settings`. A resposta é o envelope **6004** com `CLIENT_SEARCH_SETTINGS` (504) já atualizado, 3 × `CLIENT_PERSON_NOTICE` (138, contadores) e um corpo 455 sem payload (inf: sinal de "lista de encontros invalidada").
- **Restaurar:** salve o `current_settings` original. Foi conferido campo a campo.

### Filtros estendidos (sessão 5, 2026-11-13, confirmado ao vivo via backend HTTP)

Os filtros estendidos (idiomas, sexualidade, status de relacionamento, altura, filhos, bebida, fumo) **não** aparecem em `current_settings`; o estado deles vem em `extended_settings.filters[].options[].selected` da resposta do GET. Para **salvar**, mande de volta o `extended_settings` inteiro com os `selected` alterados, no mesmo request (`{context_type:1, settings:<current_settings>, extended_settings:<…>}`).

- Confirmado: selecionar `relationship: "Single"` via `selected:true` no round-trip → o GET seguinte mostrou `Single` selecionado; restaurar (selecionar nenhum) voltou ao estado original. `age` intacto nos dois passos.
- `select_type: 2` = escolha única; os demais são múltipla escolha. `is_locked: true` = filtro premium — salvar com ele muda a cara pode ser recusado/ignorado pelo servidor; o backend deste projeto recusa antes de gravar.
- A distância usa **valores fixos**: `distance.fixed_end` recebe o `value` de um item de `settings_form.distance_slider_settings.fixed_values` (ex.: `"a_<loc>_50_Km"`), não um número em `end`.
- A intenção é `tiw_phrase_id` (um dos `settings_form.tiw_ideas[].tiw_phrase_id`); `0` limpa.
- Catálogo observado numa conta grátis: `languages` (96 opções, livre), `sexuality` (livre), `relationship` (livre), `height`/`children`/`drinking`/`smoking` (bloqueados, premium). "Pets" não apareceu nessa conta; a lista é dinâmica por conta/região. `context_type` 1 e 2 devolvem o mesmo conjunto; 3+ é recusado.

### As SearchSettings filtram TAMBÉM o people-nearby (folder 10) — confirmado ao vivo

Correção de uma leitura anterior: salvar as SearchSettings **filtra a folder 10**, não só os Encontros. Testado em 2026-11-13 (salvar → ler folder 10 → restaurar):

- `age` 18–25 → o Por perto passou de idades (20,40) para **(18,25)**.
- `gender` [1] → o Por perto passou de 20 mulheres para **20 homens**; restaurar voltou a mulheres.

O que a folder 10 ignora é só o `location_id`/raio: ela centra na geolocalização do aparelho e devolve uma janela pequena e fixa (daí a limitação de "mirar" alguém em [`../liked-you-photo-bypass.md`](../liked-you-photo-bypass.md)). Passar `search_settings`/`search_string` **inline** no request da folder 10 **não** funciona — é preciso salvar.

### O que de fato é aplicado numa conta GRÁTIS (medido em 2026-11-13)

Salvar não garante que o filtro seja **aplicado**. Numa conta grátis:

- **Enforçados (mudam a fila):** `gender` e `age` (confirmado: idade 18–25 estreitou o Por perto para 18–25; gênero alternou homens/mulheres). A **localização** só muda por `SERVER_SAVE_LOCATION` (32), não por `location_id`/`distance` nas SearchSettings.
- **Salvam mas NÃO são aplicados (premium):** o **raio/distância** (`distance.fixed_end` reverte para o padrão ~50 km) e **todos os filtros estendidos** (`languages`, `sexuality`, `relationship`, `height`, `children`, `drinking`, `smoking`), mesmo os marcados `is_locked:false` e mesmo ativados via `selected_filters_order`. Teste decisivo: com `languages=English` ativo, a proporção de quem fala inglês nos encounters ficou **6/60 → 6/60** (efeito nulo). Bate com o banner oficial "Your first 3 are on us! Get Badoo Premium to use them all": no grátis, o enforcement é premium. O combinado 579 `_AND_GET_ENCOUNTERS` retornou erro de upstream nos testes.
- Portanto, no cliente deste projeto, só gênero/idade/localização são oferecidos como filtros ativos; o resto aparece como "Badoo Premium", desabilitado.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_SAVE_SEARCH_SETTINGS` |
| `message_type` (request) | **503** |
| campo no `body[0]` | `server_save_search_settings` |
| tipo protobuf do request | `badoo.bma.ServerSaveSearchSettings` |
| resposta(s) esperada(s) | 504 `CLIENT_SEARCH_SETTINGS` |
| seção | Encontros / busca |
| onde está no JS | `4169.*.js`, model `search-settings` (`get 502→504`, `set 503→504`); também `signup.*.js` (`new Ay(503, …setContext(223).setContextType(1).setSettings(…tiw_phrase_id))`) |
| efeito colateral | Altera a configuração da conta (reversível). Não executado. |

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
