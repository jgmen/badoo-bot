# Referência visual para a próxima alteração local

## Base da observação

Interface autenticada em `https://usc1.badoo.com/pt/`, em 17/11/2026. Navegação pelo Chromium com Playwright/CDP e inspeção passiva REA. Viewports CSS solicitadas: 1440 × 1000 e 390 × 844 (o navegador reportou 845 na altura móvel). Os PNGs do host têm escala física diferente; use as medidas dos JSONs para implementar.

O desenho observado mantém uma coluna branca de **640 px** centralizada no fundo **#e9d8ff** em janela larga. Na largura móvel a coluna ocupa os **390 px** disponíveis. Cabeçalho, conteúdo e navegação inferior formam o esqueleto comum. A grade de Por perto mantém **três colunas nas duas larguras observadas**.

A evidência passiva REA de Por perto é `ev_b2efbfe936aa0af218d7424f9e672fd5cf26b3e60f85067945363c823eef84c5`, preservada em [JSON](evidence/rea-por-perto.json), com suas limitações de origem, janela de observação e metadados. As interações foram feitas por Playwright; a inspeção REA não executou cliques.

## Tipografia, cores e medidas

| Elemento | Valor observado | Fonte |
| --- | --- | --- |
| Família | Beausite Classic, seguida de fontes do sistema | `fonts.json`, CSS e estilos computados |
| Pesos declarados | 350, 400, 500, 600 e 700 | `styles-01.css`, WOFF2 extraídos |
| Texto base | 17 px / 24 px, peso 350 | `01-encontros-desktop.json` |
| Título visível da barra | 24 px, peso 700 | `data-qa=csms-navbar-title-text` |
| Nome sobre a foto | 21 px / 25 px, peso 600, branco | `data-qa=profile-info__name` no card da frente |
| Texto e CTA principal | #121212 | Estilos computados |
| Superfície | Branco | Barra, painéis e capturas |
| Fundo externo | #e9d8ff | CSS capturado e capturas |
| Cabeçalho | 50 px de altura | JSONs de Encontros e Por perto |
| Card de Encontros | Máximo 608 px, raio 16 px | `data-qa=first-card` |
| Margem lateral do card | Aproximadamente 16 px | Coluna 640 px, card 608 px |
| Ação circular | Aproximadamente 64 × 64 px, raio 32 px | `.profile-action` |
| Sombra das ações | `0 5px 10px rgba(0,0,0,.1)` | `.profile-action` |
| Painel básico de filtros | Aproximadamente 528 px de largura na janela larga | `02-filtros-encontros.json` |
| Linha de filtro básico | Aproximadamente 56 px, padding 16 px | `.csms-action-row` |
| CTA no painel | Aproximadamente 54 px de altura, raio 27 px | `filters-apply-button` |

O `h1` pai reporta 34 px, mas o texto interno sobrescreve para **24 px**. Copiar apenas a medição do pai produziria um título maior que o observado. Alguns valores fracionários vêm do cálculo/escala do navegador; os tokens foram arredondados.

As fontes estão embutidas como data URI no CSS. Por isso a lista de recursos externos de fontes ficou vazia, embora os pesos 350, 500, 600 e 700 estivessem carregados no `document.fonts`. O peso 400 estava declarado, sem uso carregado naquele instante. Roboto aparece como fallback local; um peso reportou erro. Os cinco WOFF2 de Beausite foram extraídos das declarações reais, sem inferência pelo nome.

## Navegação principal

Cinco abas inferiores: Por perto, Encontros, Curtidas, Conversas e Perfil. Ícones preenchidos, legenda pequena, estado ativo escuro e inativos cinza. Indicadores vermelhos aparecem junto aos ícones de Curtidas e Conversas. A barra tem fundo branco, separação discreta e espaço inferior. Os ícones da navegação usam SVG com `viewBox="0 0 32 32"`; vários ícones de controles usam 24 × 24.

Na barra superior, o título fica à esquerda e o filtro à direita. Por perto também apresenta o indicador de atividade/popularidade. Os nomes e paths SVG estão em [icons-named.json](assets/icons-named.json); a [prancha](assets/icons-contact-sheet.svg) mostra a geometria extraída. O JSON bruto inclui variantes e SVG de banner; a prancha filtra os SVGs com geometria inline e viewBox.

## Por perto

Referências: [janela larga](screenshots/07-por-perto-desktop.png), [móvel](screenshots/mobile-07-por-perto.png), [medidas](evidence/07-por-perto-desktop.json).

A grade tem três colunas com foto retangular vertical, cantos arredondados, **nome e idade abaixo da imagem** e ponto verde ao lado da legenda para pessoas online. O nome pode truncar com reticências. As fotos não levam a legenda sobre um gradiente escuro. Na janela larga, a grade ocupa uma região menor dentro da coluna central; no móvel, usa o espaço disponível com margens laterais. A lista rola por trás da navegação inferior.

Abrir um card mostra o perfil sobre a grade escurecida: [captura](screenshots/09-card-perfil.png). Há fechar e menu no topo da foto; ações na base para conversar, curtir e avançar. Apenas a abertura e o fechamento foram exercitados.

O painel de [filtros de Por perto](screenshots/08-filtros-por-perto.png) foi aberto na rota `/pt/people-nearby`. Isso comprova o acesso visual ao painel nessa tela. Não comprova aplicação dos filtros estendidos na folder 10 nem resolve a pendência da pesquisa da API.

## Encontros e detalhes do card

