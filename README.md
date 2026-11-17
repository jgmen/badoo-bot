# Badoo Bot

Pesquisa da API web do Badoo, frontend React e backend FastAPI com documentação executável. O protótipo inicial em `src/` foi substituído por uma integração HTTP em [`backend/`](backend/README.md).

## Pesquisa da API

A documentação está em [`docs/api/`](docs/api/README.md), com contratos observados, hipóteses, pendências e scripts de investigação em [`docs/api/scripts/`](docs/api/scripts/).

Os scripts que acessam a conta usam uma sessão autenticada configurada no servidor ou no terminal. Consulte as instruções de [autenticação](docs/api/auth.md) e do [cliente de referência](docs/api/scripts/mwebapi_client.py). Cookies, capturas de tráfego e dados reais não devem ser versionados.

## Interface React

A recriação local da interface do Badoo está em [`frontend/`](frontend/README.md).
Ela inicia com dados fictícios e interações salvas no navegador. “Conectar conta” abre o modo conectado pelo backend: perfil próprio, conexões com chat (leitura e envio), pessoas por perto, encontros com curtir/passar, quem curtiu você e favoritos. Nesse modo, a chave da nossa API não é gravada no navegador: com "Lembrar neste navegador" (padrão), o backend troca a chave por um cookie de sessão HttpOnly de 30 dias, que o JavaScript não lê. "Desconectar" apaga o cookie, e trocar `APP_ACCESS_TOKEN` invalida todos os cookies. Os dados da conta não são gravados no armazenamento do navegador. Veja a [análise do projeto](frontend/ANALYSIS.md).

```bash
npm --prefix frontend ci
make run
```

Abra http://127.0.0.1:5173. `make build` verifica o TypeScript e gera a versão de produção.

## Conectar o backend

Depois de instalar as dependências Python abaixo:

```bash
make connect
make api
```

`make connect` abre o Chrome/Chromium instalado no sistema com um perfil separado. Faça login normalmente e, depois de entrar no Badoo, **feche todas as janelas desse perfil**. O script continua sozinho: importa o cookie a partir de uma cópia temporária que preserva o chaveiro nativo e mantém o perfil original intacto, valida a sessão por HTTP e salva a configuração em `.env` com permissão `600`. A chave `APP_ACCESS_TOKEN` é gerada automaticamente na primeira conexão; configurações e chaves existentes são preservadas. O perfil fica em `.config/badoo_bot/manual-chromium/`, fora do Git. Uma sessão inválida não sobrescreve as credenciais anteriores.

O login ocorre no navegador comum. Esse fluxo substitui o login sob Playwright, que pode ser recusado por provedores como o Google. O navegador pessoal e os perfis antigos do projeto são preservados.

No frontend, clique em “Conectar conta” e informe apenas `APP_ACCESS_TOKEN`, disponível em `.env`. O cookie Badoo fica somente no servidor. Para renovar a sessão, execute `make connect` novamente e reinicie o backend. Se `.venv` existir, os comandos Make a utilizam automaticamente.

Durante o desenvolvimento, Vite encaminha `/api` ao backend em http://127.0.0.1:8000. Para servir o build React e a API juntos, execute `make serve` e abra http://127.0.0.1:8000.

A documentação executável está em http://127.0.0.1:8000/api/docs, protegida com usuário `operator` e senha igual a `APP_ACCESS_TOKEN`. Consulte [o funcionamento e os limites da integração](backend/README.md).

## Ferramentas Python e verificação

Para os scripts e o teste de interface, prepare um ambiente Python 3.11:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
```

`make test` executa os testes do backend com transporte Badoo fictício. `make test-connected` gera o frontend e testa a integração completa com um servidor temporário e dados fictícios, sem acessar o Badoo. Com a interface aberta por `make run` em outro terminal, `make test-ui` verifica a demonstração original.
