# Acessibilidade

Queremos que o editor seja utilizável por todas as pessoas. Este documento diz o que já
existe, o que ainda **não foi verificado** e como pedir melhorias.

## O que já existe

### Teclado

Os menus podem ser usados sem mouse, e as principais ações têm atalho:

| Ação | Atalho |
| --- | --- |
| Nova aba | `Ctrl+N` |
| Abrir | `Ctrl+O` |
| Salvar | `Ctrl+S` |
| Salvar como | `Ctrl+Shift+S` |
| Fechar aba | `Ctrl+Q` |
| Desfazer / Refazer | `Ctrl+Z` / `Ctrl+Y` |
| Negrito / Itálico / Sublinhado | `Ctrl+B` / `Ctrl+I` / `Ctrl+U` |
| Aumentar / diminuir fonte | `Ctrl+=` / `Ctrl+_` |
| Cor do texto | `Ctrl+Shift+C` |
| Limpar formatação | `Ctrl+R` |
| Verificar ortografia | `Ctrl+Shift+P` |
| Pesquisar e substituir | `Ctrl+F` |

### Aparência

- Temas **claro**, **escuro**, **Dracula**, **Midnight** e **Solarized**, para escolher
  o contraste mais confortável.
- Tamanho e família da fonte ajustáveis.

### Leitores de tela

O editor usa componentes padrão do Qt, que se conectam às APIs de acessibilidade do
sistema operacional.

### Página de downloads

A página usa HTML semântico, idioma declarado (`pt-BR`), texto alternativo na imagem
e links com texto descritivo.

## O que ainda não foi verificado

Sendo transparentes: **não fizemos testes com leitores de tela** (NVDA, Narrator,
Orca) nem uma auditoria de contraste dos temas. Por isso, não afirmamos
conformidade com nenhum padrão, como o WCAG.

Limitações conhecidas ou prováveis:

- as cores dos temas não tiveram a razão de contraste medida;
- os diálogos de aviso ainda não foram testados com tecnologia assistiva;
- o realce de erros de ortografia depende de sublinhado vermelho, sem outra pista visual;
- o editor não tem tamanho de fonte global; o ajuste vale para o texto selecionado.

## Como ajudar ou pedir melhorias

Encontrou uma barreira? Abra uma [issue](https://github.com/RodrigoGalvao9/Editor-de-texto/issues/new/choose)
e conte:

- o sistema operacional e a tecnologia assistiva usada, se houver;
- o que você tentou fazer e o que aconteceu.

Relatos de pessoas que usam tecnologia assistiva e sugestões de correção são muito
bem-vindos, assim como pull requests.
