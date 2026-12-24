# O gerador do blog do Projeto 2050

Transforma cada artigo em Markdown (`_artigos/<slug>.md`) numa página pronta em `blog/`, cada página própria ou de produto (`_paginas/<slug>.md`) numa página em `/<slug>/`, e escreve o `sitemap.xml` e o `llms.txt`. Este arquivo registra o contrato do gerador: o formato do artigo e da página, o que ele recusa e o que ele escreve.

## Como rodar

```
pip install -r _ferramentas/requisitos.txt
python -X utf8 _ferramentas/gerar_blog.py
python -X utf8 -m unittest discover _testes
node _testes/testa-base-seo.js
node _testes/testa-pagina.js
node _testes/testa-cadastro.js
```

O gerador sai com código 1 e **não escreve nada** quando há recusa. Rodar duas vezes seguidas não muda nenhum arquivo na segunda. A fonte e o gerado entram juntos no mesmo commit, porque o GitHub Pages publica a branch como está.

As bibliotecas são Markdown, PyYAML e Pillow, nas versões de `requisitos.txt`. O teste também passa com as versões mais novas que já estavam instaladas na máquina (Markdown 3.11, PyYAML 6.0.3, Pillow 12.3).

## Como entra um artigo novo

1. Escrever `_artigos/<slug>.md` (cabeçalho YAML entre duas linhas `---`, corpo em Markdown, blocos `conta`, `acao`, `tabela` e `rivool`). O arquivo `_artigos/quanto-comprar-de-dolar-por-mes.md` é o modelo.
2. Pôr a capa em `img/blog/<slug>.jpg` (1.200 por 675) e `img/blog/<slug>-640.jpg`, que chegam prontas. Imagens do corpo vão em `img/blog/<slug>/<nome>.jpg`.
3. Rodar o gerador e os testes. Se houver recusa, ela diz o arquivo e o motivo, e quem escreveu corrige.
4. Commitar o artigo, as capas e o gerado (`blog/`, `sitemap.xml` e `llms.txt`) juntos.

## Como entra uma página própria

Página própria (PRD 9) é texto fora do blog, como `/dados/` e `/dolarizar-patrimonio/`. Não entra no índice, nas categorias nem no "Continue lendo" automático dos artigos.

1. Escrever `_paginas/<slug>.md`, com o cabeçalho de `titulo` (20 a 60 caracteres), `slug` (igual ao nome do arquivo, só `a-z`, `0-9` e hífen), `trilha` (3 a 30), `descricao` (120 a 160), `resposta` (40 a 60 palavras), `publicado`, `atualizado`, `mudanca` (obrigatória quando `atualizado` é depois de `publicado`), `revisao`, `perguntas` (nenhuma, ou de 3 a 6), `fontes` (vazio, ou nome, endereço e data de leitura) e `continue` (slugs de artigos que existem, ou vazio). Não tem `categoria`, `tipo`, `resumo` nem capa. O corpo é o do artigo, com exatamente um bloco `acao`.
2. Rodar o gerador. Ele escreve `/<slug>/index.html` com um comentário de marca (`gerado-por: _ferramentas/gerar_blog.py, pagina: <slug>`) e põe a página no `sitemap.xml`, depois de `/privacidade/` e antes de `/blog/`, em ordem de slug, com `lastmod` igual a `atualizado`.
3. Commitar o arquivo e o gerado juntos.

A página com `fontes` vazio não desenha o bloco de fontes, "Como este texto foi feito" nem o aviso das contas. O botão do bloco `acao` leva a `/?utm_source=site&utm_medium=pagina&utm_campaign=<slug>#sim`. Como o corpo termina no bloco `acao`, a faixa do fim não aparece. O menu não marca item atual. Os dados estruturados são `WebPage`, `BreadcrumbList` (Início e a página), `FAQPage` quando há perguntas e o `Person` do Tiago.

**O gerador não apaga nada fora de `blog/`.** Tirar uma página é à mão: apagar o arquivo de `_paginas/`, apagar a pasta `/<slug>/` e tirar os links para ela. Se o arquivo sai e a pasta com a marca fica, o gerador para com "a página /<slug>/ não tem mais arquivo em _paginas; apague a pasta à mão ou devolva o arquivo". Ele recusa também o slug que é o nome de uma pasta ou arquivo da raiz sem a marca (sem diferenciar maiúscula de minúscula), que é um nome reservado do site (`blog`, `sitemap`, `img`, `css`, `fontes`, `privacidade`, `receptor`, `404`, `index`, `robots`, `llms`, `cname`), que começa com `_` ou ponto, ou que repete o de um artigo, e o `continue` que leva a um slug que não é de artigo. Um link de artigo ou de página para uma página de `_paginas/` da mesma rodada é aceito.

