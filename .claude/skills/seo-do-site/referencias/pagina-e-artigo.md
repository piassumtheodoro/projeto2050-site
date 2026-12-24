# O contrato de artigo e de página

Três tipos de conteúdo, os três em Markdown com cabeçalho YAML entre duas linhas `---`, e os três transformados em HTML pelo
`_ferramentas/gerar_blog.py`. O gerador recusa o que quebra a página ou fere regra de texto; as **faixas de tamanho** do artigo e as de palavras da
página de produto ele não confere: quem confere é `scripts/medir.py`. O contrato completo e a lista do que o gerador recusa está em
`_ferramentas/LEIA-ME-blog.md` (a página de produto, em "Como entra uma página de produto").

| | Artigo | Página própria | Página de produto |
|---|---|---|---|
| Fonte | `_artigos/<slug>.md` | `_paginas/<slug>.md` | `_paginas/<slug>.md`, com `modelo: produto` |
| Sai em | `/blog/<slug>/` | `/<slug>/` | `/<slug>/` |
| Entra no índice, nas categorias, no "Continue lendo" | sim | não | não |
| Capa | sim (`img/blog/<slug>.jpg` e `-640.jpg`) | não (a prévia é `img/previa-2.jpg`) | não (a prévia é `img/previa-2.jpg`; a colagem é um `img/col-*.webp` da inicial) |
| Sumário "Neste artigo" | sim | não | não |
| `resposta` | sim, de 40 a 60 palavras | sim, de 40 a 60 palavras | **não existe** |
| Corpo | seções `##`, blocos `conta`, `tabela`, `acao`, `rivool` | o do artigo, mais `destinos`; termina no `acao` | `abertura`, seções `## forte \| virada`, `pontos`, `metodo`, e termina no `cadastro` |
| Perguntas | nenhuma ou de 3 a 6 | nenhuma ou de 3 a 6 | nenhuma ou de 3 a 6 |
| `fontes` e `continue` | `fontes` obrigatório | opcionais | **recusados** |
| Faixa de tamanho | 600 a 900 palavras (`pergunta`) ou 900 a 1.800 (`guia`) | sem faixa de palavras | de 200 a 750 palavras escritas; Assinatura de 350 a 650, Consultoria Global de 350 a 1.200, Jovem 2050 de 200 a 400 |
| Exemplos | `_artigos/quanto-comprar-de-dolar-por-mes.md` (o de referência está em `_testes/exemplo/`) | `_paginas/dados.md`, `_paginas/dolarizar-patrimonio.md` | `_paginas/assinatura.md`, `_paginas/consultoria-global.md`, `_paginas/jovem-2050.md` (o arquivo de teste está em `_testes/exemplo/produto-exemplo.md`) |

## 1. Quando é artigo e quando é página

- **Artigo**: uma pergunta que o leitor digita ("quanto custa viver em Portugal", "o que é dólar digital"), com resposta no começo. Cada busca, um artigo.
- **Página própria**: texto fora do blog que é fonte de dado ou de definição do site (a tabela de destinos, a explicação de dolarizar). Raro; mexe no
  menu, no rodapé e nos links. Não crie página para uma busca que um artigo atende.
- **Página de produto** (`modelo: produto`): a página que explica um produto e abre a janela de cadastro dele (hoje `/assinatura/`, `/consultoria-global/` e
  `/jovem-2050/`). É decisão de produto, não de SEO: página nova de produto pede o aval de quem manda no site, e o fato de produto só entra se já está no site
  ou se quem aprova o deu.
- Antes de criar, `grep -h "^titulo:" _artigos/*.md _paginas/*.md`: se a busca já tem página, atualize essa.
- Fora do recorte do site (não crie): ranking de conta ou de plataforma, comparação de marcas, holding, herança, imposto de herança, offshore, notícia
  ou cotação de câmbio, eleição ou lado político.
- **A única exceção**: holding, herança e sucessão se tratam só na `/consultoria-global/`, com a validação do advogado e do contador, porque o assunto é
  deles. Continuam fora dos artigos: ali, só a frase que convida para a Consultoria pode citá-los, sem explicar.

## 2. O cabeçalho do artigo, campo a campo

