# O gerador do blog do Projeto 2050

Transforma cada artigo em Markdown (`_artigos/<slug>.md`) numa página pronta em `blog/`, e escreve o `sitemap.xml`. Este arquivo registra o contrato do gerador: o formato do artigo, o que ele recusa e o que ele escreve.

## Como rodar

```
pip install -r _ferramentas/requisitos.txt
python -X utf8 _ferramentas/gerar_blog.py
python -X utf8 -m unittest discover _testes
node _testes/testa-base-seo.js
```

O gerador sai com código 1 e **não escreve nada** quando há recusa. Rodar duas vezes seguidas não muda nenhum arquivo na segunda. A fonte e o gerado entram juntos no mesmo commit, porque o GitHub Pages publica a branch como está.

As bibliotecas são Markdown, PyYAML e Pillow, nas versões de `requisitos.txt`. O teste também passa com as versões mais novas que já estavam instaladas na máquina (Markdown 3.11, PyYAML 6.0.3, Pillow 12.3).

## Como entra um artigo novo

1. Escrever `_artigos/<slug>.md` (cabeçalho YAML entre duas linhas `---`, corpo em Markdown, blocos `conta`, `acao`, `tabela` e `rivool`). O arquivo `_artigos/quanto-comprar-de-dolar-por-mes.md` é o modelo.
2. Pôr a capa em `img/blog/<slug>.jpg` (1.200 por 675) e `img/blog/<slug>-640.jpg`, que chegam prontas. Imagens do corpo vão em `img/blog/<slug>/<nome>.jpg`.
3. Rodar o gerador e os testes. Se houver recusa, ela diz o arquivo e o motivo, e quem escreveu corrige.
4. Commitar o artigo, as capas e o gerado (`blog/` e `sitemap.xml`) juntos.

O bloco `conta` não leva número escrito: o gerador calcula o bloco inteiro a partir de `destino`, `custo` e `anos`, com as constantes que lê do `index.html` (`CONFIG.CAMBIO`, `PPC`, `RETORNO_REAL_ANO`, `RETIRADA_MES` e o nível de preços de `PAISES`). O número escrito à mão no texto é do redator e se revê pelo aviso de premissa (abaixo).

## O que o gerador recusa

Cada recusa sai como `_artigos/<slug>.md: <mensagem>`, com a mensagem fixa de cada código.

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
| T1 a T7 | Travessão; dois-pontos; promessa; "para sempre"; "66 países"; "tu" e afins; primeira pessoa fora de título de seção, pergunta e citação |

Tamanhos e formas (caracteres do título, palavras da resposta, número de perguntas) ficam com o conferidor do texto, fora do gerador.

Os avisos não barram e saem no fim da geração: **revisão vencida** (`atualizado` há mais de 92 dias com `revisao: trimestral`, ou 365 com `anual`) e **premissa do simulador mudou** (o `data-premissas` da página já gerada difere do atual).

## O que é gerado e vai para o repositório

- `blog/index.html`, `blog/<slug>/index.html`, e, quando há mais de nove artigos, `blog/pagina/<n>/index.html`;
- `blog/categoria/<slug>/index.html`, a partir do nono artigo (os filtros do índice nascem junto);
- `sitemap.xml`, com a página inicial (`lastmod` igual ao `dateModified` do `index.html`), a política (quando `CONFIG.POLITICA_URL` tem valor), o índice, as categorias e cada artigo (`lastmod` igual a `atualizado`).

O gerador é dono de `blog/` e do `sitemap.xml`. Nunca escreve o `index.html`, o `robots.txt`, o `404.html`, `css/`, `img/` nem `_artigos/`. Com zero artigos não há `blog/`.

`css/site.css` é o estilo comum, extraído do `<style>` do `index.html` em 29/11/2026. `css/blog.css` tem só o que o blog tem de novo, com os dois tokens novos (`--t-h1` e `--t-h2`). O teste `test_15_1_03` compara os tokens do `:root` (e o de `@media (min-width:760px)`) do `index.html` com os do `css/site.css` e diz qual mudou e de que lado.

## O que falta na página inicial