Dois blocos valem só em página, e em artigo o gerador recusa com "o bloco <nome> só vale em página própria, e não em artigo". Nenhum leva campo (o corpo do bloco fica vazio). `destinos` é a tabela dos destinos para R$ 20 mil, uma linha por país de `PAISES`, do menor custo ao maior, pela mesma conta e pelo mesmo arredondamento de `_ferramentas/gerar_tabela_destinos.js`, na moldura `.tb` que rola na horizontal. `destinos-frases` traz o título "O que a tabela mostra?" e cinco frases com os valores calculados, entre elas o exemplo de Portugal para R$ 10 e 30 mil, que sai do gasto sem arredondar (o gerador recusa se Portugal sair de `PAISES`). Na página que tem `destinos`, o gerador também recusa título ou descrição com um número de destinos diferente da contagem de `PAISES`, recusa todo valor em dólar escrito pelo time (cabeçalho, corpo e perguntas) que não seja o custo ou o patrimônio de algum destino para R$ 10, 20 ou 30 mil, e acrescenta o nó `Dataset` aos dados estruturados (sem `license`).

O bloco `conta` não leva número escrito: o gerador calcula o bloco inteiro a partir de `destino`, `custo` e `anos`, com as constantes que lê do `js/config.js` (`CONFIG.CAMBIO`, `PPC`, `RETORNO_REAL_ANO`, `RETIRADA_MES` e o nível de preços de `PAISES`). O número escrito à mão no texto é do redator e se revê pelo aviso de premissa (abaixo).

## Como entra uma página de produto

Página de produto (PRD 10) é a página que explica um produto com a cara da página inicial (fundo quadriculado, fios, colagem, animação de entrada) e abre a janela de cadastro dele. Entra pelo mesmo `_paginas/<slug>.md`, com `modelo: produto` no cabeçalho, e o gerador usa `_modelos/produto.html`. Vale o que a página própria tem (slug, mapa do site, dados estruturados, regras de texto T1 a T7), menos o que está dito abaixo. Não entra no índice do blog, nas categorias nem no "Continue lendo".

**Cabeçalho.** Obrigatórios: `modelo` (só `produto`), `titulo` (20 a 60 caracteres; o `<title>` sai igual, **sem** o sufixo "| Projeto 2050"), `slug` (igual ao nome do arquivo), `descricao` (120 a 160), `trilha` (3 a 30, o nome na trilha "Início / nome"), `rotulo`, `h1_forte`, `h1_virada`, `selo`, `botao`, `colagem` (o nome da imagem de um cartão de produto da página inicial, sem `.webp`: `col-plano-de-voo`, `col-mala`, `col-mochila` ou `col-globo-regua`; o gerador lê do `index.html` o estilo, o papel pardo e o texto alternativo do cartão), `cadastro` (`lista`, `consultoria` ou `jovem`, o `data-abrir` dos dois botões), `publicado`, `atualizado` (com `mudanca` quando é depois de `publicado`) e `revisao`. `resposta` não existe no modelo. `perguntas` é opcional (nenhuma, ou de 3 a 6), e a resposta pode levar um link `[texto](/endereço/)`, que no JSON do `FAQPage` vai sem o endereço. `fontes` e `continue` são recusados.

**Corpo, na ordem.** Um bloco `abertura`, uma ou mais seções e um bloco `cadastro`, nada além disso.

