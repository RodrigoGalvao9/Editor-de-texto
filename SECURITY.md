# Política de Segurança

## Versões com suporte

Só a **versão mais recente** publicada em [Releases](https://github.com/RodrigoGalvao9/Editor-de-texto/releases/latest)
recebe correções de segurança. Atualize antes de reportar um problema.

## Como reportar uma vulnerabilidade

**Não abra uma issue pública.** Use o relato privado do GitHub:

1. Abra a aba **Security** do repositório.
2. Clique em **Report a vulnerability**.
3. Descreva o problema.

Inclua, se possível:

- a versão do editor e o sistema operacional;
- os passos para reproduzir;
- o impacto que você imagina.

## O que esperar

Este é um projeto mantido por uma pessoa, em tempo livre. O mantenedor vai responder
assim que puder e manter você informado até a correção. Quando houver correção, ela
sai em uma nova versão, e o reporte é creditado se você quiser.

## Escopo

Fazem parte do escopo, por exemplo:

- o atualizador automático (download, verificação do SHA-256 e execução);
- a leitura e a gravação de arquivos;
- os workflows do GitHub Actions e a cadeia de build das releases.

Ficam fora do escopo problemas em dependências que já têm correção publicada (o
Dependabot cuida desses) e ataques que exijam acesso prévio ao computador do usuário.

## Verificando um download

Cada release traz um arquivo `SHA256SUMS`. Para conferir um executável baixado:

```bash
sha256sum BlocoDeNotas
```

No Windows, no PowerShell:

```powershell
Get-FileHash BlocoDeNotas.exe -Algorithm SHA256
```

O resultado deve ser igual ao que consta no `SHA256SUMS`.
