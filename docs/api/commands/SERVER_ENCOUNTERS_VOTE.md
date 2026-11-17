# SERVER_ENCOUNTERS_VOTE

**Status:** **observado** (sessão 3, 2026-11-13: 1 pass e 1 like, fora do navegador).

## Resultado real (sessão 3)

Request igual ao exemplo abaixo (`first_photo_id` = id da 1ª foto do álbum 2). Resposta: envelope 132 com `client_vote_response {vote_response_type, message, person_id, match_mode, accent_color}`. Nos dois votos (pass `3` e like `2`, sem match) veio `vote_response_type:1` (inf: voto aceito sem match), `message:""`, `match_mode:0`, `accent_color:0`. O `person_id` da resposta vem no formato curto (65 caracteres), diferente do `user_id` de 76 enviado. Resposta de match e de cota esgotada: não observadas.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_ENCOUNTERS_VOTE` |
| `message_type` (request) | **80** |
| campo no `body[0]` | `server_encounters_vote` |
| tipo protobuf do request | `badoo.bma.ServerEncountersVote` |
| resposta(s) esperada(s) | 132 `CLIENT_ENCOUNTERS_VOTE` |
| seção | Encontros |
| onde está no JS | `8651.*.js`, model `Encounters` (`setRequestMessageType:80`, `setResponseMessageType:132`), função `_constructVoteEntity`; UI em `4000.*.js` (`handleVoteYes`/`handleVoteNo`) e `connections.*.js` (`voteType:e?2:3`) |
| efeito colateral | **Afeta terceiros**: a pessoa recebe a curtida e pode virar match. Consome cota de votos. |

## Voto confirmado no servidor (2026-11-14, observado)

Like num perfil da fila: `SERVER_GET_USER` com projeção `[550, 560]` deu `my_vote:1` antes e **`my_vote:2` depois** (`their_vote:1` nos dois). Um perfil de controle, sem voto, continuou `my_vote:1`. O voto pela API fica registrado na conta. Ao todo, 3 likes dados nesta verificação (2 por script e 1 pelo frontend), todos com `vote_response_type:1`.

## Match, crush e cota (sessão 4, análise do JS: `encounters.*.js`, `8651.*.js`, `1087.*.js`)

| `vote_response_type` | significado | o que o front faz |
|---:|---|---|
| 1 | voto aceito, sem match | nada (obs na sessão 3) |
| **3** | **match** | `isServerMatch = 3 === vote_response_type`. Abre a tela de match com `is_crush_match`, `allow_chat_from_match_screen`/`can_chat`, `can_smile` e a foto (`match_params`). Atualiza o cache com `isMatch:true` |
| **5** | **ação exigida** (sem match) | rejeita a promise. A resposta traz `feature {required_action, product_type, display_images}`. `required_action` 4 ou 9 = **cota de likes esgotada** (vai para `VOTE_QUOTA_REACHED` com `SERVER_GET_PRODUCT_EXPLANATION`). 6 = pagamento/premium. 2 = adicionar fotos |
| **6** | **mensagem do servidor** | rejeita e mostra `message` (ex.: aviso de filtros/configurações) |

- `their_vote` **7** = **crush** (superlike) recebido. O front trata `2` ou `7` como "a outra pessoa curtiu", e um match pode ser resolvido no cliente (`client_side_match`) quando o meu voto é 2 e o `their_vote` é 2 ou 7.
- **Cota sem votar:** `SERVER_GET_ENCOUNTERS` traz `quota {yes_votes_quota}` (`VotingQuota`) em toda resposta. Observado: 50 → 49 depois de 1 like. O front decrementa localmente a cada like (`decreaseYesVoteQuota`) e invalida a fila quando chega a 0. Pass não consome a cota.
- Para saber antes de votar se a outra pessoa já curtiu: projeção **560** (`their_vote`). Para premium, ela vem preenchida; sem premium, veio `1` em tudo no teste (inf: o servidor esconde).

## O que faz

Voto do Encontros (curtir/passar). O front monta assim:

```js
new ServerEncountersVote()
  .setPersonId(e.id).setVote(e.voteType).setVoteSource(e.source)
  .setIsForCachedEncounters(e.cached||false).setClientSideMatch(e.canClientMatch||false)
  .setFirstPhotoId(e.firstPhotoId||"").setHiddenPhotoIds(e.hiddenPhotoIds||[]).setIsEngagedVote(e.isEngagedVote||false)
```

`vote`: **2 = sim (like)**, **3 = não (pass)**, tirado de `voteType:e?2:3` no JS. Nos perfis ainda não votados, `my_vote`/`their_vote` vêm como 1 (inferido: 1 = sem voto). O crush ("superlike") usa outro caminho na UI (`handleCrush`), e não identifiquei o valor de `vote` dele.

A resposta `CLIENT_ENCOUNTERS_VOTE` (132) traz `client_vote_response {vote_response_type, message, person_id, can_chat, is_crush_match, match_params, quota…}`. O front trata `vote_response_type` 5 e 6 como casos especiais (inferido: match/erro de cota). Há também a versão em lote `SERVER_MULTIPLE_ENCOUNTERS_VOTES` (745).

## Exemplo de request (montado a partir do JS/schema, valores fictícios)

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 80,
      "server_encounters_vote": {
        "$gpb": "badoo.bma.ServerEncountersVote",
        "person_id": "<USER_ID>",
        "vote": 2,
        "vote_source": 1,
        "is_for_cached_encounters": false,
        "client_side_match": false,
        "first_photo_id": "<PHOTO_ID>",
        "hidden_photo_ids": [],
        "is_engaged_vote": false
      }
    }
  ],
  "message_id": 7,
  "message_type": 80,
  "version": 1,
  "is_background": false
}
```

Monte o corpo, serialize compacto, calcule o `X-Pingback` sobre esse texto (`../scripts/pingback.py`) e envie com `X-Message-type` igual ao `message_type`.

## Schema de `ServerEncountersVote` (bundle)

| campo | label | tipo | |
|---|---|---|
| `person_id` | req | string |
| `vote` | req | enum `VoteResultType` |
| `photo_id` | opt | string |
| `vote_source` | opt | enum `ClientSource` |
| `is_for_cached_encounters` | opt | bool |
| `place_id` | opt | string |
| `client_side_match` | opt | bool |
| `game_mode` | opt | enum `GameMode` |
| `vote_method` | opt | enum `VoteMethod` |
| `is_offline_vote` | opt | bool |
| `reaction` | opt | message `Reaction` |
| `first_photo_id` | opt | string |
| `share_token` | opt | string |
| `is_college_space` | opt | bool |
| `hidden_photo_ids` | rep | string |
| `is_engaged_vote` | opt | bool |
| `is_vote_on_enhanced_recommendation` | opt | bool |
| `is_vote_on_best_bee` | opt | bool |
| `hp_screen_option` | opt | int32 |
| `promo_source` | opt | enum `PromoBlockType` |
| `vote_beeline_collection_location` | opt | enum `ListCollectionLocation` |
| `is_trending_tab` | opt | bool |
| `chat_message` | opt | message `ChatMessage` |
| `section_id` | opt | string |
| `feed_id` | opt | string |
| `time_spent_on_profile_ms` | opt | int64 |
| `profile_tracking_id` | opt | string |
| `chapters_seen` | opt | int32 |
| `chapter_id` | opt | string |
| `profile_cards_seen` | opt | int32 |
| `stat_user_source` | opt | enum `StatUserSource` |
| `stat_user_view` | opt | enum `StatUserView` |  |