- `abertura` (obrigatório, um, o primeiro). Um campo, `texto` (o parágrafo; o rótulo, o H1 em duas partes, o selo, o botão e a colagem vêm do cabeçalho).
- Seção: `## Parte forte | parte da virada`, com a barra separando as duas pontas do título (a de baixo vai em azul, como nos títulos da página inicial). No fim da linha, `{papel}` ou `{tinta}` fixa o fundo da seção. Sem isso o fundo alterna a partir da abertura (tinta), e a seção que tem `metodo` fica em tinta, porque o desenho foi feito para ela. O rótulo da seção repete o `rotulo` do cabeçalho e leva o número dela (01, 02...). Dentro da seção: parágrafos (com link e ênfase; nada de lista, citação, imagem nem `###`) e os blocos `pontos` e `metodo`. Seção vazia é recusada.
- `pontos`. Uma lista YAML, cada item com `nome`, `texto` e **um** de `rotulo` ou `numero` (todos os itens do mesmo tipo). Com `rotulo` sai a lista dos quatro pilares da página inicial (`.pilares`), com `numero` a das etapas (`.etapas`).
- `metodo`. Sem campo. O desenho 20/50 da página inicial, com "7 de 20 trilhas", "21% da meta" e "Valores de exemplo.". Um por página. O parágrafo que vem depois dele na seção fica ao lado.
- `cadastro` (obrigatório, um, o último). `frase` (obrigatório) e `aviso` (opcional, o texto legal, visível abaixo do botão). A seção do fim leva `id="cadastro"`.
- Se há `perguntas`, a seção "Perguntas frequentes" entra sozinha antes do `cadastro`, com o desenho do `#faq` da página inicial (a primeira pergunta aberta).

Os blocos `abertura`, `pontos`, `metodo` e `cadastro` são recusados fora do modelo de produto ("o bloco <nome> só vale na página de produto (modelo: produto)."), e `conta`, `acao`, `tabela`, `rivool`, `destinos` e `destinos-frases` são recusados nele ("o bloco <nome> não vale na página de produto."). O bloco `acao` do PRD 9 não existe aqui: o modelo fecha no `cadastro`.

O arquivo completo, a Assinatura, está em `_testes/exemplo/produto-exemplo.md` (só para teste, nunca vai para `_paginas/`). A forma:

````
---
modelo: produto
titulo: Projeto 2050, 20 trilhas e um plano para se aposentar
slug: assinatura
trilha: Assinatura
rotulo: Projeto 2050 · assinatura
h1_forte: 20 trilhas e um plano
h1_virada: para se aposentar até 2050.
selo: R$ 149 por mês · abre em breve
botao: Entrar na lista de espera
colagem: col-plano-de-voo
cadastro: lista
descricao: 20 trilhas, um Plano de Voo até 2050 e uma comunidade para planejar a aposentadoria em dólar. Assinatura do Tiago Piassum, R$ 149 por mês.
publicado: 2026-12-01
atualizado: 2026-12-01
revisao: trimestral
perguntas:
  - pergunta: Preciso fazer o simulador antes?
    resposta: Não é obrigatório, mas é por onde o plano começa.
---

```abertura
texto: O Projeto 2050 é a assinatura do Tiago Piassum para quem quer chegar a 2050 com a vida paga pelo próprio patrimônio.
```

## O que é o | Projeto 2050?