| Campo | Obrigatório | Faixa e regra | Quem barra |
|---|---|---|---|
| `titulo` | sim | 20 a 60 caracteres, a busca na frente, sem dois-pontos, sem metáfora, sem ano que envelhece | `medir.py`; T2 |
| `slug` | sim | `a-z`, `0-9` e hífen, até 60 caracteres, **igual ao nome do arquivo**, único. Curto, sem artigo, sem número, sem data | E2; `medir.py` |
| `categoria` | sim | `dolarizacao`, `comprar-dolar-para-investir`, `planejamento-patrimonial`, `viver-fora-e-custo-de-vida` ou `dolar-digital-e-ativos-tokenizados` | E3 |
| `tipo` | sim | `pergunta` (600 a 900 palavras) ou `guia` (900 a 1.800). A contagem do gerador difere em poucas palavras | E1; `medir.py` |
| `resumo` | sim | 120 a 155 caracteres, com o número da resposta ou a palavra "conta"; vira a `<meta description>` | `medir.py` |
| `resposta` | sim | 40 a 60 palavras (seção 4 abaixo) | `medir.py` |
| `numero` | não | até 24 caracteres; o número de destaque, que também está na resposta | `medir.py` |
| `publicado` | sim | AAAA-MM-DD, a data real do merge, não no futuro | E1 |
| `atualizado` | sim | igual ou depois de `publicado` | E1 |
| `mudanca` | se `atualizado` > `publicado` | até 140 caracteres: o que mudou | E1 |
| `revisao` | sim | `trimestral` quando o texto fala de custo, imposto, regra ou tem bloco `rivool`; `anual` nos outros | E1 |
| `capa_alt` | sim | 90 a 125 caracteres, descreve a cena, não começa por "Imagem" nem "Capa" | `medir.py` |
| `perguntas` | não | nenhuma ou de 3 a 6 (seção 5) | `medir.py` |
| `fontes` | sim | pelo menos uma; cada uma com `nome`, `url` em `https://` e `lido_em` (AAAA-MM-DD) | E1, E8 |

Campo que não está na lista não existe: o artigo não tem `capa`, `faq` nem `conferido_em`.

## 3. O cabeçalho da página própria

`titulo` (20 a 60), `slug` (igual ao nome do arquivo, `a-z`, `0-9` e hífen simples), `trilha` (3 a 30 caracteres, o rótulo do topo),
`descricao` (120 a 160), `resposta` (40 a 60 palavras), `publicado`, `atualizado`, `mudanca`, `revisao`, `perguntas` (nenhuma ou de 3 a 6, e
**nenhuma repete pergunta da página inicial**), `fontes` (vazio, ou nome, endereço e data de leitura) e `continue` (lista de slugs de artigos
que existem, ou vazio). Sem `categoria`, `tipo`, `resumo` nem capa. O gerador confere as faixas da página.

O slug da página **não pode** ser: o de um artigo, o nome de uma pasta ou arquivo da raiz sem a marca do gerador, um nome reservado do site
(`blog`, `sitemap`, `img`, `css`, `fontes`, `privacidade`, `receptor`, `404`, `index`, `robots`, `cname`) nem começar por `_` ou ponto.

### 3.1 O cabeçalho da página de produto

Obrigatórios: `modelo: produto`, `titulo` (20 a 60 caracteres, **sem** o sufixo "| Projeto 2050"; o `<title>` sai igual), `slug`, `descricao` (120 a 160),
`trilha` (3 a 30), `rotulo`, `h1_forte` e `h1_virada` (o H1 em duas pontas), `selo`, `botao`, `colagem` (`col-plano-de-voo`, `col-mala`, `col-mochila` ou
`col-globo-regua`), `cadastro` (`lista`, `consultoria` ou `jovem`), `publicado`, `atualizado` (com `mudanca` quando é depois de `publicado`) e `revisao`.
**Sem `resposta`.** `perguntas`: nenhuma ou de 3 a 6, e a resposta pode levar um link `[texto](/endereço/)`. O gerador recusa `fontes` e `continue`.

O corpo tem, nesta ordem, um bloco `abertura`, uma ou mais seções e um bloco `cadastro`; `pontos` e `metodo` entram dentro das seções. `conta`, `acao`, `tabela`, `rivool` e
`destinos` são recusados. A sintaxe de cada bloco está no LEIA-ME do gerador.

**A página diz o que a pessoa recebe e o que acontece depois do pedido, passo a passo**: quem não sabe o que vem depois do formulário não tem como decidir se o preenche.

**A faixa de tamanho não está no cabeçalho.** O gerador não tem campo para ela, e por isso ela vive aqui e em `scripts/medir.py`: a regra geral é de **200 a 750
palavras escritas** (abertura, títulos e texto das seções, nome e texto de cada ponto, a frase e o aviso do cadastro e as respostas das perguntas; o cabeçalho e o
desenho do método não contam), e cada página tem a faixa do PRD que ela segue: **Assinatura de 350 a 650, Consultoria Global de 350 a 1.200, Jovem 2050 de 200 a 400**. A Consultoria Global passa da regra geral porque segue a ordem de uma página de vendas (o problema, o custo de deixar como está, a solução, quem conduz, para quem é e o próximo passo).
Página de produto nova entra na regra geral até ganhar a faixa dela em `PRODUTO_POR_SLUG`, no `medir.py`. As respostas das perguntas **não** seguem a faixa de 15 a 80
palavras nem o limite de três frases do artigo (o `medir.py` não as aplica ao produto); os dois ficam cobertos pela faixa da página.

