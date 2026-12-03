# Dados estruturados (JSON-LD)

O site usa um só bloco `<script type="application/ld+json">` por página, no `<head>`, com um `@graph`. Ele descreve para as máquinas quem é quem e o que a
página é. **Não é fonte de destaque no Google** (o resultado enriquecido de perguntas foi desligado em maio de 2026, e o Google diz que nenhum dado
estruturado é exigido para o resumo de IA). É descrição legível por máquina, e **tem de dizer exatamente o que o texto visível diz**.

## 1. Os nós de cada tipo de página

| Página | Nós do `@graph` | Quem escreve |
|---|---|---|
| Inicial (`index.html`) | `WebSite`, `WebPage`, `Organization` (Projeto 2050), `Person` (Tiago), `Organization` (Rivool), `Organization` (Marco), `WebApplication` (o simulador), `Service` (a consultoria), `Book` (o livro), `FAQPage` | À mão no `index.html`, estático. O `FAQPage` é regerado por `node _ferramentas/gerar_dados_estruturados.js` |
| Artigo | `BlogPosting` (com o `Person` do autor dentro e a `publisher`), `Organization` (Rivool), `BreadcrumbList`, `FAQPage` quando há `perguntas` | O gerador, do cabeçalho do artigo |
| Página própria | `WebPage` (com o `Person` como autor), `BreadcrumbList` (Início e a página), `FAQPage` quando há `perguntas`; **`Dataset` só em `/dados/`** | O gerador |
| Índice, categoria, política, 404 | Nenhum | |

**Quando cada nó entra**

- `BlogPosting`: todo artigo. `headline` é o `titulo`, `description` o `resumo`, `image` a capa com largura e altura reais, `datePublished` e `dateModified` os
  campos `publicado` e `atualizado`, `articleSection` o nome da categoria, `author` o `Person` do Tiago, `inLanguage` `pt-BR`.
- `BreadcrumbList`: toda página fora a inicial. Artigo: Início, Blog, a categoria (quando há páginas de categoria, e há desde o nono artigo) e o artigo. Página
  própria: Início e a página. O último item vai sem endereço.
- `FAQPage`: só quando há `perguntas`, e o texto de cada `Question` e `Answer` é **igual** ao visível.
- `Person` (Tiago): `@id` `https://www.projeto2050.com/#tiago`, nome completo `Tiago Piassum Theodoro`, `alternateName` `Tiago Piassum`, cargo, formação,
  `worksFor` apontando para a Rivool, `knowsAbout`, e `sameAs` com os perfis oficiais. **Igual em toda página**, menos o `image` (a foto do Tiago do #sobre, endereço completo), que só a inicial leva.
- `Organization` (Projeto 2050): `@id` `https://www.projeto2050.com/#projeto2050`, `name` "Projeto 2050" e `alternateName` "2050 Wealth" (também no `publisher` do artigo). Ver `tecnico.md`, seção 11.
- `Organization` (Rivool): `@id` `https://www.projeto2050.com/#rivool`, descrita como `texto.md` manda. Igual em toda página que a tem.
- `Dataset` (`/dados/`): nome, descrição, `creator`, `temporalCoverage`, `spatialCoverage` (o número de destinos, da contagem de `PAISES`), `isBasedOn` (os dois
  endereços das fontes), `dateModified`. **Sem `license`**: a CC BY 4.0 é a dos dados de origem e vai no texto.
- `WebApplication`, `Service`, `Book`, `WebSite`: só na inicial, porque são o que a inicial é e vende.

## 2. Regras

1. **Igual ao visível.** O que está no JSON-LD aparece na página, com as mesmas palavras. Dado estruturado que diz uma coisa e o texto outra faz o buscador
   desconfiar da página toda. Os testes `testa-pagina.js` (12 e 13) e `testa_gerador.py` (`test_15_1_05`, `test_15_1_p12`) conferem as perguntas e os nós.
2. **Todo `@id` e `url` com `https://www.projeto2050.com/`**, com `www`. Mesmo `@id` para a mesma entidade em todas as páginas, para o buscador ligar tudo.
3. **Datas reais**: `dateModified` é o `atualizado`; a da inicial é a do `lastmod` do sitemap.
4. **Nada inventado.** Nenhum `AggregateRating`, `Review`, `Product`, preço, prêmio, cobertura de imprensa ou credencial que não esteja na página e com fonte.
   Sem dado, sem nó.
5. **O JSON tem de abrir.** `<` dentro de um texto sai como `<` (o gerador faz). Texto com aspas ou barras só pelo gerador ou por `json.dumps`, nunca colado à mão.
6. **Um bloco por página.** Dois blocos com a mesma entidade duplicam.
7. **Descrição da Rivool e `knowsAbout` do Tiago acompanham `texto.md`**: mudou a forma de dizer a Rivool, muda no `index.html` e em `nos_do_site()` do gerador, e os dois ficam iguais.
8. **Página inicial**: depois de mexer nas perguntas, `node _ferramentas/gerar_dados_estruturados.js` e `node _testes/testa-pagina.js`.

## 3. Como validar

1. **Local, sem rede**: `node _testes/testa-pagina.js` (inicial) e `python -X utf8 -m unittest discover _testes` (artigos e páginas); o `roteiro_navegador.py`
   abre cada JSON-LD e acusa o que não é JSON.
2. **No ar**: o Teste de Resultados Avançados do Google (https://search.google.com/test/rich-results), que renderiza a página, e o validador do schema.org
   (https://validator.schema.org/). Cole o endereço do ar. Não valide por `curl`.
3. Aviso do Search Console em "Melhorias" (por exemplo "campo ausente") é lido na rotina mensal (`rotina.md`).
