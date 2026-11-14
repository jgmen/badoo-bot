# SERVER_GET_SEARCH_SETTINGS

**Status:** observado em tráfego (1 chamadas capturadas). Executado só pelo próprio front ao navegar, ou por mim fora do navegador quando a tabela de testes diz isso.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_GET_SEARCH_SETTINGS` |
| `message_type` (request) | **502** (header `X-Message-type: 502`) |
| campo no `body[0]` | `server_get_search_settings` |
| tipo protobuf do request | `badoo.bma.ServerGetSearchSettings` |
| `message_type` da resposta (envelope) | 504 (`CLIENT_SEARCH_SETTINGS`) |
| corpos (`body[].message_type`) na resposta | 504 `CLIENT_SEARCH_SETTINGS` |
| páginas / ações que disparam | `/encounters` ao clicar no ícone de filtros do navbar (abre o painel; não salvei nada). |
| efeito colateral | nenhum conhecido (leitura) |

## O que faz

Lê os filtros de busca (idade, distância, gênero…) de um contexto. Request: `context_type: 1` (`SearchType`; 1 = encounters, inferido). Resposta: `CLIENT_SEARCH_SETTINGS` (504). Para salvar seria `SERVER_SAVE_SEARCH_SETTINGS` (503) ou `SERVER_SAVE_SEARCH_SETTINGS_AND_GET_ENCOUNTERS` (579), não executados.

## Exemplo de request (anonimizado)

Variante 1:

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 502,
      "server_get_search_settings": {
        "$gpb": "badoo.bma.ServerGetSearchSettings",
        "context_type": 1
      }
    }
  ],
  "message_id": 1,
  "message_type": 502,
  "version": 1,
  "is_background": false
}
```

### Schema completo de `ServerGetSearchSettings` (do bundle, estático)

| campo | label | tipo | visto no tráfego |
|---|---|---|---|
| `context_type` | opt | enum `SearchType` | sim |
| `game_mode` | opt | enum `GameMode` |  |

## Exemplo de resposta (estrutura anonimizada)

Strings trocadas por `"<str>"`. Números que não são enums/flags foram zerados. Listas foram reduzidas a 1 elemento, que junta as chaves vistas em todas as respostas capturadas.

```json
{
 "$gpb": "badoo.bma.BadooMessage",
 "message_type": 504,
 "version": 1,
 "message_id": 0,
 "object_type": 343,
 "body": [
  {
   "$gpb": "badoo.bma.MessageBody",
   "client_search_settings": {
    "$gpb": "badoo.bma.ClientSearchSettings",
    "context_type": 0,
    "current_settings": {
     "$gpb": "badoo.bma.SearchSettingsValues",
     "gender": [2],
     "age": {
      "$gpb": "badoo.bma.SliderValue",
      "start": 0,
      "end": 0
     },
     "distance": {
      "$gpb": "badoo.bma.SliderValue",
      "end": 0
     },
     "location_id": 0,
     "tiw_phrase_id": 0
    },
    "settings_form": {
     "$gpb": "badoo.bma.SearchSettingsForm",
     "tiw_ideas": [
      {
       "…": "(4 chaves omitidas)"
      }
     ],
     "age_slider_settings": {
      "$gpb": "badoo.bma.Slider",
      "min_value": 0,
      "max_value": 0,
      "step": 0,
      "min_range": 0,
      "is_left_adjustable": true,
      "unit_type": 0
     },
     "distance_slider_settings": {
      "$gpb": "badoo.bma.Slider",
      "min_value": 0,
      "max_value": 0,
      "step": 0,
      "min_range": 0,
      "is_left_adjustable": false,
      "unit_type": 1
     },
     "location_name": "<str>",
     "is_gender_hidden": false,
     "enable_location_settings": true
    },
    "extended_settings": {
     "$gpb": "badoo.bma.ExtendedSearchSettings",
     "filters": [
      {
       "…": "(11 chaves omitidas)"
      }
     ],
     "max_filters": 0,
     "max_filters_explanation": "<str>"
    },
    "promo_blocks": [
     {
      "$gpb": "badoo.bma.PromoBlock",
      "mssg": "<str>",
      "header": "<str>",
      "ok_payment_product_type": 1,
      "promo_block_type": 367,
      "promo_block_position": 18,
      "buttons": ["…"]
     }
    ]
   },
   "message_type": 504
  }
 ],
 "responses_count": 1,
 "is_background": false,
 "vhost": "<str>"
}
```
