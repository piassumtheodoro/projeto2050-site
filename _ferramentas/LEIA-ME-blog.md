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

O gerador é dono de `blog/` e do `sitemap.xml`. Ele recusa o `index.html` sem o `dateModified` no bloco de dados estruturados. A página inicial tem o item "Blog" no menu (o sétimo) e no rodapé, e o blog usa o menu dela. Nunca escreve o `index.html`, o `robots.txt`, o `404.html`, `css/`, `img/` nem `_artigos/`. Com zero artigos não há `blog/`.

`css/site.css` é o estilo comum, extraído do `<style>` do `index.html` em 29/11/2026. `css/blog.css` tem só o que o blog tem de novo, com os dois tokens novos (`--t-h1` e `--t-h2`). O teste `test_15_1_03` compara os tokens do `:root` (e o de `@media (min-width:760px)`) do `index.html` com os do `css/site.css` e diz qual mudou e de que lado.

## Onde o blog segue a página inicial

O `index.html` manda. O `css/site.css` é extraído do `<style>` dele (menu, rodapé, títulos e o resto do que o blog usa) e o `_modelos/rodape.html` usa as mesmas classes (`rodape-t` no título do rodapé). Quando o estilo da página inicial mudar, a extração acompanha. O teste `test_15_1_03` compara os tokens e o `test_15_1_03d` confere que o corte do `@media` do menu (hoje 1.220 px, medido com sete itens) é o mesmo nos dois.

O gerador lê do `index.html` o menu (`nav.menu`), os links das redes e o aviso legal do rodapé (`footer.rodape`), o ano, o `CONFIG`, o `PAISES` e o `dateModified`. Se a marcação dessas partes mudar de forma, o gerador diz qual parte não achou (recusa em `index.html`).

## Antes do merge

**O artigo `quanto-comprar-de-dolar-por-mes` é exemplo e não está aprovado para ir ao ar.** Ele está em `_artigos/` e em `img/blog/` para o `blog/` gerado ter uma página, mas os testes do gerador não dependem dele: usam a cópia em `_testes/exemplo/`. A regra é um PR por artigo, aprovado pelo print de 390 px; o primeiro PR leva a estrutura com o primeiro artigo aprovado, para o link "Blog" (menu e rodapé do `index.html`) nunca abrir página vazia.

Para trocar o exemplo pelo primeiro artigo aprovado:

```
git rm _artigos/quanto-comprar-de-dolar-por-mes.md img/blog/quanto-comprar-de-dolar-por-mes.jpg img/blog/quanto-comprar-de-dolar-por-mes-640.jpg
# pôr o artigo em _artigos/<slug>.md e as capas em img/blog/<slug>.jpg e <slug>-640.jpg
# tirar do sitemap.xml as entradas /blog/ do exemplo: a trava E4 recusa se o mapa ainda listar um endereço que sumiu
python -X utf8 _ferramentas/gerar_blog.py
python -X utf8 -m unittest discover _testes
node _testes/testa-pagina.js
node _testes/testa-base-seo.js
```

O gerador reescreve o mapa inteiro, e o resultado final tem de ser o que ele produz (rodar de novo não muda byte). Sem nenhum artigo, o `test_15_1_12b` falha de propósito enquanto o `index.html` tiver o link "Blog": o link e o primeiro artigo entram juntos.

Antes de qualquer PR: rodar o gerador, os testes e conferir no navegador, em 1.280 e 390 px, que a página inicial abre sem erro, que o menu de sete itens cabe inteiro em 1.280 px e que o botão "Fazer meu planejamento global" do artigo chega a `/?utm_source=blog&utm_medium=artigo&utm_campaign=<slug>#sim`. Se alguém fizer o merge sem rodar o gerador, o site publica o HTML velho.
