# Análise do projeto e referência visual

> Registro histórico. Em 17/11/2026, o modo de demonstração foi removido. O aplicativo atual abre diretamente na conexão e usa apenas a conta conectada; veja `README.md`.

Inspeção realizada em 13/11/2026. Este documento registra estrutura e comportamento; não contém dados da sessão ou de usuários reais.

## Integração posterior com backend

Foi adicionado um backend FastAPI em `backend/badoo_api/` e um modo conectado em `frontend/src/connected/`, preservando a demonstração original em `DemoApp.tsx`. A integração consulta perfil próprio, conexões, pessoas por perto e encontros por HTTP; a chave da API e os dados reais ficam em memória. A configuração da sessão permanece no servidor. A documentação executável está em `/api/docs`. Veja [backend/README.md](../backend/README.md) para execução, escopo e validação. As decisões da réplica descritas abaixo se referem ao modo de demonstração.

## Estrutura encontrada

Registro histórico da inspeção: o protótipo Python em `src/` e sua infraestrutura Docker/Redis foram retirados posteriormente. A pesquisa em `docs/api/` e a aplicação em `frontend/` foram preservadas. As referências ao protótipo abaixo descrevem o estado anterior à remoção.

| Parte | Responsabilidade atual |
| --- | --- |
| `src/main.py` | Abre uma página com Playwright, observa uma chamada `SERVER_GET_USER_LIST`, captura headers/body e guarda a assinatura no Redis. |
| `src/core/services/browser/browser_manager.py` | Contexto persistente e singleton do Chromium, usando `.config/chromium`. |
| `src/core/services/cache/cache_manager.py` | Cache Redis com TTL e serialização via `pickle`. |
| `docs/api/` | Pesquisa do envelope da API, comandos, enums, projeções protobuf e geração de `x-pingback`. |
| `pyproject.toml` | Projeto Python; Playwright faz parte das dependências de desenvolvimento. |
| `frontend/` | Nova aplicação React independente, sem necessidade de Redis ou da API Badoo. |

O projeto não tinha frontend nem servidor HTTP para consumo por uma interface React. A assinatura capturada pelo Python não constitui um backend de aplicação. Uma integração futura precisaria de uma camada de servidor com autenticação e contratos próprios; cookies e assinaturas não devem ser transferidos ao código do navegador.

O perfil fixo do `BrowserManager` não suporta dois processos Chromium simultâneos no mesmo diretório. Para esta inspeção, foi criada uma cópia temporária exclusiva do perfil, usando backup SQLite dos cookies, uma porta CDP automática e conexão em loopback. O perfil original e os navegadores de outros agentes não foram encerrados nem alterados por este trabalho.

Os headers armazenados pelo script Python podem conter autenticação; `src/main.py` imprime a assinatura capturada ou recuperada do cache. Esse comportamento existente merece revisão antes de expor logs ou criar um servidor. A serialização `pickle` pressupõe que os dados no Redis sejam confiáveis.

As regras de exclusão estavam no arquivo `gitignore`, sem o ponto inicial, e não eram aplicadas pelo Git. Foi criado `.gitignore`, com exclusão dos perfis Chromium, dependências, builds e dumps Redis. A regra de dados foi limitada a `/data/`, permitindo versionar os personagens fictícios em `frontend/src/data/`.

## Interface observada

A conta abriu a versão web móvel em inglês, com prefixo `/en-us`, inclusive numa janela larga. Não foi observada uma navegação lateral de desktop.

| Elemento | Observação |
| --- | --- |
| Estrutura | Coluna branca central com largura máxima de 640 px e fundo externo `rgb(233,216,255)` (`#e9d8ff`). |
| Navegação | Cinco botões fixos na base: Nearby, Encounters, Likes, Chats e Profile. Ícones pretos/cinza e ponto de notificação vermelho. |
| Cabeçalho | Aproximadamente 50 px; título forte e controles compactos de filtros ou configurações. |
| Encontros | Foto grande com cantos arredondados, nome/idade/verificação sobre a imagem, selo de recém-chegado, informações em sequência vertical e três ações circulares brancas sobrepostas na base. |
| Conversas | Novos matches em avatares circulares, filtro de ordenação e lista de conversas com avatar, nome, prévia e estado de atividade. |
| Curtidas | Na conta consultada, um modal de estado vazio convidava a obter mais curtidas ou continuar nos Encontros. |
| Perfil próprio | Rota `/own-profile`; avatar e resumo horizontais, edição e configurações no topo, sugestão de completar o perfil, abas Plans/Safety, resumo de atividade/créditos e carrossel de planos. O cartão Extra tem fundo bordô e comparação de recursos. |
| Por perto | Cabeçalho, filtros e navegação carregaram; a área principal permaneceu em carregamento nas observações. A grade preenchida não pôde ser validada visualmente. |
| Tipografia | A página declarou Beausite Classic; a réplica usa fontes do sistema como substituição. |

A primeira leitura de estrutura foi feita pelo REA após autorização explícita do usuário. A navegação por cenários do REA apresentou falha de execução; as observações seguintes foram feitas localmente com Playwright na instância isolada. Foram usados somente navegação, leitura de layout e fechamento de um pedido de avaliação, sem envio de avaliação, mensagens, votos, compras ou mudanças nas configurações reais.

## Decisões da réplica

A implementação usa React, TypeScript e Vite e mantém o painel de 640 px no desktop; em telas menores ocupa toda a largura. O texto foi adaptado para português. As páginas e os estados funcionam com personagens fictícios, imagens de banco de imagens e armazenamento local.

A grade de Por perto, filtros detalhados, conversa aberta, aba Segurança e telas de edição/configurações são implementações demonstrativas consistentes com o restante da interface. Não se afirma equivalência visual integral de estados que não foram observados. A área de Curtidas inclui estados ilustrativos preenchidos para permitir testar a navegação.

Preços, dados da conta, nomes, mensagens, fotografias de usuários e credenciais da sessão não foram copiados. Os planos são prévias informativas sem contratação. Os enquadramentos da galeria reutilizam a foto de banco de imagens do personagem.

O frontend não importa código Python nem acessa a API real. As ações de passar/curtir/crush, os matches e as mensagens afetam apenas a demonstração. A opção “Restaurar demonstração” limpa seu estado local.

## Verificações

- Build de produção com verificação TypeScript.
- Playwright: match simulado, envio e persistência de mensagem após recarregar, abertura de conversa, filtros e estado vazio, perfil em modal, edição e configurações persistidas, restauração e desfazer.
- Larguras de 320, 390, 768 e 1440 px: ausência de rolagem horizontal e navegação dentro da tela.
- Monitoramento de erros JavaScript e requisições externas durante o uso da réplica.
- Inspeção de screenshots locais em desktop e celular.
