# Agente de conversa

Processo separado do backend. Ele consome a fila do watcher, uma conversa por vez, e escreve um **rascunho** de resposta com o modelo local do Ollama. A mensagem só é enviada depois que você aprova ou edita o rascunho. O agente nunca fala com o Badoo direto: toda chamada passa pela API local, com o mesmo controle de ritmo.

```bash
pip install -r requirements-agent.txt
make redis                 # terminal 1
make api                   # terminal 2 (.env com WATCHER_ENABLED=1 e REDIS_URL)
make agent                 # terminal 3
make review                # quando houver rascunhos
make sweep                 # matches sem conversa + conversas sem resposta viram rascunhos (FRESH=1 refaz análises e julgamentos)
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
- **Regerar:** escolha **o que refazer**:
  - *Só a resposta* (1 chamada): mantém a leitura da conversa, a análise e a estratégia;
  - *Ler a conversa de novo*: relê clima, fase e intenção do zero (pode mudar o modo);
  - *Julgar de novo*: novo veredito do juiz (bom depois de mudar "O que eu procuro");
  - *Nova estratégia*: refaz a estratégia;
  - *Analisar o perfil de novo*: revê perfil e fotos e, com isso, juiz e estratégia;
  - *Tudo do zero*: isso tudo e ainda esquece o que ela já contou.

  Escolha também **o destino**: *prévia para comparar* (fica nas versões, nunca vira rascunho nem é enviada, nem no modo automático) ou *novo rascunho para aprovar* (substitui o rascunho pendente e sempre espera aprovação, mesmo no automático). Dá para regerar uma pessoa, várias ou todas; pedidos repetidos para a mesma pessoa se juntam no mais profundo. Em **Versões**, cada versão mostra o que foi refeito, e **Usar no rascunho** põe o texto dela no rascunho pendente, sem enviar. No card do rascunho (aba Rascunhos e dentro da conversa), **Outra resposta** pede um novo rascunho só da resposta, e a seta ao lado tem as opções mais profundas. Usa as mensagens do último rascunho da pessoa; cada pessoa guarda as últimas 30 versões, com provedor, modelo, raciocínio, tempo e estratégia. Cada pedido consome o modelo (no ChatGPT, o limite do plano).
- **Prompts:** edita e restaura os prompts, agrupados em: *Você* (o que eu procuro), *Agentes* (juiz e leitor), *Redator* (regras gerais), *Modos do redator* (um texto por modo) e *Análises*. A chave do cache inclui o prompt e o modelo, então editar uma análise, o juiz ou a estratégia (ou trocar o modelo) refaz só o que depende dela, na próxima mensagem de cada pessoa. Editar as regras gerais ou um modo não refaz análise nenhuma.
- **Pessoas:** lista quem já foi analisado, com a nota do juiz (ordenável), o veredito, o estado da conversa, a estratégia e a leitura do perfil. "Apagar análise" remove todas as versões (análise, juiz, estratégia e estado da conversa), e o agente refaz tudo na próxima mensagem da pessoa.

## Atividade no frontend

A barra do topo mostra, em todas as telas, o que o agente está fazendo: "Respondendo: Ana · 2 na fila", "Prévia: Bia", "Buscando conversas…", "Agente pronto" ou **"Agente parado"** (sem sinal do `make agent` há mais de 90 s). Clicar abre o painel com:

- **Agora:** a tarefa atual (rascunho, prévia ou envio), a etapa do grafo em que está e o tempo de cada uma;
- **Na fila:** conversas (prontas, esperando mais mensagens do debounce, ou em nova tentativa) e prévias pedidas na aba Regerar;
- **Recentes:** as últimas 15 tarefas, com o resultado (rascunho pronto, pede você, prévia pronta, enviada, falhou...) e a duração.

Quando uma tarefa termina, aparece um aviso no alto da tela. O indicador consulta `GET /api/v1/agent/activity` (sem chamar o Badoo) a cada 2,5 s enquanto há trabalho e a cada 10 s quando ocioso, e consulta na hora depois de regerar, varrer ou decidir um rascunho. O agente publica isso no Redis (`badoo:agent:activity`), com o sinal de vida a cada volta do loop e a cada etapa.

## Prompts (arquivo privado)

Os textos dos prompts **não ficam no código**: ficam em `.config/badoo_bot/prompts.json`, fora do Git (ignorado no `.gitignore`) e com permissão 600, porque descrevem você e o que você procura. Para usar outro caminho, defina `AGENT_PROMPTS_FILE`.

- Cada chave é um prompt (`LOOKING_FOR`, `JUDGE_SYSTEM`, `READER_SYSTEM`, `DRAFT_BASE`, `PLAYBOOK_*`, `PERSON_SYSTEM`, `OWNER_SYSTEM`, `PERSONA_SYSTEM`, `IMAGE_SYSTEM`, `PHOTO_SYSTEM`); o valor é um texto ou uma lista de linhas. Chaves que começam com `_` são comentários.
- O arquivo é o **padrão**. As edições da aba Prompts ficam no Redis por cima dele, e "Restaurar padrão" volta ao que está no arquivo.
- O agente relê o arquivo quando ele muda, sem reiniciar. Se o arquivo faltar ou estiver incompleto, o agente não pega jobs (eles continuam na fila) e a aba Prompts mostra o erro.
- Os títulos, os grupos e os schemas ficam em [prompts.py](prompts.py). Os testes usam prompts fictícios em `tests/fixtures/prompts.json`.
- Faça backup desse arquivo junto com o `.env`: num clone novo, ele precisa ser recriado.

## Fluxo (LangGraph)

```
claim ─► load_context ─► build_persona ──────► describe_images ─► read_conversation ─► write_draft ─► publish ─► review ─► deliver
          /me (cache 1h)   dono + match         fotos recebidas    LEITOR + roteador     REDATOR        Redis     interrupt  envio ou descarte
          /profile         JUIZ + estratégia    (cache por msg)    (a cada job)          base + modo
          /messages        (cache Redis)