Texto da seção, com o [simulador gratuito](/#sim).

## O que vem | na assinatura

```pontos
- rotulo: Aprender
  nome: Academia 2050
  texto: 20 trilhas com aulas curtas em vídeo.
```

## Como você mede | o avanço?

```metodo
```

O texto que fica ao lado do desenho.

## O que o Projeto 2050 | não faz {papel}

Texto da seção.

```cadastro
frase: Quem está na lista recebe o aviso primeiro.
aviso: Conteúdo educativo. Não é recomendação de investimento.
```
````

**O que a página carrega.** `css/site.css` e `css/produto.css` (só o que as páginas de produto têm de novo: trilha, abertura, seções), o `<dialog id="dlg">` e o `#toast` como na página inicial, e os três scripts `/js/movimento.js` (no começo do `<body>`), `/js/config.js` e `/js/cadastro.js` (no fim), na ordem da página inicial. Os dados estruturados são `WebPage`, `BreadcrumbList`, o `Person` do Tiago e `FAQPage` quando há perguntas; nunca `Product`, `Offer` nem `Service`.

**CSS copiado do `index.html`.** A janela (`.dlg`, `.campo`, `.check`, `.erro`, `.toast`), os blocos (`.duo`, `.metodo`, `.pilares`, `.etapas`, o quadro `.cartao-v`) e o movimento de entrada (`.mov .rev` e o que depende dele) estão no fim do `css/site.css`, numa seção que abre com o comentário "páginas de produto: regras copiadas do index.html". Cada regra é igual a uma do `<style>` do `index.html`, e o teste `test_14_6` as compara e diz qual regra mudou (ele pega regra alterada e regra nova com o mesmo seletor; regra apagada do `site.css` ele não pega). Para mudar uma delas, muda-se no `index.html` e copia-se para lá. O movimento só vale onde `js/movimento.js` põe a classe `mov` no `<html>`: o blog e as páginas do PRD 9 não o carregam, e por isso não precisam de nenhuma classe a mais. Com `prefers-reduced-motion` ligado a página fica parada (com `?movimento=1` no endereço se vê o movimento).

## Os scripts comuns e a versão deles

`js/config.js`, `js/cadastro.js` e `js/movimento.js` são carregados pela página inicial e pelas páginas de produto. Duas regras, as duas com teste (`ScriptsComuns` em `testa_gerador.py`):

- Toda página que carrega `cadastro.js` precisa ter `<dialog id="dlg">`, `#dlg-c` e `#toast`.
- O caminho é `/js/<nome>.js?v=<8 caracteres>`, em toda página, e o `?v=` é o começo do sha256 do arquivo (com fim de linha LF). O motivo é que o GitHub Pages guarda arquivo em cache por 10 minutos, e um HTML novo com um `.js` velho derrubaria a página. O gerador carimba o `?v=` nas páginas que escreve. O `index.html` não é gerado: **quem mexe num arquivo de `js/` atualiza o `?v=` dele no `index.html` à mão** e roda o gerador de novo. O teste falha enquanto o `?v=` e o arquivo não batem. Para ver o valor: `python -c "import hashlib; print(hashlib.sha256(open('js/cadastro.js','rb').read().replace(b'\r\n', b'\n')).hexdigest()[:8])"`.

## O que o gerador recusa

Cada recusa sai como `_artigos/<slug>.md: <mensagem>` (ou `_paginas/<slug>.md: <mensagem>`, para página própria), com a mensagem fixa de cada código. Para página valem E1, E2 (o slug que não é o nome do arquivo sai como "o slug <slug> não é o nome do arquivo"), E5, E6 (o bloco `destinos` ou `destinos-frases` com campo aponta para a seção 8.2 do PRD 9), E7, E8, T1 a T7 e P1; E3, E4 e E9 só valem para artigo (a página não tem categoria nem capa, e o endereço dela é guardado pela trava da pasta com marca sem arquivo).

| # | O que recusa |
|---|---|
| E1 | Campo obrigatório ausente, ou data fora de AAAA-MM-DD (também `mudanca` quando `atualizado` é depois de `publicado`, `atualizado` antes de `publicado`, e `tipo` ou `revisao` fora de `pergunta` ou `guia` e `trimestral` ou `anual`) |
| E2 | `slug` diferente do nome do arquivo, ou fora de `a-z`, `0-9` e hífen |
| E3 | `categoria` fora das cinco |
| E4 | Um `/blog/<slug>/` do `sitemap.xml` atual sumiu |
| E5 | `#` ou `####` no corpo, HTML cru, tabela em barras, bloco com nome que não existe |
| E6 | Blocos `conta`, `acao` ou `tabela` fora da regra |
| E7 | Mais de um bloco `rivool`, ou `rivool.finance` fora dele |
| E8 | Link, imagem ou fonte que não leva a uma página do site: relativo, para página ou âncora que não existe, para pasta que o site não publica (nome com `_`), para o próprio site com endereço absoluto, fonte fora de `https://`, imagem fora de `/img/blog/` |
| E9 | Capa ausente |
| P1 | Só página (a de produto tem as mesmas faixas, a lista de `cadastro` e as regras de "Como entra uma página de produto"): título, trilha, descrição ou resposta fora da faixa; perguntas fora de nenhuma ou de 3 a 6; `continue` fora da forma de lista de slugs, com slug repetido ou que não é um artigo; slug de artigo, de pasta ou arquivo da raiz, ou começando com `_` ou ponto; valor em dólar (`US$ N` ou `N dólares`) que a tabela de destinos não gera, na página que tem `destinos` |
| T1 a T7 | Travessão; dois-pontos; promessa; "para sempre"; "66 países"; "tu" e afins; primeira pessoa fora de título de seção, pergunta e citação |

Tamanhos e formas (caracteres do título, palavras da resposta, número de perguntas) ficam com o conferidor do texto, fora do gerador. A exceção são as páginas próprias: o conferidor da skill só lê `_artigos/`, e por isso o gerador confere as faixas da página (P1, abaixo).

Os avisos não barram e saem no fim da geração, para artigos e páginas: **revisão vencida** (`atualizado` há mais de 92 dias com `revisao: trimestral`, ou 365 com `anual`) e **premissa do simulador mudou** (o `data-premissas` da página já gerada difere do atual).

## O que é gerado e vai para o repositório

- `blog/index.html`, `blog/<slug>/index.html`, e, quando há mais de nove artigos, `blog/pagina/<n>/index.html`;
- `blog/categoria/<slug>/index.html`, a partir do nono artigo (os filtros do índice nascem junto);
- `<slug>/index.html` de cada arquivo de `_paginas/` (o gerador escreve e atualiza; não apaga);
- `sitemap.xml`, com a página inicial (`lastmod` igual ao `dateModified` do `index.html`), a política (quando `CONFIG.POLITICA_URL` tem valor), as páginas próprias, o índice, as categorias e cada artigo (`lastmod` igual a `atualizado`);
- `llms.txt`, com a parte escrita à mão de `_modelos/llms.txt` e uma linha por endereço do `sitemap.xml`: a `descricao` de cada página, a `resposta` de cada artigo e a primeira frase de cada categoria.

O gerador é dono de `blog/`, do `sitemap.xml` e do `llms.txt`, e das pastas das páginas só enquanto o arquivo delas existe em `_paginas/`. Ele recusa o `index.html` sem o `dateModified` no bloco de dados estruturados. A página inicial tem o item "Blog" no menu (o sétimo) e no rodapé, e o blog usa o menu dela. Nunca escreve o `index.html`, o `robots.txt`, o `404.html`, `css/`, `img/`, `_artigos/` nem `_paginas/`. Com zero artigos não há `blog/`.

`css/site.css` é o estilo comum, extraído do `<style>` do `index.html` em 29/11/2026. `css/blog.css` tem só o que o blog tem de novo, com os dois tokens novos (`--t-h1` e `--t-h2`). O teste `test_15_1_03` compara os tokens do `:root` (e o de `@media (min-width:760px)`) do `index.html` com os do `css/site.css` e diz qual mudou e de que lado.

## Onde o blog segue a página inicial

O `index.html` manda. O `css/site.css` é extraído do `<style>` dele (menu, rodapé, títulos e o resto do que o blog usa) e o `_modelos/rodape.html` usa as mesmas classes (`rodape-t` no título do rodapé). Quando o estilo da página inicial mudar, a extração acompanha. O teste `test_15_1_03` compara os tokens e o `test_15_1_03d` confere que o corte do `@media` do menu (hoje 1.220 px, medido com sete itens) é o mesmo nos dois.

O gerador lê do `index.html` o menu (`nav.menu`), as colagens dos cartões de produto (`.cartao-v`), os links das redes e o aviso legal do rodapé (`footer.rodape`), o ano, o `PAISES` e o `dateModified`, e do `js/config.js`, o `CONFIG`. Se a marcação dessas partes mudar de forma, o gerador diz qual parte não achou (recusa em `index.html`). Os links do fim do rodapé (Dados, Dolarização e Blog) ficam fixos em `rodape_html`, e um teste confere que batem com os de `.rodape-fim` do `index.html`: link novo ali pede a mesma mudança no gerador.

## Antes do merge

O artigo de exemplo do contrato (`quanto-comprar-de-dolar-por-mes`) saiu de `_artigos/` e de `img/blog/` quando o primeiro artigo aprovado entrou. A cópia que os testes do gerador usam fica em `_testes/exemplo/` e não é publicada.

Como entra um artigo novo:

```
# pôr o artigo em _artigos/<slug>.md e as capas em img/blog/<slug>.jpg e <slug>-640.jpg
python -X utf8 _ferramentas/gerar_blog.py
python -X utf8 -m unittest discover _testes
node _testes/testa-pagina.js
node _testes/testa-base-seo.js
```

O gerador reescreve o mapa do site inteiro, e o resultado final tem de ser o que ele produz (rodar de novo não muda byte). O endereço de um artigo publicado não muda: a trava E4 recusa se o `sitemap.xml` ainda listar um endereço que sumiu. Sem nenhum artigo, o `test_15_1_12b` falha de propósito enquanto o `index.html` tiver o link "Blog": o link e o primeiro artigo entram juntos.

Antes de qualquer PR: rodar o gerador, os testes e conferir no navegador, em 1.280 e 390 px, que a página inicial abre sem erro, que o menu de sete itens cabe inteiro em 1.280 px e que o botão "Fazer meu planejamento global" do artigo chega a `/?utm_source=blog&utm_medium=artigo&utm_campaign=<slug>#sim`. Se alguém fizer o merge sem rodar o gerador, o site publica o HTML velho.