Referências: [janela larga](screenshots/01-encontros-desktop.png), [móvel](screenshots/mobile-01-encontros.png), [detalhes após rolagem](screenshots/12-card-detalhes.png).

A foto ocupa quase todo o card, com nome e idade em branco no topo, verificação ao lado, badge em pílula abaixo e menu de três pontos à direita. Na base da foto ficam três ações circulares brancas com pictogramas escuros: passar, paquera e curtir. Há outro card atrás no DOM, portanto o extrator de medidas encontra elementos duplicados; para implementar, use o card da frente (`first-card`).

O conteúdo interno rola: propósito da pessoa, informações em badges, fotos adicionais, interesses e localização. A foto e as seções brancas compõem um mesmo perfil rolável. Badges neutros têm fundo cinza muito claro; informações em comum aparecem com fundo lilás. Os controles de votação permanecem sobrepostos na base durante a rolagem observada.

## Filtros

| Estado | Aparência e organização | Captura |
| --- | --- | --- |
| Entrada | Painel branco inferior, cantos superiores arredondados, fundo escurecido, fechar no topo | [02](screenshots/02-filtros-encontros.png) |
| Lista básica | Mostrar, Faixa etária, Distância e Mais opções; resumo à direita e chevron; CTA preto em pílula | [02](screenshots/02-filtros-encontros.png) |
| Idade | Dois seletores lado a lado, Mínimo e Máximo, borda fina e cantos arredondados; voltar e Definir | [03](screenshots/03-filtro-idade.png) |
| Distância | Um seletor com texto explicativo, valores em km e opção de todo o país; Definir na base | [04](screenshots/04-filtro-distancia.png) |
| Estendidos | Tela/lista própria com ícone, título, subtítulo e chevron; agrupamentos e CTA | [05](screenshots/05-filtros-estendidos.png) |
| Opções de Cigarros | Modal com duas linhas cinza em pílula, rádios à direita e checkbox de ampliar busca | [06](screenshots/06-filtro-multisselecao.png) |

O nome do arquivo `06-filtro-multisselecao` é apenas o identificador inicial da captura: **o controle observado de Cigarros usa rádio**, não multisseleção. Idade e distância usam seletores, não sliders.

A lista estendida se divide em Popular, Estilo de vida e Personalidade. Inclui verificação, altura, sexualidade, intenção, signo, idioma, filhos, animais, cigarros, bebida, educação, religião, status de relacionamento e personalidade. O texto promocional diz que os três primeiros filtros são gratuitos e oferece Premium para todos. Essa é uma observação da apresentação, sem testar a cobrança ou o limite.

No seletor de Cigarros há a opção marcada “Ver outras pessoas se minhas opções acabarem” e um subtítulo sobre ampliar os resultados. O texto sugere uma relação com relaxamento de critérios; a associação exata com `can_relax` é **inferência**, não foi testada. Nenhum novo filtro foi definido/aplicado durante esta pesquisa.

## Outras abas principais

[Curtidas](screenshots/10-curtidas.png) e [Conversas](screenshots/11-conversas.png) foram capturadas para referência de cabeçalhos, densidade e continuidade da navegação. Nenhum chat foi aberto. Não houve investigação de edição de perfil ou configurações.

## Comparação para a próxima implementação

A leitura do CSS local mostra que já existem a família Beausite, o fundo lilás e o limite de 640 px. A próxima etapa pode preservar essa estrutura e corrigir os pontos abaixo. São sugestões de implementação, separadas da observação do site oficial.

| Área | Referência oficial | Ponto do frontend local a revisar |
| --- | --- | --- |
| Por perto conectado | Nome/idade abaixo da imagem e ponto online | `connected.css` usa `.person-card-shadow` com gradiente e posiciona `.person-card-info` no rodapé sobre a imagem |
| Tipografia | Base 17 px/350; título visível 24 px | `styles.css` declara base 16 px/400 e h1 25 px |
| Filtros | Navegação por linhas → subpainéis → confirmação | `SearchSettings.tsx` e `.real-filter-body`: ajustar apresentação por etapas mantendo contratos existentes |
| Controles | CTA preto, painéis brancos, seleção por rádio/checkbox | Mapear cada campo pelo tipo observado, evitando aplicar um único controle a todos |
| Ícones | Pictogramas preenchidos com geometrias próprias | Comparar os componentes atuais com os SVGs extraídos antes de trocar a biblioteca inteira |
| Perfil rolável | Fotos intercaladas com seções e badges | Reaproveitar os dados atuais e reproduzir a composição visual do card |

Ordem sugerida: tokens/fontes e ícones; grade de Por perto; card de Encontros; navegação e painéis de filtros; conferência lado a lado em 390 px e 1440 px. As capturas existentes servem de referência visual; fotos reais devem continuar locais.

## Cobertura e pendências

- [x] Por perto em janela larga e móvel.
- [x] Encontros em janela larga e móvel.
- [x] Card aberto e seções de detalhes.
- [x] Filtros básicos, idade, distância, estendidos e seletor de opções.
- [x] Painel de filtros aberto em Por perto.
- [x] Curtidas e lista de Conversas.
- [x] Fontes extraídas, CSS preservado, SVGs e tokens documentados.
- [ ] Estados de seleção após alterar/aplicar filtros: não exercitados.
- [ ] Outras variantes do site, breakpoints exatos e telas vazias: não medidos.
- [ ] Efeito de filtros sobre resultados e semântica de `can_relax`: continuam na pesquisa da API.
