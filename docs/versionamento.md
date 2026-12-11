# Versionamento e tags

A versão do editor vem da tag do Git. Ao enviar uma tag que começa com `v`,
o workflow `CI/CD Pipeline` testa, gera os executáveis e publica a release.

## Formato

Use `vMAIOR.MENOR.CORREÇÃO`, por exemplo `v1.2.3`.

| Parte | Quando aumentar | Exemplo |
| --- | --- | --- |
| MAIOR | Mudança que quebra o uso anterior | `v1.4.2` para `v2.0.0` |
| MENOR | Recurso novo, sem quebrar o que existe | `v1.4.2` para `v1.5.0` |
| CORREÇÃO | Somente correção de bug ou de segurança | `v1.4.2` para `v1.4.3` |

Ao aumentar uma parte, as que vêm depois voltam a zero.

## Como publicar

1. Faça o merge das mudanças na `main`.
2. Atualize sua cópia local e rode os testes:

   ```bash
   git checkout main
   git pull
   pytest -v
   ```

3. Veja qual foi a última tag:

   ```bash
   git fetch --tags
   git tag --sort=-v:refname
   ```

4. Crie e envie a tag nova (troque `vX.Y.Z` pela versão):

   ```bash
   git tag -a vX.Y.Z -m "Release vX.Y.Z"
   git push origin vX.Y.Z
   ```

5. Acompanhe a execução na aba **Actions** e confira se a release tem os três arquivos:
   `BlocoDeNotas.exe`, `BlocoDeNotas` e `SHA256SUMS`.

## O que o pipeline faz

1. Roda os testes no Windows e no Linux. Se falharem, nada é publicado.
2. Grava o nome da tag em `App/version.txt` e inclui o arquivo no executável.
3. Gera os executáveis e o `SHA256SUMS`.
4. Cria a release no GitHub.

## Como o app se atualiza

O app compara a própria versão com a tag da release marcada como **latest** no GitHub.

- Só atualiza se a versão publicada for **maior** que a instalada.
- Só executa o arquivo baixado se o SHA-256 conferir com o `SHA256SUMS`.
- Sem `SHA256SUMS`, abre a página da release no navegador.
- Rodando pelo código-fonte, sem `App/version.txt`, a versão é considerada `0.0.0`.

## Cuidados

- **Não use sufixos** como `-rc.1` ou `-beta`. O pipeline não marca a release como
  pré-lançamento, então os usuários receberiam essa versão.
- **Não use tags fora do formato**, como `v1.0-teste`. O app não consegue compará-las
  e a verificação de atualização falha.
- **Não reaproveite uma tag publicada.** Quem já instalou aquela versão não recebe
  o arquivo novo.
- **Versão com problema:** publique uma correção com número maior. O app não volta
  para versões anteriores.
- **Executáveis gerados na `v1.0.1`:** não incluem o `version.txt` e se identificam como
  `0.0.0`. Eles não verificam o `SHA256SUMS`. Publique uma versão nova para substituí-los.
