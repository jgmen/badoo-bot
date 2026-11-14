# Badoo em React

Recriação local da interface web observada no Badoo em 13/11/2026, em português, com React, TypeScript e Vite. Mantém o painel branco de até 640 px, o fundo lilás e a navegação inferior da versão autenticada consultada.

```bash
cd frontend
npm ci
npm run dev
```

Abra http://127.0.0.1:5173. As dependências já estão instaladas neste ambiente.

## Funcionalidades

- **Encontros:** perfil com foto, apresentação, interesses e localização; curtir, passar, enviar crush e desfazer a última ação.
- **Por perto:** grade de perfis; filtros por idade, distância, presença online e verificação.
- **Curtidas:** prévia de quem gostou de você e lista dos perfis que você curtiu.
- **Conversas:** novas conexões, busca, filtros, envio e persistência de mensagens locais.
- **Perfil:** resumo horizontal, abas Planos/Segurança e carrossel Extra/Premium; edição de nome, idade, cidade, apresentação e intenção; configurações locais e restauração da demonstração.
- **Modais:** visualização de perfil, enquadramentos da foto, filtros, Premium ilustrativo e match simulado; fechamento por Escape e navegação de foco por teclado.

No modo de demonstração, todos os nomes, dados e diálogos são fictícios. As fotos são imagens públicas de banco de imagens, sem relação com usuários do Badoo. Os matches de Ana e Isabela são roteiros de demonstração. As preferências e as conversas fictícias ficam no `localStorage` deste navegador.

## Conta conectada

“Conectar conta” abre a integração com o [backend FastAPI](../backend/README.md). Com `make api` em execução e a sessão configurada no servidor, informe apenas a chave da nossa API para consultar perfil próprio, conexões, pessoas por perto e encontros. A chave e os dados reais ficam em memória; desconectar limpa esse estado. Falhas são exibidas sem retornar silenciosamente à demonstração.

O modo conectado reutiliza a estrutura visual e os componentes da réplica. Os cartões mostram somente dados fornecidos pelo servidor; informações ausentes não são preenchidas com dados fictícios. A seleção de cartões não faz novas consultas de perfis nem abre chats. Mensagens, votos, edição e compras reais não estão disponíveis nesta etapa.

Vite encaminha `/api` para `http://127.0.0.1:8000`. Para servir o frontend compilado pelo próprio backend, use `make serve` na raiz.

## Validação

```bash
npm run build
# Com npm run dev executando em outro terminal, a partir da raiz do repositório:
python3 frontend/tests/smoke.py
# Integração completa com backend HTTP e respostas fictícias:
make test-connected
```

O smoke test usa o Playwright das dependências Python do projeto. Se necessário, execute `pip install -r requirements-dev.txt` e `python -m playwright install chromium`. `BADOO_DEMO_URL` permite testar outra URL local. Ele cobre match, persistência de mensagens, filtros sem resultados, visualização de perfis, edição, configurações, restauração, desfazer, navegação e ausência de requisições externas ou erros de execução. Verifica também larguras de 320, 390, 768 e 1440 px.

Para gerar e servir a versão de produção:

```bash
npm run build
npm run preview
```

As rotas usam a History API. Em uma hospedagem estática, configure o fallback das rotas para `index.html`.

A análise da estrutura existente, as observações visuais e os limites da reprodução estão em [ANALYSIS.md](ANALYSIS.md). A origem das imagens está em [ASSETS.md](ASSETS.md).
