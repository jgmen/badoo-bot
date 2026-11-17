# Agente de conversa

Processo separado do backend. Ele consome a fila do watcher, uma conversa por vez, e escreve um **rascunho** de resposta com o modelo local do Ollama. A mensagem só é enviada depois que você aprova ou edita o rascunho. O agente nunca fala com o Badoo direto: toda chamada passa pela API local, com o mesmo controle de ritmo.

```bash
pip install -r requirements-agent.txt
make redis                 # terminal 1
make api                   # terminal 2 (.env com WATCHER_ENABLED=1 e REDIS_URL)
make agent                 # terminal 3
make review                # quando houver rascunhos
make requeue               # devolve à fila os rascunhos não enviados (FRESH=1 refaz análises); para comparar modelos sem risco, use a aba Regerar
```

## Pelo frontend (aba Agente)

Tudo que fica no Redis é editado pela interface, e o agente aplica no próximo job, sem reiniciar.

- **Rascunhos:** aprovar, editar ou rejeitar, com as mensagens recebidas, a descrição das fotos, a estratégia e o motivo do ⚠. O rascunho pendente também aparece dentro da conversa, acima do campo de mensagem, e a conexão ganha a marca "rascunho".
- **Revisão:**
  - *Aprovação no frontend* (padrão): nada sai sem você.
  - *Automático*: o agente envia sozinho depois de uma espera aleatória (padrão 20–90 s), com um limite por hora (padrão 15). Rascunhos com ⚠ e os que passam do limite continuam esperando aprovação. No automático, o agente fica parado durante a espera, então as conversas são respondidas uma de cada vez.
- **Modelo:** escolhe o provedor.
  - *Ollama (local)*: mostra os modelos instalados, com as marcas de visão e ferramentas, e separa o modelo da conversa do modelo de visão.
  - *ChatGPT (login no navegador)*: usa o plano da sua conta do ChatGPT. Veja abaixo.

## Provedor ChatGPT (login no navegador)