O `index.html` **não foi alterado** nesta branch (outra branch mexe nele, o PRD 7). Estas são as mudanças desta página para a junção das duas branches, à mão, no PR do blog:

1. **Menu.** Depois dos itens do PRD 7, `<a href="/blog/"><span>Blog</span><sup>07</sup></a>` (o número é o do item, 05 enquanto o menu tem quatro itens). O gerador acrescenta o item "Blog" no blog enquanto a página inicial não o tem, e usa o dela quando ela passar a ter. Medir de novo a largura em que o menu aparece com o item a mais (regra do PRD 7: a menor em que tudo cabe numa linha) e igualar o `@media (min-width:980px)` do `.menu` no `css/site.css`. Medido em 29/11/2026 no blog com os seis itens do PRD 7 mais o "Blog", o menu cabe numa linha a partir de cerca de 1.300 px; entre 980 e 1.299 px, com o `css/site.css` como está, ele quebraria linha. O teste 16 da página inicial passa a aceitar o item "Blog" com `href` `/blog/`.
2. **Rodapé.** Em `.rodape-fim`, antes de "Política de privacidade", `<a href="/blog/">Blog</a>`.
3. **`dateModified`.** A data do bloco de dados estruturados do `index.html` passa à data do PR. Enquanto a página inicial não tiver esse bloco, o gerador mantém o `lastmod` da página inicial que o `sitemap.xml` já tem e imprime um aviso a cada geração (não barra).

Dois pontos de encaixe com o PRD 7 a conferir na junção:

- O título do rodapé ("Conecte-se comigo! Diga oi nas redes.") é um `<p class="rodape-h">` no blog, e o `css/site.css` estiliza `.rodape h2` e `.rodape .rodape-h` do mesmo jeito. Se o PRD 7 der outra classe ao `<p>` do rodapé, o seletor do `css/site.css` e o `_modelos/rodape.html` acompanham.
- O gerador lê do `index.html` o menu (`nav.menu`), os links das redes e o aviso legal do rodapé (`footer.rodape`), o ano, o `CONFIG`, o `PAISES` e o `dateModified`. Se a marcação dessas partes mudar de forma, o gerador diz qual parte não achou (recusa em `index.html`).

## Antes do merge

**O artigo `quanto-comprar-de-dolar-por-mes` é exemplo e não está aprovado para ir ao ar.** Ele existe para provar o gerador e servir de modelo. A regra é um PR por artigo, aprovado pelo print de 390 px; o primeiro PR leva a estrutura com o primeiro artigo aprovado, para o link "Blog" nunca abrir página vazia.

Para tirar o artigo de exemplo antes do merge:

```
git rm _artigos/quanto-comprar-de-dolar-por-mes.md img/blog/quanto-comprar-de-dolar-por-mes.jpg img/blog/quanto-comprar-de-dolar-por-mes-640.jpg
git checkout origin/leonardo/seo-base -- sitemap.xml   # a versão sem o artigo (a trava E4 recusa se o mapa ainda listar um artigo que sumiu)
python -X utf8 _ferramentas/gerar_blog.py      # com zero artigos apaga o blog/ e deixa só a página inicial no sitemap.xml
python -X utf8 -m unittest discover _testes
```

Com zero artigos, não pode haver o link "Blog" no `index.html` (teste `test_15_1_12`). Se as três linhas da seção acima já tiverem entrado, o primeiro artigo aprovado tem de entrar junto.

**Depois da junção com a página inicial**, o caminho alternativo do `dateModified` (o `lastmod` do `sitemap.xml`, com o aviso acima) sai do gerador: sem o `dateModified` no `index.html`, o gerador volta a recusar com `index.html: não achei o dateModified...`.

Antes de qualquer PR: rodar o gerador, os testes (`_testes/testa_gerador.py` e `_testes/testa-base-seo.js`) e conferir no navegador, em 1.280 e 390 px, que a página inicial abre sem erro e que o botão "Fazer meu planejamento global" do artigo chega a `/?utm_source=blog&utm_medium=artigo&utm_campaign=<slug>#sim`. Se alguém fizer o merge sem rodar o gerador, o site publica o HTML velho.
