# Revisão visual — 17/11/2026

Implementação baseada nas capturas e medidas de `../docs/frontend/`. As alterações desta revisão ficam em `frontend/`.

## O que mudou

- Beausite Classic em cinco pesos, com WOFF2 locais e URLs geradas pelo Vite.
- SVGs da coleta em JSX estático para navegação, filtros, informações de perfil, verificação e ações. Os ícones adicionais continuam disponíveis.
- Coluna branca de 640 px, fundo lilás, cabeçalho de 50 px, navegação com pictogramas preenchidos e contraste neutro.
- Por perto com três colunas no desktop e no celular, fotografias 4:5, raio de 16 px, legenda abaixo da imagem e indicador de presença junto ao nome. Distância/cidade/verificação continuam consultáveis no perfil e no tooltip do card.
- Encontros com foto ajustada à área disponível, identidade e menu sobre a foto, ações circulares brancas e detalhes em seções/badges. O menu abre os dados já carregados do perfil.
- Filtros de conta conectada e demonstração organizados por etapas: lista de resumos, seletores de idade/distância, opções em rádio/checkbox e confirmação. Mais opções organiza os grupos pelos mesmos temas da referência.
- Modais inferiores sem desfoque de fundo, CTA preto e dimensões próximas das medidas oficiais.
- Perfil, conversas, placeholders e Agente compartilham superfícies e controles consistentes com o restante da interface.
- Transições curtas de painel/etapa; saída do card após confirmação de voto; atualização de conteúdo em 220 ms. Movimento reduzido desliga as animações. Os tempos são escolhas da implementação: a pesquisa não mediu os tempos do original.

## Recursos preservados

A aba Agente continua com Rascunhos, Revisão, Modelo, Prompts e Pessoas, além de seus controles existentes. Permanecem cota de curtidas, atualização manual, favoritos, galeria, mensagens, busca de conexões, paginação, Anterior e Pular sem votar, cache e restauração de contexto de descoberta.

Nos filtros, Localização e Estou aqui para aparecem como linhas adicionais. Escolher uma cidade mantém o comportamento existente de salvar a localização imediatamente. As demais preferências só são enviadas em Aplicar filtros. Definir retorna à lista sem fazer requisição de escrita. Restaurar mantém o fluxo existente. Limites, bloqueios Premium, tipos multi/range e `can_relax` continuam usando os contratos atuais.

A demonstração mantém edição/configurações locais, filtros de presença e verificação, planos ilustrativos, crush, match e desfazer. O modo conectado mantém apenas suas ações já suportadas; nenhum endpoint foi acrescentado.

## Organização

`src/badoo.css` concentra a camada visual derivada da pesquisa e é importado depois dos estilos existentes. Isso preserva os estilos específicos das funções adicionais sem copiar as folhas globais do serviço oficial. `components/BadooIcons.tsx` e `src/assets/fonts/` são os assets locais da coleta; `components/FilterRow.tsx` compartilha as linhas de filtros. Não há dependência de CDN para ícones ou tipografia.

## Validação

- Build TypeScript/Vite de produção.
- Oito testes de cache/continuidade.
- Regressão em Chromium com transporte fictício: autenticação, sessão lembrada, cache, atualização silenciosa, shimmer/movimento reduzido, galerias, conversa/envio, paginação, votos, filtros por etapas, payload completo e limpeza de dados no logout/expiração.
- Demonstração: match, persistência de mensagem, filtros sem resultados/restauração, perfil, configurações e desfazer. Verificações de fonte carregada, ícones locais, três colunas e legenda abaixo da foto.
- Conferência visual por capturas com dados fictícios e larguras de 320, 390 e 1440 px; a regressão cobre também 768 px. Nenhuma ação de validação foi enviada à conta real.

A variante de referência usa cinco abas. A conta conectada mantém seis para preservar Agente; os botões compartilham o mesmo espaço. Dados e funcionalidades próprios podem alterar a altura de textos e painéis em relação às capturas oficiais.

Curtidas: removido o desfoque CSS adicional. A apresentação usa uma foto nítida do mesmo id quando já está disponível no cache de descoberta/conexões, sem novas consultas nem mudança de filtros. A imagem originalmente enviada pelo servidor pode continuar censurada. Nome e idade ficam na mesma linha, com truncamento do nome, cidade separada e imagem contida pelos cantos do card. Validado com nomes longos em 320/390/640/1440 px e regressão completa do frontend.

Encontros e os perfis abertos a partir das outras abas passaram a usar `connected/ProfileCard.tsx`, compartilhando foto, identidade e detalhes. A foto deixa de ocupar a altura inteira da janela; nome, localização e status ficam na área branca abaixo. Os controles de votação e navegação sem voto ficam em faixa própria, sem cobrir o perfil. Galeria, menu, favoritos e contexto de navegação permanecem nos fluxos existentes.

Ações de Encontros: botões de 54 px com rótulos visíveis, Passar em cinza e Curtir em preto. Anterior e Pular sem votar usam setas laterais com nomes acessíveis e tooltip; a posição na fila fica abaixo. Os mesmos handlers de voto e navegação foram preservados.

Entrada simplificada: o modo de demonstração, seus dados e os filtros demonstrativos foram removidos do código. Sem sessão válida, a aplicação abre diretamente na conexão; com sessão lembrada válida, entra automaticamente. Logout retorna ao formulário vazio. O smoke agora valida esse fluxo e a indisponibilidade da API.

Revisão comparativa posterior: [auditoria com Playwright](../docs/frontend/auditoria-playwright.md). Inclui capturas autenticadas, ajustes de grade/lista/badges/filtros e regressões para modais empilhados, foco, IME, badges de navegação, campos de modelos e falhas do histórico/Regerar. As funções extras e as escolhas recentes de perfil/botões foram preservadas.