Usa o [Codex CLI](https://github.com/openai/codex) oficial da OpenAI, que aceita "Sign in with ChatGPT": o login acontece no navegador, pela OpenAI, e as respostas consomem o limite do seu plano. O projeto não lê nem guarda tokens; quem fala com a OpenAI é o `codex app-server`.

1. Instale o Codex CLI (`npm i -g @openai/codex`). Sem ele o provedor aparece como indisponível.
2. Na aba **Agente → Modelo**, escolha "ChatGPT (login no navegador)" e clique em **Entrar com o ChatGPT**. A página de login da OpenAI abre numa nova aba; a interface acompanha até concluir (expira em 10 min). O Codex escuta o retorno do OAuth na máquina do backend, então abra a interface no mesmo computador.
3. Escolha o **modelo da conversa**, o **nível de raciocínio** e o **modelo de visão**. A lista vem do `model/list` do Codex: são os modelos que o seu plano libera, com os níveis de raciocínio que cada um aceita e se aceita imagens. "Padrão" deixa a escolha para o plano/modelo.
4. Salve. O agente troca de provedor no próximo job (Ollama e ChatGPT guardam modelo/raciocínio separados).

Detalhes:

- **Login separado do seu Codex.** O agente usa `CODEX_HOME=.config/codex-agent` (troque com `AGENT_CODEX_HOME`), fora do Git e com permissão 700. Entrar ou sair por aqui não mexe no Codex do seu terminal, e o agente não carrega seus MCPs, plugins ou configurações.
- **Sem ferramentas do Codex.** Cada chamada é uma conversa efêmera de um turno, com sandbox somente leitura, aprovações negadas e diretório de trabalho temporário vazio. O Codex não executa comandos nem lê arquivos do projeto.
- **Análises e fotos** usam `outputSchema` (structured output); as fotos vão como imagens locais temporárias, apagadas ao fim do turno.
- **Ferramentas do rascunho** (hora, localização, perfis, ver foto): o protocolo estável do app-server não aceita funções do cliente, então o laço é feito por JSON: a cada rodada o modelo responde `{"acao": "ferramenta" | "responder", ...}`, o agente executa a ferramenta localmente e devolve o resultado.
- **Sair** remove o login do agente e volta o provedor para o Ollama.
- **Regerar:** gera de novo, com o provedor/modelo/raciocínio atuais, para comparar modelos e prompts. Escolha uma pessoa, várias ou todas e peça uma prévia; marque "refazer a análise e a persona do zero" para não reaproveitar o cache da pessoa (sem isso, só o que mudou de modelo ou prompt é refeito). A prévia roda o mesmo caminho do agente (contexto → análise/persona → fotos → rascunho) sobre as mensagens do último rascunho da pessoa, mas **nunca** vira rascunho pendente nem é enviada, nem no modo automático, e funciona até em conversas já respondidas. Cada pessoa guarda as últimas 30 versões (rascunhos normais e prévias), com provedor, modelo, raciocínio, tempo de geração, texto e a estratégia usada; "ver versões" mostra tudo lado a lado. A fila tem até 50 prévias e é consumida pelo `make agent`, uma por vez, antes dos jobs normais. Cada prévia consome o modelo (no ChatGPT, o limite do plano).
- **Prompts:** edita e restaura os 6 prompts de [prompts.py](prompts.py). A chave do cache inclui o prompt e o modelo, então editar uma análise ou a estratégia (ou trocar o modelo) refaz só o que depende dela, na próxima mensagem de cada pessoa. Editar as regras da resposta não refaz análise nenhuma.
- **Pessoas:** lista quem já foi analisado, com a estratégia e a leitura do perfil. "Apagar análise" remove todas as versões, e o agente refaz tudo na próxima mensagem da pessoa.

## Fluxo (LangGraph)

```
claim ─► load_context ─► build_persona ─► describe_images ─► write_draft ─► publish ─► review ─► deliver
          /me (cache 1h)   dono + match     fotos recebidas    qwen + tools   Redis     interrupt  envio ou descarte
          /profile         (cache Redis)    (cache por msg)
          /messages
```

- **load_context:** carrega o seu perfil, o da pessoa e as 30 últimas mensagens.
- **build_persona:** o `qwen3.5:9b` analisa os textos, as informações (signo, hábitos...), os interesses e até 4 fotos de cada perfil. Depois monta a persona específica para essa pessoa. A personalidade é **a sua**: o modelo ajusta tom, ritmo e assuntos ao match, mas só usa fatos e gostos que estão no seu perfil. Quando a pessoa gosta de algo que você não menciona, a abordagem é perguntar, não fingir que também gosta. Cada análise fica em cache por até 30 dias e é refeita quando o perfil ou a versão da análise muda. A estratégia usa só o perfil e é provisória; a conversa atual prevalece.
- **describe_images:** fotos que a pessoa manda na conversa são descritas pelo modelo de visão e entram no contexto como `[foto enviada: ...]`.
- **write_draft:** tem as ferramentas `hora_atual`, `localizacao`, `perfil_da_pessoa`, `meu_perfil` e `ver_foto_da_pessoa(n)`. O prompt separa intenção declarada, tom atual e reciprocidade: acompanha duplo sentido correspondido sem voltar a uma tag aleatória, mas não interpreta flerte como prova de intenção casual. Se a intenção estiver indefinida e for necessária para avançar, pergunta de forma breve. Limites e recusas prevalecem. O objetivo é entender o que a pessoa busca, sem impor casual ou sério ou inventar intenções suas.
- **Sinalização:** o rascunho sai marcado **⚠ precisa de você** quando perguntam algo sobre você que não está no perfil, quando perguntam se é bot/IA, quando há troca de contato ou endereço, quando envolve dinheiro, ou quando aparece conteúdo explícito. Duplo sentido e convite simples para encontro não exigem essa marcação. Quando não há nada a responder, sai como **sem resposta**. Todo envio continua dependendo de aprovação.
- **review:** pausa com `interrupt`. O checkpoint em `.config/badoo_bot/agent-checkpoints.sqlite` sobrevive a reinícios.
- **deliver:** aprovar envia o texto, editar envia o seu texto, rejeitar descarta. Se a conversa já tiver uma resposta sua mais nova (pelo celular, por exemplo), o agente não envia.

O job sai da fila (`ack`) quando o rascunho é publicado. Se chegar mensagem nova antes da decisão, um rascunho novo substitui o anterior. Falhas devolvem o job à fila com espera de 60 s, 120 s, e assim por diante; na 3ª tentativa ele é descartado.

## Rotas no backend

| Endpoint | Uso |
| --- | --- |
| `GET /api/v1/drafts` | Rascunhos pendentes, com as mensagens recebidas, a persona e a sinalização |
| `POST /api/v1/drafts/decide` | `person_id`, `draft_id`, `action` (`approve`/`edit`/`reject`) e `text` (para editar) |
| `GET /api/v1/drafts/recent` | Último rascunho de cada pessoa, com o resultado |
| `GET/PUT /api/v1/agent/settings` | Modo de revisão, provedor, modelos e limites do automático |
| `GET /api/v1/agent/models` | Modelos do Ollama (`OLLAMA_HOST`), com visão e ferramentas |
| `GET /api/v1/agent/prompts`, `PUT/DELETE /api/v1/agent/prompts/{key}` | Prompts: ler, editar, restaurar o padrão |
| `GET /api/v1/agent/people`, `GET/DELETE /api/v1/agent/people/{id}` | Pessoas analisadas: lista, detalhe, apagar |

## Desempenho (RTX 4060 8 GB)

O mesmo modelo faz visão e texto, então não há troca de modelo na VRAM. Medido com perfis fictícios: a primeira persona de cada pessoa leva cerca de 1 minuto (análise das fotos dos dois perfis, persona e descrição das imagens). Depois disso, cada rascunho sai em 2 a 5 s. Com `AGENT_THINK_PERSONA=1` a persona ganha raciocínio, mas sobe para uns 5 minutos. As fotos são reduzidas para 768 px antes de ir ao modelo.
