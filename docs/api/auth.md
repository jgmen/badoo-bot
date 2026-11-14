# Sessão e login

Sessão 4 (2026-11-13). O ciclo de vida do cookie foi **observado**. O fluxo de login foi **inferido** do JS (`landing-page-story.*.js`, `signup.*.js`, `phone-confirmation-story.*.js`, `1379.*.js`, `app-init.*.js`), sem fazer login real nem encerrar a sessão atual.

## 1. O cookie `session` (observado)

| atributo | valor |
|---|---|
| domínio | `.badoo.com` (vale para `usc1.badoo.com` e outros hosts regionais) |
| flags | `HttpOnly`, `Secure`, `SameSite=Lax` |
| tamanho | 48 caracteres |
| validade | `Max-Age=31536000` (1 ano) |

- **Renovação deslizante:** toda resposta da `mwebapi` traz `Set-Cookie: session=<mesmo valor>; Max-Age=31536000`, com o mesmo valor e a validade renovada. Também vêm `session_cookie_name` e `HDR-X-User-id`. Na prática, a sessão não expira enquanto for usada pelo menos uma vez por ano. Não foi testado se o servidor a invalida por inatividade, troca de IP ou login em outro aparelho.
- **Outros cookies úteis:**
  - `uid`: 65 caracteres, é o id do próprio usuário no formato usado em `from_person_id` das mensagens enviadas. Útil para preencher `from_person_id` em `SERVER_SEND_CHAT_MESSAGE` sem fazer uma chamada antes. A igualdade foi inferida pelo formato e pelo tamanho, não comparada byte a byte.
  - `device_id`: 400 dias.
  - `has_secure_session`.
- **Sessão inválida:** a resposta vem com envelope `124` (`CLIENT_SESSION_FAILED`) e `error_code:"1"`, com a mensagem `"Session not found"` ou `"Authorization required"`. No front, o handler global (`1379.*.js`: `Kj.on(124, …)`) derruba a sessão local e volta para a landing. Para o bot, o envelope `124` em qualquer chamada significa: renovar o cookie e não tentar de novo em loop.

### Extrair o cookie do perfil do projeto

O perfil `.config/chromium` guarda o cookie criptografado no SQLite. O jeito mais simples e robusto é abrir o próprio perfil com o Playwright headless e ler os cookies:

```python
from playwright.async_api import async_playwright
async with async_playwright() as p:
    ctx = await p.chromium.launch_persistent_context(".config/chromium", headless=True)
    cookies = await ctx.cookies("https://usc1.badoo.com")
    await ctx.close()
session = next(c["value"] for c in cookies if c["name"] == "session")
```

- O perfil não pode estar aberto em outro processo ao mesmo tempo, porque o Chromium trava o diretório.
- Guarde o valor fora do repositório, com permissão 600, e nunca o registre em log.

## 2. Login direto pela API (inferido, não executado)

O Badoo web não tem mais o formulário clássico de login com `SERVER_LOGIN_BY_PASSWORD` (15). O comando existe no protocolo, mas nenhum chunk o usa. Entrar ou se cadastrar é um fluxo **conduzido pelo servidor** ("screen stories"): cada resposta diz qual é a próxima tela.

| passo | request | resposta | observações |
|---|---|---|---|
| 1. e-mail | `SERVER_SUBMIT_EMAIL` (694) `{screen_context:{screen_id:"127", flow_id:<FLOW_BADOO_REGISTRATION>}, email_address, subscribe_to_marketing}` | `CLIENT_SCREEN_STORY` (687) | O servidor decide se é login ou cadastro e devolve a próxima tela (senha, PIN, Arkose…) |
| 1'. telefone | `SERVER_SUBMIT_PHONE_NUMBER` (678) `{screen_context:{screen_id:"128", flow_id}, phone_prefix, phone}` | 687, ou `CLIENT_PHONE_PIN_FORM` (679) | Depois, PIN por SMS: `SERVER_CHECK_VERIFICATION_PIN` (968) |
| 2. anti-bot | `SERVER_SEND_ARKOSE_ENCRYPTED_DATA` (1029) `{…, auth_method, screen_context}` | `CLIENT_SEND_ARKOSE_ENCRYPTED_DATA` (1030) `{skip_arkose, blob}` | Com `skip_arkose:true` o desafio é pulado. Se não, o front abre o **Arkose Labs (FunCaptcha)** com o `blob` |
| 3. token Arkose | `SERVER_SEND_ARKOSE_TOKEN` (1014) `{token, auth_method, screen_context, error_type?, error_info?}` | `CLIENT_SEND_ARKOSE_TOKEN` (1015) `{success, error_message}` | O token é gerado pelo widget da Arkose no navegador |
| 4. próximas telas | `SERVER_SCREEN_STORY_FLOW_ACTION` (723) | 687 | Senha, nome, idade, fotos… conforme o fluxo |
| alternativa | `SERVER_PASSKEY_AUTHORIZATION_START` (984) → 985 (challenge) → `SERVER_PASSKEY_AUTHORIZATION_CREDENTIAL` (986) | `CLIENT_LOGIN_SUCCESS` (17) (inf) | WebAuthn: exige o autenticador do dispositivo |
| fim | — | `CLIENT_LOGIN_SUCCESS` (17) + `Set-Cookie: session=…` | A partir daqui, igual à sessão observada |

Erros durante o fluxo vêm como `CLIENT_SERVER_ERROR` (1):
- `type 10002`: erro de formulário, mostrado no campo.
- `type 15`: o front repassa ao handler global, que abre o **captcha**.

**Conclusão prática:** fazer login 100% fora do navegador exige resolver o desafio Arkose (FunCaptcha) sempre que o servidor não mandar `skip_arkose:true`. Por isso, a estratégia recomendada para o bot é:
1. Fazer login **uma vez** no Chromium do projeto (`.config/chromium`), manualmente.
2. Extrair o cookie `session` (seção 1) e usá-lo nas chamadas HTTP.
3. Ao receber o envelope `124`, avisar o operador para logar de novo no navegador, sem tentar automatizar o login.

Também existem `SERVER_UPDATE_SESSION` (199), que o comet chama ao reconectar com `background_session:false`, `SERVER_SIGNOUT` (44) e `SERVER_DEACTIVATE_OTHER_SESSIONS` (497). Nenhum deles foi executado.
