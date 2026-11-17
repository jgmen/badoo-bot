# Badoo em React

Interface local em React, TypeScript e Vite, baseada na pesquisa visual de 17/11/2026. Abre diretamente no formulário de conexão; uma sessão lembrada válida entra automaticamente. Desconectar retorna ao formulário. Não há modo de demonstração ou perfis fictícios no aplicativo.

```sh
npm ci
npm run dev
```

Abra http://127.0.0.1:5173. Com o backend configurado e executando (`make api` na raiz), informe a chave `APP_ACCESS_TOKEN`. O cookie Badoo fica apenas no servidor. A opção de lembrar o navegador usa uma sessão HttpOnly; a chave não é gravada no armazenamento do navegador.

## Funcionalidades

Encontros com curtir, passar e navegar sem votar; pessoas por perto; curtidas; conversas com envio; perfil e galeria; favoritos; filtros de busca; cota de curtidas; cache de navegação; aba Agente com rascunhos, revisão, modelos, prompts e pessoas analisadas.

As ações são enviadas à conta conectada. Os cards exibem os dados retornados pelo servidor, sem preenchimento com personagens fictícios. Tipografia e ícones são servidos localmente. Consulte a [revisão visual](VISUAL_REVIEW.md).

Vite encaminha `/api` para `http://127.0.0.1:8000`. Para gerar e servir pelo backend, use `make serve` na raiz.

## Validação

```sh
npm run build
npm run test:cache
# Na raiz, com dependências Python instaladas:
.venv/bin/python frontend/tests/connected_smoke.py
.venv/bin/python frontend/tests/review_smoke.py
```

O teste conectado inicia seu próprio servidor com transporte fictício: valida autenticação, sessão lembrada, logout, cache, fotos, chat, filtros, paginação e votação, sem acessar o Badoo. Também executa o smoke de entrada direta, chave inválida, indisponibilidade da API e larguras de 320 a 1440 px. Para executar apenas o smoke, inicie o frontend e use `.venv/bin/python frontend/tests/smoke.py`; `BADOO_APP_URL` permite escolher outra URL local.

As imagens de banco de imagens em `public/images/` permanecem como recursos dos testes, sem uma versão demonstrativa do app. A procedência dos assets está em [ASSETS.md](ASSETS.md). [ANALYSIS.md](ANALYSIS.md) contém o histórico da réplica inicial.

A [auditoria com Playwright](../docs/frontend/auditoria-playwright.md) registra a comparação autenticada com o original e os bugs corrigidos em foco, modais e seções do Agente.
