# X-Pingback

A documentação completa está em [`x-pingback.md`](x-pingback.md).

Resumo: `X-Pingback = md5_hex(utf8(<corpo JSON exatamente como enviado> + "whitetelevisionbulbelectionroofhorseflying"))`. O algoritmo vem do módulo webpack `59334` em `main.*.js` (`getSecureHeader`). Foi validado contra 8/8 requisições reais e reproduzido fora do navegador. O servidor rejeita valores inválidos com `error_code 9012`. Script: [`scripts/pingback.py`](scripts/pingback.py).
