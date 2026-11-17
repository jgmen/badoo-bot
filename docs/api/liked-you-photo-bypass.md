# Técnica: desembaçar a foto de quem te curtiu (sem premium)

**Status:** provado empiricamente (2026-11-13, conta grátis, `is_premium:false`). Achei um liker real pela busca e baixei o rosto nítido; configs restauradas e verificadas.

## Ideia central

A censura da foto no "Curtiu você" (`SERVER_GET_USER_LIST` folder 6) é **específica daquele contexto**, não uma propriedade do usuário nem da conta:

- Na **folder 6** (liked-you), a `profile_photo.large_url` aponta para uma variante **degradada server-side** (resolução efetiva ~1/4, rosto borrado). Ver [`commands/SERVER_GET_USER_LIST.md#folder-6-liked-you`](commands/SERVER_GET_USER_LIST.md#folder-6-liked-you).
- No **feed de busca/descoberta** (encounters e people-nearby/folder 10), a foto da **mesma pessoa** vem **nítida/real** (medido: perda de detalhe fino alta, como numa foto normal).

Logo: se você **localizar o liker no feed de busca**, pega a foto real dele. E você tem como localizá-lo porque a folder 6 **vaza os atributos** necessários (ver a mesma doc): o `user_id` (→ id numérico decodificável, [`enums.md#user-id-token`](enums.md#user-id-token)), o **primeiro nome** (título do álbum) e o **perfil textual** (`profile_fields`: cidade, gênero, etc.).

## Por que o liker não aparece na sua busca "normal"

O feed de busca é filtrado pelas suas **SearchSettings** (gênero procurado, faixa etária, raio, localização). Um liker só aparece se casar com esse filtro. No caso real: a conta buscava `gender:[2]` num raio de 17 km de uma cidade; os likers eram `gender:1` e/ou moravam 40–60 km longe → **fora do filtro**. Basta **adaptar o filtro ao alvo** (temporariamente) para ele aparecer.

## Passo a passo

1. **Colher alvos:** `python scripts/liked_you.py` → id numérico, 1º nome, `profile_fields` (cidade, gênero) de cada liker.
2. **Ler SearchSettings atuais** (`SERVER_GET_SEARCH_SETTINGS` 502, `context_type:1`) — vira o **backup**. Campos em `current_settings` (`SearchSettingsValues`): `gender[]`, `age{start,end}`, `distance{end}`, `location_id`, `tiw_phrase_id`.
3. **Adaptar ao alvo** e salvar (`SERVER_SAVE_SEARCH_SETTINGS` 503): `gender` = gênero do alvo, `age` amplo (18–80). **Correção (sessões 5 e 6): `location_id` não persiste via `SERVER_SAVE_SEARCH_SETTINGS`** — o servidor ecoa a mudança e reverte. A **distância** só é editável quando o startup anuncia `MinorFeature 39`: aí ela é numérica (`distance:{start:1,end:<km>}`, 2–161) e persiste; sem a flag ela vem em valores fixos e reverte (era o caso do script abaixo e da sessão 5, que concluiu erroneamente que era premium). Ver [`commands/SERVER_SAVE_SEARCH_SETTINGS.md`](commands/SERVER_SAVE_SEARCH_SETTINGS.md). Para mudar a localização de busca de verdade, use **`SERVER_SAVE_LOCATION` (32)** com `{p_integer:{value:<city_id>}}` — isso persiste e reorienta Encontros (e, em parte, o Por perto), **mas muda a localização real da conta** (os outros passam a te ver na nova cidade). Resolver cidade→`city_id` com `SERVER_SEARCH_LOCATIONS` (29).
4. **Varrer o feed** cruzando pelo id numérico: `SERVER_GET_ENCOUNTERS` (81, pagina por `last_person_id`) e/ou `SERVER_GET_USER_LIST` folder 10 (pagina por `offset`). Para cada usuário, decodificar o id e comparar com os alvos.
5. **No match:** baixar a `profile_photo.large_url` — agora é o **JPEG real**. Confirmar com a métrica de nitidez (resíduo por blocos de 4px: alto = real, ~0 = censurado).
6. **Restaurar** as SearchSettings originais (`503` com o backup) e **verificar** campo a campo.

## Script

[`scripts/search_people.py`](scripts/search_people.py) faz 2–6 de ponta a ponta, com backup/restauro automático (inclusive em caso de erro) e verificação:

```
python docs/api/scripts/search_people.py --ids <id1>,<id2> \
    --gender 1 --age 18-80 --distance 161 [--location-id <id_da_cidade>] \
    --download /tmp/found
```

Lê o backup ao vivo (nada de valor de conta hardcoded), aplica só os overrides passados, varre encounters+nearby, baixa as fotos reais dos que achar, e restaura no fim.

## Resultado observado

Alvo em cidade vizinha, `gender:1`: apareceu **no 1º lote do encounters** após ampliar raio para 161 km e trocar `gender` para 1. Foto baixada = **real** (resíduo 4px ≈ 58, vs ~0.8 da versão do liked-you). SearchSettings restauradas e conferidas idênticas (`gender:[2]`, raio 17, idade 18–40).

## Limitações / ressalvas

- **Teto real: a janela servível de uma conta grátis é minúscula (~19 perfis) e NÃO é expansível por filtro.** Medido: `encounters` esgota em ~14 perfis ("no more" = cota diária do grátis) e `people-nearby` (folder 10) **ignora o `location_id` da busca** — usa a **geolocalização real do dispositivo**, devolvendo ~15 perfis fisicamente perto. Resultado: mudar `location_id`/raio **não traz gente nova** (confirmado: busca centrada em Maricá e no Rio devolveram os mesmos 19 ids). Então **não dá para "mirar" um alvo específico**; você só o pega se ele estiver na janela atual, que rotaciona devagar.
- **Overlap é sorte da rotação, não determinístico.** Evidência dos 4 likers testados: **1 foi achado** (estava na janela → foto real baixada); os outros **não apareceram**, inclusive um **na mesma cidade e dentro de todos os filtros** — simplesmente não estavam na janela servível no momento. Ter pouca ou muita info do alvo é irrelevante; o que decide é o Badoo estar te servindo aquela pessoa.
- **Em resumo:** a técnica **comprova que a foto do liked-you é desembaçável** (a mesma pessoa vem nítida no feed), mas **não é um localizador confiável** — serve quando o liker calha de estar na sua janela de descoberta. Reabastece com o tempo (dias), então reexecutar periodicamente aumenta a cobertura ao longo do tempo.
- **Write reversível na própria conta:** altera suas SearchSettings. O script restaura e verifica, mas é a sua conta — rode ciente disso. Não vota, não abre chat, não registra visita.
- **Anti-bot:** respeite o intervalo entre chamadas (ver [`anti-bot.md`](anti-bot.md)); o script usa `--delay` (padrão 3.8 s).
- **Idade/nome exatos** continuam não saindo direto da folder 6; o perfil do feed pode trazer mais (ex. idade via `dob` quando preenchido).

## Enquadramento

Isto demonstra uma **falha de enforcement**: a proteção de "quem te curtiu" (nome+foto atrás do paywall "Reveal My Likes") é contornável porque (a) o servidor vaza nome/atributos na própria folder 6 e (b) a censura da foto não acompanha a pessoa para o feed de busca. Não há forja de token nem acesso a endpoint proibido — só leitura de feeds que a conta grátis já vê e reconfiguração das próprias buscas.
