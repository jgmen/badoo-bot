# Pesquisa visual do frontend oficial do Badoo

Coleta realizada em **17/11/2026**, no Chromium 157, com a sessão já configurada no projeto. A pesquisa prepara a próxima alteração do frontend local. O código da aplicação não foi alterado nesta etapa.

- [Auditoria comparativa com Playwright e correções](auditoria-playwright.md)
- [Capturas das telas e estados](capturas.md)
- [Layout, componentes, filtros e comparação com o frontend local](pesquisa-visual.md)
- [Prancha de ícones extraídos](assets/icons-contact-sheet.svg)
- [Tokens e fontes de referência](assets/reference-tokens.css)
- [Origem dos estilos e fontes](assets/manifest.json)
- [Evidência REA de Por perto](evidence/rea-por-perto.json)

## O que foi registrado

| Área | Evidência | Cobertura |
| --- | --- | --- |
| Encontros | `01-encontros-desktop`, `mobile-01-encontros` | Foto, nome, verificação, badge, ações circulares e navegação |
| Filtros de Encontros | `02` a `06` | Painel básico, idade, distância, lista estendida, opções por rádio e checkbox de ampliação |
| Por perto | `07-por-perto-desktop`, `mobile-07-por-perto` | Grade, fotos, legendas, indicador online e navegação |
| Filtros de Por perto | `08-filtros-por-perto` | Painel aberto na própria rota |
| Card de perfil | `09-card-perfil`, `12-card-detalhes` | Abertura sobre a grade e seções de detalhes |
| Curtidas e Conversas | `10-curtidas`, `11-conversas` | Visão geral das abas; nenhum chat aberto |
| Estilos | `assets/styles-00.css` a `styles-04.css` | Cinco folhas observadas; não são um pacote mínimo para importar |
| Fontes | `assets/beausite-classic-*.woff2` | Cinco pesos extraídos dos data URIs de `styles-01.css` |
| Ícones | `assets/icons-observed.json`, `icons-named.json` | SVGs inline e nomes identificados em `data-qa-icon` |

As capturas reais ficam em `screenshots/`, ignoradas pelo Git, conforme a orientação do projeto de não versionar dados reais. O catálogo Markdown as exibe no workspace. As medidas foram salvas sem nomes, biografias, URLs de fotos ou cookies; o identificador do perfil na rota foi substituído por `[profile]`.

## Como repetir

Com um Chromium autenticado expondo CDP em `http://127.0.0.1:9222`:

```sh
.venv/bin/python docs/frontend/scripts/inspect_live.py inventory
.venv/bin/python docs/frontend/scripts/inspect_live.py capture 01-encontros-desktop
.venv/bin/python docs/frontend/scripts/inspect_live.py capture mobile-01-encontros
.venv/bin/python docs/frontend/scripts/inspect_live.py assets
.venv/bin/python docs/frontend/scripts/build_catalog.py
```

O script se conecta à primeira página da primeira instância/contexto do endpoint; use uma instância dedicada ao Badoo. `capture` registra o estado atual e redimensiona a viewport (1440 × 1000, ou 390 × 844 para prefixo `mobile`). Não faz login, não lê cookies e não cria sessão. `click` executa o seletor informado; deve ser usado com o mesmo cuidado de um clique manual. O extrator de assets salva os CSS e SVG e baixa fontes externas detectadas; nesta coleta as fontes estavam embutidas e foram decodificadas dos data URIs.

## Limites

O servidor entregou a experiência web de coluna central com navegação inferior, inclusive na janela larga. Isso documenta a variante realmente entregue à conta, sem afirmar que outras variantes desktop não existam. A sessão misturou alguns títulos em inglês com controles em português. Não foram investigadas configurações, checkout ou telas de edição de conta.

A inspeção REA é passiva e começa no momento da conexão. Navegação, abertura dos painéis e leitura dos estilos computados foram realizadas com Playwright/CDP. As evidências não medem o efeito dos filtros sobre os resultados nem o significado de `can_relax: false`; as pendências da API permanecem separadas.