## 4. A resposta curta (a que o buscador e a IA citam)

Vem antes do corpo, de **40 a 60 palavras**, em artigo e em página própria (a página de produto não tem `resposta`), e se entende sozinha, fora do texto. Detalhes em `aeo-e-geo.md`. O essencial:

- **Artigo de "quanto"**: o número na primeira frase, com a premissa ("a conta do simulador dá cerca de US$ X por mês, no câmbio de referência de R$ Y").
- **Artigo de produto ou de conceito**: a definição em uma frase, na primeira frase ("O dólar digital é um ativo digital que acompanha o valor do dólar").
- Diz **quem diz** e **sob que condição**. Para caber em 60 palavras, o corte nunca é na ressalva ("em regra", "por si só", "na média nacional").

## 5. As perguntas do cabeçalho

Nenhuma ou **de 3 a 6**. Cada uma: `pergunta` que termina em `?`, até 120 caracteres, como o leitor digita; `resposta` de 15 a 80 palavras, de uma a três
frases, **sem fato novo** (o fato está no corpo, com fonte). O gerador monta a seção "Perguntas frequentes" e o `FAQPage` a partir delas. Cada resposta se lê
sozinha, porque a IA a lê solta: diz onde está o custo, "no câmbio de referência", "na conta do simulador", quem afirma.

## 6. O corpo

| Elemento | Escrita | Regra |
|---|---|---|
| Seção | `## Pergunta do leitor?` | pelo menos quatro; a primeira frase responde. `#` e `####` são recusados (E5) |
| Subtítulo | `### Texto` | só dentro de uma seção |
| Parágrafo, **negrito**, *itálico*, lista `- ` ou `1. ` | Markdown | **sem HTML cru** (E5), lista de um nível |
| Tabela | bloco ```` ```tabela ```` | até 3 colunas, legenda, `fonte` e `fonte_url` (https). **Tabela em barras `\|` é recusada.** Célula com vírgula vai entre aspas duplas |
| Conta | bloco ```` ```conta ```` com `destino` (código de `PAISES`), `custo` (R$ por mês, de 1.000 a 1.000.000) e `anos` (opcional, de 1 a 60) | **O gerador calcula o bloco todo.** Não escreva número da conta à mão dentro dele. Até dois por artigo. Obrigatório em artigo de "quanto" |
| Botão | bloco ```` ```acao ```` com `frase` de 20 a 90 caracteres | exatamente um, depois do primeiro `conta` quando há. Em página própria, é o **último** elemento do corpo |
| Rivool | bloco ```` ```rivool ```` com `texto` de 40 a 300 caracteres | no máximo um, e é o **único** lugar de um link para a Rivool; leva a frase de transparência que o gerador põe |
| Destinos | blocos ```` ```destinos ```` e ```` ```destinos-frases ```` | só em página própria, sem campo |
| Citação | `> texto` | o último parágrafo só com o link da fonte |
| Imagem | `![alt](/img/blog/<slug>/<nome>.jpg)` sozinha no parágrafo | JPG de até 1.360 px e 200 KB, sob `/img/blog/` |

**O que o gerador põe e o redator não escreve** (escrever duplica na página): o aviso das contas, a frase de transparência, a seção "Fontes" e "Como este
texto foi feito", "Perguntas frequentes", o segundo botão, o sumário, a linha do autor, o bloco do autor, "Continue lendo", o tempo de leitura e os dados
estruturados. O arquivo termina no último bloco.

## 7. Links

- **Interno**: `[texto descritivo](/blog/outro-slug/)`, `[simulador](/#sim)`, `[como a conta é feita](/#conta)`, `[perguntas](/#faq)`. Começa por `/`, termina em
  `/` (menos a âncora), aponta para página e âncora que existem (E8). O gerador reescreve `/#sim` com a origem
  (`/?utm_source=blog&utm_medium=artigo&utm_campaign=<slug>#sim`). **De 3 a 6 links internos** quando há artigos irmãos, contando o simulador.
