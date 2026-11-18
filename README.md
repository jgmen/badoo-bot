# Badoo Bot

Interface local para usar sua conta do Badoo, com frontend React, backend FastAPI e um agente opcional para gerar rascunhos de conversa. Pela interface você pode ver perfis, curtir ou passar, conversar, aplicar filtros e revisar respostas do agente.

## 1. Prepare o ambiente

Você precisa de:

- Python 3.11;
- Node.js 22 com npm;
- Make;
- Google Chrome ou Chromium instalado e um ambiente gráfico para fazer login.

Execute os comandos abaixo na raiz do projeto:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
npm --prefix frontend ci
```

O Playwright é necessário para importar a sessão; seu Chromium também é usado nos testes. O login abre o Chrome/Chromium instalado no sistema.

## 2. Conecte sua conta

Na primeira configuração, crie o arquivo de variáveis de ambiente:

```bash
cp .env.example .env
make connect
```

Se já tiver um `.env`, mantenha o arquivo existente e execute apenas `make connect`.

1. Faça login na sua conta na janela do navegador que abrir.
2. Conclua as confirmações solicitadas e espere entrar no Badoo.
3. **Feche todas as janelas desse perfil do navegador** para o comando continuar.
4. Aguarde a confirmação no terminal: o script importa e valida a sessão e salva as credenciais no `.env`.

O comando gera `APP_ACCESS_TOKEN` na primeira conexão. Essa é a chave que você vai informar na interface; abra o `.env` no editor para consultá-la. O cookie `BADOO_SESSION` fica somente no servidor.

O login usa um perfil separado em `.config/badoo_bot/manual-chromium/`. O `.env` e os dados desse perfil ficam fora do Git. Não compartilhe esses arquivos nem suas credenciais.

## 3. Inicie o aplicativo

Abra dois terminais na raiz do projeto e mantenha os comandos rodando:

```bash
# Terminal 1: backend
make api
```

```bash
# Terminal 2: interface
make run
```

Os comandos Make usam `.venv` automaticamente quando ela existe.

Abra **http://127.0.0.1:5173**, informe o valor de `APP_ACCESS_TOKEN` e conecte a conta. A interface abre no formulário de conexão e precisa do backend para carregar os dados.

Com **Lembrar neste navegador**, a conexão fica salva em um cookie HttpOnly por até 30 dias, sem gravar a chave no armazenamento do navegador. **Desconectar** remove esse acesso no navegador.

## 4. Use a interface

- **Encontros:** veja perfis, curta, passe ou navegue sem votar.
- **Por perto:** explore pessoas e ajuste os filtros de busca.
- **Conversas:** abra uma conexão para ler o histórico e enviar mensagens.
- **Curtidas e favoritos:** consulte as listas disponíveis na conta.
- **Agente:** configure modelos e prompts e revise os rascunhos, se ativar o processo opcional abaixo.

As ações são feitas na conta real: mensagens e curtidas chegam às outras pessoas. A disponibilidade de alguns recursos depende da conta e das respostas do Badoo.

Para encerrar, pressione `Ctrl+C` nos terminais. Nas próximas vezes, basta executar `make api` e `make run` e abrir a interface. Se a sessão expirar, execute `make connect` novamente e reinicie o backend.

## 5. Ative o agente de conversa (opcional)

Para gerar rascunhos, instale Redis ou Valkey no sistema e as dependências extras:

```bash
python -m pip install -r requirements-agent.txt
```

No `.env`, configure:

```dotenv
WATCHER_ENABLED=1
REDIS_URL=redis://127.0.0.1:6379/0
```

Prepare também o arquivo privado `.config/badoo_bot/prompts.json`, conforme a seção [Prompts do agente](agent/README.md#prompts-arquivo-privado). Os textos não são distribuídos no repositório; sem esse arquivo completo, o agente não consegue gerar respostas.

Escolha e configure um provedor na aba **Agente → Modelo**: Ollama local com um modelo instalado, ou ChatGPT pelo fluxo de login descrito no [guia do agente](agent/README.md). O Ollama usa, por padrão, `http://127.0.0.1:11434` e o modelo definido em `AGENT_MODEL` no `.env`.

Mantenha estes processos em terminais separados, além de `make run`:

```bash
# Terminal 1: fila
make redis
```

```bash
# Terminal 2: backend (reinicie para ler as alterações no .env)
make api
```

```bash
# Terminal 3: agente
make agent
```

Em **Agente → Rascunhos**, aprove, edite ou rejeite as respostas. No modo padrão de aprovação, a mensagem só é enviada após sua decisão. Também é possível revisar pelo terminal com `make review`.

Para buscar matches sem conversa e conversas que aguardam resposta, use o botão de varredura na aba Rascunhos ou execute `make sweep`. Veja as opções de revisão automática, modelos, prompts e regeração no [guia completo](agent/README.md).

## Problemas comuns

| Problema | O que conferir |
| --- | --- |
| A interface não consegue conectar | Mantenha `make api` rodando e use a chave `APP_ACCESS_TOKEN` do mesmo `.env`. |
| `make connect` continua esperando | Feche todas as janelas do perfil aberto pelo comando após concluir o login. |
| O cookie não pode ser importado | Confira se o chaveiro do sistema está desbloqueado. Veja o [guia do backend](backend/README.md). |
| A sessão expirou | Execute `make connect` e reinicie `make api`. |
| O Badoo pediu captcha ou verificação | Conclua a verificação no navegador e renove a conexão antes de reiniciar o backend. |
| O agente aparece parado | Confira `make redis`, `make agent`, o provedor escolhido e o arquivo de prompts. |

## Outros comandos e documentação

Para gerar o frontend e servi-lo junto com a API em **http://127.0.0.1:8000**, use `make serve` no lugar de `make api` e `make run`.

```bash
make build            # verifica TypeScript e gera o frontend
make test             # testes Python com transporte Badoo fictício
make test-connected   # build e integração com servidor temporário e dados fictícios
make test-ui          # smoke da interface; exige make run em outro terminal
```

A documentação executável da API fica em **http://127.0.0.1:8000/api/docs**, com usuário `operator` e senha igual a `APP_ACCESS_TOKEN`.

- [Backend: configuração e limites da integração](backend/README.md)
- [Frontend: funcionalidades e validação](frontend/README.md)
- [Agente: configuração e operação](agent/README.md)
- [Pesquisa do protocolo Badoo](docs/api/README.md)

O servidor foi preparado para uso local de um operador. Mantenha apenas um processo/worker do backend.