```

- **load_context:** carrega o seu perfil, o da pessoa e as 30 últimas mensagens.
- **build_persona:** analisa os textos, as informações (signo, hábitos...), os interesses e até 4 fotos de cada perfil; o juiz julga o match; e a estratégia define como você conversa com essa pessoa. A personalidade é **a sua**: o modelo ajusta tom, ritmo e assuntos ao match, mas só usa fatos e gostos que estão no seu perfil. Cada análise fica em cache por até 30 dias e é refeita quando o perfil, o prompt ou o modelo muda.
- **describe_images:** fotos que a pessoa manda na conversa são descritas pelo modelo de visão e entram no contexto como `[foto enviada: ...]`.

### Agentes

| Agente | Quando roda | Prompt (aba Prompts) | Saída |
| --- | --- | --- | --- |
| **Juiz** | 1× por pessoa (cache) | `JUDGE_SYSTEM` + `LOOKING_FOR` | intenção declarada, compatibilidade 0-10, risco de enrolação, se vale investir, melhor abertura |
| **Leitor** | a cada job | `READER_SYSTEM` | clima, reciprocidade, fase, intenção mostrada, pergunta/convite pendente, o que ela já contou, próximo objetivo |
| **Roteador** | a cada job (código, [router.py](router.py)) | — | o modo do redator e o motivo |
| **Redator** | a cada job | `DRAFT_BASE` + `PLAYBOOK_<modo>` | a mensagem, ⚠/sem resposta e o `[POR_QUE: ...]` |

- **O que eu procuro (`LOOKING_FOR`):** o seu objetivo no app, com as suas palavras. O juiz mede a compatibilidade com isto, e o redator não declara outra intenção. Enquanto não estiver preenchido, a compatibilidade fica neutra e o redator não declara intenção nenhuma. Editar refaz só os julgamentos.
- **Juiz:** lê o perfil e a análise do match, sem moralismo, e diz a real. A intenção sai do que a pessoa escreveu (perfil e, depois, conversa); foto e roupa não contam como sinal. A nota vira **prioridade na fila**: entre as conversas prontas, a de maior nota é respondida primeiro (sem nota vale 5). Também ordena a aba Pessoas.
- **Leitor:** recebe o estado anterior da pessoa e a conversa, e devolve o estado novo, guardado no Redis (`badoo:agent:conv:<pessoa>`, 30 dias). Assim os fatos que ela contou não se perdem quando saem das últimas 30 mensagens.
- **Roteador:** regra fixa, nesta ordem de prioridade:
  1. `recuo`: o leitor marcou limite/recusa, ou a fase é "esfriando";
  2. `retomada`: a mensagem mais antiga dela sem resposta tem 24 h ou mais (`RETOMADA_HOURS` em [router.py](router.py));
  3. `abertura`: fase de abertura, ou match sem nenhuma mensagem (aí o leitor nem roda);
  4. `convite`: fase de convite ou logística;
  5. `casual_direto`: intenção casual (dita na conversa ou, sem isso, declarada no perfil) **e** reciprocidade média/alta sem clima frio;
  6. `flerte`: clima flerte/picante com reciprocidade média/alta;
  7. `serio`: intenção séria;
  8. `rapport`: o resto.
- **Redator:** recebe o seu perfil, a estratégia, a análise do match, a leitura do juiz, o estado da conversa, a hora e a localização (já no prompt, sem gastar rodada de ferramenta), as regras gerais e o texto do modo. As ferramentas `perfil_da_pessoa`, `meu_perfil` e `ver_foto_da_pessoa(n)` continuam disponíveis (`hora_atual` e `localizacao` também, por compatibilidade).
- **Sinalização:** o rascunho sai marcado **⚠ precisa de você** quando perguntam algo sobre você que não está no perfil, quando perguntam se é bot/IA, quando há troca de contato ou endereço, quando envolve dinheiro, ou quando aparece conteúdo explícito. Quando não há nada a responder, sai como **sem resposta**. O `[POR_QUE: ...]` aparece no card do rascunho e não é enviado.
- **review:** pausa com `interrupt`. O checkpoint em `.config/badoo_bot/agent-checkpoints.sqlite` sobrevive a reinícios.
- **deliver:** aprovar envia o texto, editar envia o seu texto, rejeitar descarta. Se a conversa já tiver uma resposta sua mais nova (pelo celular, por exemplo), o agente não envia.

Cada etapa (análise, juiz, estratégia, leitor, rascunho, fotos) pode ter provedor, modelo e raciocínio próprios na aba **Modelo**. Por exemplo: o juiz num modelo forte com raciocínio alto (roda uma vez por pessoa) e o leitor num modelo rápido com raciocínio baixo (roda a cada mensagem).

Também é possível controlar essas escolhas em `.config/badoo_bot/models.json`
(ou `AGENT_MODELS_FILE`), sem misturar configuração com os textos dos prompts:

```json
{
  "stages": {
    "draft": {
      "provider": "chatgpt_browser",
      "model": "nome-do-modelo-no-catalogo",
      "effort": "low"
    }
  }
}
```

As etapas válidas são `analysis`, `judge`, `persona`, `reader`, `draft` e `images`.
O arquivo é relido no próximo job. A aba Modelo mostra as escolhas efetivas e,
quando o arquivo existe, grava nele as etapas alteradas ao salvar. Selecionar
“Igual ao padrão” remove a escolha da etapa. A aba atualiza os valores do arquivo
enquanto estiver aberta e sem edições pendentes. Sem o arquivo padrão, as escolhas
da interface ficam no Redis. JSON inválido ou um `AGENT_MODELS_FILE` inexistente
impede pegar jobs até a configuração ser corrigida.

`effort` é o nível de raciocínio aceito pelo modelo, não um limite de tokens do
prompt. Use o catálogo da aba Modelo para conferir nomes, visão e níveis disponíveis
na conta; `model: null` e `effort: null` usam os padrões do provedor. Para Ollama,
omita `effort` ou use `null`. A configuração local usa `gpt-6.1-terra/low`
para análise e leitor, `gpt-6-luna/low` para descrições de imagens,
`gpt-6.2-sol/medium` para juiz e estratégia, e `gpt-6.2-sol/low` para o redator.
É uma base para comparar no laboratório,
sem garantia de economia ou de qualidade até medir gerações reais.

O job sai da fila (`ack`) quando o rascunho é publicado. Se chegar mensagem nova antes da decisão, um rascunho novo substitui o anterior. Falhas devolvem o job à fila com espera de 60 s, 120 s, e assim por diante; na 3ª tentativa ele é descartado.

As prévias do laboratório (Regerar) passam pelo juiz, pelo leitor e pelo roteador, e guardam o modo e o porquê na versão, mas não gravam o estado da conversa nem a prioridade.

## Varredura: matches sem conversa e conversas sem resposta

O watcher só olha o que muda e nunca repete mensagens que já enfileirou. A varredura (botão em **Agente → Rascunhos**, ou `make sweep`) percorre a barra de matches e as conversas, lê o histórico de cada uma e enfileira:

- **abertura:** match sem nenhuma mensagem. O job vai sem mensagens e o agente escreve a primeira, no modo abertura;
- **sem resposta:** a última fala é dela, mesmo que já tenha virado rascunho antes (rejeitado ou ignorado). Se ela espera há 24 h ou mais, o modo é retomada.

Conversas em que a última fala é sua ficam de fora. É uma chamada de histórico por pessoa, no ritmo normal do cliente, e a varredura para se o cliente pausar. Nada é enviado: tudo vira rascunho para aprovar (exceto no modo automático, que segue as regras dele). `make sweep FRESH=1` apaga antes as análises, julgamentos, estratégias e estados de conversa, para refazer tudo com os prompts e modelos atuais. No ChatGPT, cada pessoa nova custa cerca de 5 turnos do plano (análise com fotos, juiz, estratégia, leitor e rascunho).

## Rotas no backend

| Endpoint | Uso |
| --- | --- |
| `GET /api/v1/drafts` | Rascunhos pendentes, com as mensagens recebidas, a persona e a sinalização |
| `POST /api/v1/drafts/decide` | `person_id`, `draft_id`, `action` (`approve`/`edit`/`reject`) e `text` (para editar) |
| `GET /api/v1/drafts/recent` | Último rascunho de cada pessoa, com o resultado |
| `GET/PUT /api/v1/agent/settings` | Modo de revisão, provedor, modelos e limites do automático |
| `GET /api/v1/agent/models` | Modelos do Ollama (`OLLAMA_HOST`), com visão e ferramentas |
| `GET /api/v1/agent/prompts`, `PUT/DELETE /api/v1/agent/prompts/{key}` | Prompts: ler, editar, restaurar o padrão |
| `GET /api/v1/agent/people[?order=score]`, `GET/DELETE /api/v1/agent/people/{id}` | Pessoas analisadas: lista (recentes ou maior nota do juiz), detalhe com juiz e estado da conversa, apagar |
| `POST /api/v1/inbox/sweep` | Varredura (`matches`, `unanswered`, `limit`); o progresso sai em `GET /api/v1/inbox` (`sweep`) |
| `POST /api/v1/inbox/priority` | `person_id`, `score` (0-10): prioridade na fila (o agente grava a nota do juiz) |

## Desempenho (RTX 4060 8 GB)

O mesmo modelo faz visão e texto, então não há troca de modelo na VRAM. Medido com perfis fictícios: a primeira persona de cada pessoa leva cerca de 1 minuto (análise das fotos dos dois perfis, persona e descrição das imagens). Depois disso, cada rascunho sai em 2 a 5 s. Com `AGENT_THINK_PERSONA=1` a persona ganha raciocínio, mas sobe para uns 5 minutos. As fotos são reduzidas para 768 px antes de ir ao modelo.

### Informações autorizadas

Em **Agente → Informações autorizadas**, cadastre até 50 orientações: situação
(incluindo exemplos de perguntas), informação verdadeira, condições, tipo e
necessidade de revisão. Os modelos de formulário começam desativados e exigem
preenchimento: o aplicativo não inventa cidade, chave Pix ou autenticidade de fotos.
O cadastro fica no Redis, protegido pela autenticação de operador da API
(`GET/PUT /api/v1/agent/answers`); não é publicado no Git.

O leitor existente seleciona semanticamente `authorized_topics` entre os IDs
ativos para as mensagens atuais. O redator recebe somente os itens selecionados e
formula uma resposta conjunta com o histórico. Não há outro modelo nem resposta
fixa. Com orientações ativas, “Outra resposta” relê a conversa para evitar seleção
obsoleta. Seleção inválida ou ausente exige revisão; reconhecimento semântico
continua dependendo do modelo, portanto valide com exemplos reais no laboratório.

O tipo **valor exato** usa `{{authorized:ID}}`: o valor fica fora dos prompts de
seleção/redação e é inserido pelo código no texto final. Valores exatos sempre
exigem revisão. **Pedido de foto** e qualquer orientação com fotos marcadas usam
as fotos autorizadas (seção abaixo); com a revisão do item desativada, a foto pode
sair no modo automático. Informações comuns podem seguir o modo automático se a revisão do item estiver
desativada e as demais regras permitirem. Confirmar a autenticidade das fotos não
autoriza negar assistência de IA. As condições são interpretadas pelo modelo;
a revisão é o controle indicado para informações sensíveis ou condições ambíguas.

Rascunhos e versões registram os títulos das orientações selecionadas. Mudanças no
cadastro invalidam entregas pendentes geradas com a versão anterior. Prévias não
enviam mensagens e versões antigas com orientações alteradas não podem ser
aplicadas pelo laboratório. Dados e respostas já compartilhados não são apagados
do histórico ao remover uma orientação. Reinicie backend e worker após atualizar
o código; alterações posteriores no cadastro dispensam reinício.

### Fotos autorizadas

O agente só manda fotos de uma pasta sua: `.config/badoo_bot/photos`
(`PHOTO_LIBRARY_DIR`; fora do Git, permissão 700).

1. Coloque as fotos lá (`.jpg`, `.png` ou `.webp`, até 10 MB).
2. Rode `make photos`. O modelo de visão da etapa **fotos** (aba Modelo) descreve
   cada foto nova ou alterada e grava `photos.json` (id, arquivo, hash, descrição,
   etiquetas, ativada). Descrições e escolhas já salvas ficam; `make photos FORCE=1`
   refaz todas.
3. Em **Informações autorizadas → Fotos autorizadas**, confira a descrição (é só
   ela que o redator vê), corrija se preciso e desative o que não deve sair.
4. Em cada orientação, marque as fotos que ela libera. Num **pedido de foto** sem
   nenhuma marcada, vale qualquer foto ativada.

Quando o leitor seleciona uma orientação com fotos, o redator recebe a lista
(id, descrição, etiquetas e se já foi enviada a essa pessoa) e anexa com
`{{photo:ID}}`, no máximo 2 por resposta. O código valida o id contra a lista
liberada, tira o marcador do texto e guarda as fotos no rascunho. Id inventado ou
fora da lista invalida a resposta. O card do rascunho mostra as fotos; dá para
desmarcar alguma antes de aprovar. Ao entregar, o agente manda o texto e depois
cada foto (`POST /api/v1/messages/photo`), e anota as que já foram para cada
pessoa. Se uma foto falhar, o rascunho fica como enviado com o motivo.

O backend só sobe fotos do catálogo, ativadas e com o arquivo igual ao analisado:
trocar a imagem sem rodar `make photos` bloqueia o envio dela. O envio imita o
chat web: upload multipart no endpoint externo tipo 5 do startup e mensagem tipo
19 com `multimedia.photo.id` (veja `docs/api/commands/SERVER_SEND_CHAT_MESSAGE.md`).