- **Texto do link descreve o destino**. "Saiba mais" e "clique aqui" não servem: o texto âncora é sinal de assunto para o buscador.
- **O texto do link não repete o título de outra página do site**: o buscador ligaria essas palavras à página errada, e as duas disputariam a mesma busca.
- **Externo**: só `https://`, e só fonte (norma, órgão, emissor, estudo), no ponto da afirmação. Link para página de cadastro ou venda não é fonte.
- **O link para a Rivool só entra pelo bloco `rivool`.** Escrever `rivool.finance` fora dele é recusado.
- **Nenhuma página órfã**: toda página nova, artigo ou não, recebe no mesmo PR pelo menos dois links no texto de outras páginas. O índice, o "Continue lendo",
  o menu e o rodapé não contam: é o link no meio da frase que diz ao buscador e ao leitor do que a página trata. O menu e o rodapé são da inicial: mexer neles é mexer no `index.html` e, para as páginas geradas, em `_modelos/cabecalho.html` e `_modelos/rodape.html`.

## 8. Imagens

- **Capa do artigo**: `img/blog/<slug>.jpg` 1.200 por 675 (JPG até 150 KB) e `img/blog/<slug>-640.jpg` 640 por 360 (até 50 KB). Estilo das colagens
  do site: objeto recortado em preto e branco, sobre papel pardo rasgado, sobre fundo tinta, uma palavra ou número em serifa branca com os símbolos
  em azul-tinta. **Sem percentual** nem número que se leia como rendimento (a capa circula sozinha). Não repita o objeto e a palavra de um artigo
  vizinho. Gere com `python -X utf8 .claude/skills/seo-do-site/scripts/compor_capa.py col-globo-regua img/blog/<slug>.jpg --palavra "Dólar."` (os
  recortes são os `img/col-*.webp`) e **olhe a imagem**.
- **No celular (até 640 px de largura) o artigo baixa o `-640.jpg`**, sem prioridade, porque o maior elemento da abertura é o texto. A `og:image` e o dado estruturado
  continuam no JPG de 1.200 px.
- **Texto alternativo** (`capa_alt`): descreve a cena e o assunto, não "imagem de". A IA e o leitor de tela usam.
- **Prévia de compartilhamento da inicial e das páginas** (inclusive as de produto): `img/previa-2.jpg`, 1.200 por 630, com o topo da página inicial. Trocar exige conferir o `og:image:alt`.
- Imagem do corpo: `/img/blog/<slug>/<nome>.jpg`. Nome sem acento e sem espaço. Não renomeie imagem em uso.

## 9. Datas, revisão e o que conta como mudança

- `publicado` e `atualizado` recebem a **data do merge**. Se o artigo esperou dias pela aprovação, troque as duas antes do merge, e isso não é atualização.
- **Atualizar** um artigo publicado muda `atualizado` e exige `mudanca` (o que mudou, em até 140 caracteres). Corrigir vírgula não é atualização. Só se muda
  `atualizado` quando o texto mudou e alguém **conferiu os números** na fonte de novo.
- `revisao`: `trimestral` (aviso do gerador depois de 92 dias sem atualizar) ou `anual` (365 dias). Texto que fala de custo, imposto, regra ou de
  produto com preço é trimestral. O aviso "a conta mudou com as premissas do simulador" também aparece na geração: revise os números escritos à mão.
- A revisão é uma leitura **com a fonte aberta**, não um carimbo. Ver `rotina.md`.

## 10. A lista de conferência de um artigo ou página (antes do commit)

1. Título de 20 a 60 caracteres, com a busca na frente, sem dois-pontos; slug curto e igual ao nome do arquivo.
2. Resumo (ou descrição) na faixa, com o número ou a palavra "conta".
3. Resposta de 40 a 60 palavras, número ou definição na primeira frase, completa sozinha.
4. Pelo menos quatro `##` em forma de pergunta; a primeira frase de cada uma responde.
5. A palavra de busca no título, na primeira frase e em dois ou três `##`; **nas outras frases, o assunto por outro nome**. Sigla dita uma vez; depois "esse imposto", "essa taxa".
6. Perguntas: nenhuma ou de 3 a 6, cada uma sozinha, sem fato novo.
7. Fonte com link no ponto da afirmação; `lido_em` real; norma e imposto só com fonte oficial aberta no dia.
8. Número só do simulador, da fonte aberta ou da página, com a data; a conta no bloco `conta`.
9. Posição do Tiago em terceira pessoa, ao lado da conta (`texto.md`).
10. De 3 a 6 links internos, com texto que descreve o destino, e nenhum link quebrado.
11. Rivool, quando citada, descrita como `texto.md` manda, com o bloco `rivool` e sem percentual de custo.
12. Nenhuma promessa, garantia, previsão de câmbio nem ordem ao leitor.
13. Capa nos dois tamanhos, alt de 90 a 125 caracteres.
14. `revisao` certa, `publicado` e `atualizado` reais, `mudanca` quando cabe.
15. Gerador duas vezes sem diferença, testes e `medir.py` verdes, prints olhados (`conferencia.md`).
