# SERVER_UPDATE_LOCATION

**Status:** inferido estaticamente (bundle JS + schema protobuf). **NÃO executado.**

**Sessão 4: não executado de propósito.** A API só expõe a localização atual como `location_id`/cidade (`current_settings.location_id` e o `city` do perfil), não a latitude e a longitude originais. Enviar uma posição de teste mudaria a distância mostrada aos outros, e não haveria como restaurar exatamente a posição anterior. Só faz sentido testar com coordenadas reais do usuário.

| item | valor |
|---|---|
| URL | `POST https://<host-regional>/mwebapi.phtml?SERVER_UPDATE_LOCATION` |
| `message_type` (request) | **4** |
| campo no `body[0]` | `server_update_location` |
| tipo protobuf do request | `badoo.bma.ServerUpdateLocation` |
| resposta(s) esperada(s) | 387 `CLIENT_ACKNOWLEDGE_COMMAND` |
| seção | Localização |
| onde está no JS | `4169.*.js` / `pages.*.js`, `sendLocationUpdate`: `new Ay(4,{location:[{latitude,longitude}], current_timestamp})` |
| efeito colateral | Altera a localização da conta. Não executado. |

## O que faz

Envia a geolocalização do navegador. Afeta "pessoas por perto" e a distância mostrada aos outros. Há também `SERVER_GET_CITY` (309 → 310) para resolver a cidade a partir de lat/long.

## Exemplo de request (montado a partir do JS/schema, valores fictícios)

```json
{
  "$gpb": "badoo.bma.BadooMessage",
  "body": [
    {
      "message_type": 4,
      "server_update_location": {
        "location": [
          {
            "latitude": 0.0,
            "longitude": 0.0
          }
        ],
        "current_timestamp": 0
      }
    }
  ],
  "message_id": 21,
  "message_type": 4,
  "version": 1,
  "is_background": false
}
```

Monte o corpo, serialize compacto, calcule o `X-Pingback` sobre esse texto (`../scripts/pingback.py`) e envie com `X-Message-type` igual ao `message_type`.

## Schema de `ServerUpdateLocation` (bundle)

| campo | label | tipo | |
|---|---|---|
| `location` | rep | message `GeoLocation` |
| `cell_id` | rep | message `CellID` |
| `android_wifis` | rep | message `AndroidWifi` |
| `current_timestamp` | opt | int64 |
| `bluetooth_info` | rep | message `BluetoothInfo` |
| `is_live` | opt | bool |
| `context` | opt | enum `ClientSource` |
| `screen_context` | opt | message `ScreenContext` |  |
