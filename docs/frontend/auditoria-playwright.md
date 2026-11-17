# Revisão comparativa com Playwright — 17/11/2026

A revisão comparou o Badoo oficial autenticado e o frontend local em contextos separados de Chromium. As cinco abas principais e os filtros foram capturados em 390 px e 1440 px; o Agente foi inspecionado nas seis seções. O resultado preserva os pedidos recentes: entrada direta na conexão, perfil detalhado compartilhado entre abas, fotos sem blur adicional e botões de votação com texto.

As capturas autenticadas ficam em `screenshots/audit-2026-11-17/`, ignoradas pelo Git. O [manifesto de evidências](evidence/auditoria-playwright.json) registra 51 imagens, seus hashes e as verificações de layout sem nomes, mensagens ou credenciais.

## Comparação e alterações

| Área | Observação e ajuste | Referências locais |
| --- | --- | --- |
| Por perto | O aviso acima da grade criava uma faixa extra em relação ao original. Foi movido ao fim da lista. O filtro voltou à extremidade direita, preservando atualizar. | [Antes local](screenshots/audit-2026-11-17/before-local-nearby-390.png), [depois local](screenshots/audit-2026-11-17/after-local-nearby-390.png) |
| Encontros | Mantidos o card compartilhado e os controles solicitados, em vez de retornar ao layout original com ações sobre a foto. As informações reconhecidas agora usam badges com ícones; a identidade evita repetir cidade e distância iguais. | [Original](screenshots/audit-2026-11-17/before-official-encounters-390.png), [local](screenshots/audit-2026-11-17/after-local-encounters-390.png) |
| Curtidas | Ajustada a proporção da foto para uma grade mais compacta, preservando nome/idade/cidade abaixo e a versão nítida já disponível. Não foram adicionadas ações sem suporte nem desfoque artificial. | [Original](screenshots/audit-2026-11-17/before-official-likes-390.png), [local](screenshots/audit-2026-11-17/after-local-likes-390.png) |
| Conversas | Nome da aba alinhado com o original; removido o aviso técnico do topo. Lista com título, contagem dos resultados carregados, separadores discretos e espaçamento mais próximo da referência. Busca e rascunhos preservados. | [Original](screenshots/audit-2026-11-17/before-official-connections-390.png), [antes local](screenshots/audit-2026-11-17/before-local-connections-390.png), [depois](screenshots/audit-2026-11-17/after-local-connections-390.png) |
| Perfil | Mantida a apresentação dos dados reais, galeria e recursos extras. Removida a repetição de localização. As ofertas e configurações sem implementação local não foram simuladas. | [Original](screenshots/audit-2026-11-17/before-official-profile-390.png), [local](screenshots/audit-2026-11-17/after-local-profile-390.png) |
| Filtros | Localização passou para a lista principal. Nos subpainéis, voltar/fechar ficam acima do título, aproximando a hierarquia do original. Distância, intenção e restauração continuam disponíveis. | [Original idade](screenshots/audit-2026-11-17/before-official-age-390.png), [antes local](screenshots/audit-2026-11-17/before-local-age-390.png), [depois](screenshots/audit-2026-11-17/after-local-age-390.png) |
| Agente | Seis abas com alvos de toque maiores e rolagem horizontal. Campos ChatGPT empilhados, sem rótulos misturados aos selects. Histórico de versões se adapta a telas estreitas. | [Revisão](screenshots/audit-2026-11-17/after-local-agent-revisão-390.png), [Modelo](screenshots/audit-2026-11-17/after-local-agent-modelo-390.png), [Regerar](screenshots/audit-2026-11-17/after-local-agent-regerar-390.png), [Prompts](screenshots/audit-2026-11-17/after-local-agent-prompts-390.png), [Pessoas](screenshots/audit-2026-11-17/after-local-agent-pessoas-390.png) |

## Bugs de interação corrigidos

1. Galeria aberta sobre perfil: apenas o modal superior recebe Escape e Tab. Fechar a galeria preserva o perfil e restaura o foco à foto.
2. Fundo de modal: os controles atrás ficam inertes. O bloqueio é contado por camada e removido ao fechar, inclusive com múltiplos modais.
3. Filtros: Shift+Tab partindo do título permanece no painel, sem escapar para a página.
4. Badges do Agente e de Rascunhos: os nomes acessíveis das abas permanecem estáveis; a quantidade é anunciada como descrição.
5. Regerar: falha em carregar configurações deixa de produzir spinner permanente e oferece tentativa novamente.
6. Limpar histórico: erros são apresentados, o histórico é preservado quando a exclusão falha e o botão bloqueia repetição durante a operação.
7. Composição de texto: Enter durante IME não envia a mensagem antes da confirmação do texto.
8. Aba Modelo: selects têm nomes acessíveis explícitos, e cada rótulo/ajuda fica em sua própria linha nos dois provedores.
9. Título da aba do navegador: acompanha a tela atual, incluindo conexão.

## Validação

- Build de produção TypeScript/Vite.
- Nove testes de cache e continuidade.
- `frontend/tests/connected_smoke.py`: autenticação, sessão lembrada, logout, cache, galerias, mensagens, paginação, voto, filtros, payloads e limpeza de credenciais/dados.
- `frontend/tests/smoke.py`: entrada direta, chave inválida, API indisponível e responsividade.
- `frontend/tests/review_smoke.py`: regressões dos modais, teclado/IME, navegação com badge, seis seções do Agente, dois provedores, campos ChatGPT em 320/390/1440 px e recuperação de erros.
- Conferência visual autenticada das telas principais em 390/1440 px e navegação local sem overflow em 320/390/768/1440 px. As dez medições das abas principais não registraram overflow horizontal.

Na conta real foram usados navegação e abertura de painéis. Não foram acionados votos, envio de mensagens, aplicação de filtros ou limpeza de histórico. Os testes dessas ações utilizaram transporte fictício.

## Cobertura e limites da referência

A evidência passiva REA do alvo oficial é `ev_8540bc92e3e21ad151ffd95c1cf1d003ec7640f74c74d38ea7d71348d33f6982`. Ela observou DOM e acessibilidade no momento da conexão; os cliques e as capturas foram realizados pelo Playwright.

Por perto alternou entre carregamento e conteúdo no original. As capturas dedicadas que mostram o spinner estão identificadas no manifesto e não foram usadas como referência da grade pronta. A grade carregada aparece no fundo da captura de idade; para sua geometria, também foi usada a coleta anterior em [pesquisa-visual.md](pesquisa-visual.md).

O local mantém seis abas para incluir Agente, busca de conversas, cota, navegação sem voto e ferramentas da conta. A experiência original de planos, pagamentos, edição de perfil e atalhos sem contrato local não foi copiada como interface sem funcionamento. O perfil e os botões de Encontros mantêm as escolhas pedidas após a primeira pesquisa.
