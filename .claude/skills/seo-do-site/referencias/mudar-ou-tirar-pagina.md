# Mudar o endereço de uma página, ou tirá-la do ar

**Regra: nunca mude nem apague o endereço de uma página no ar sem deixar o caminho de volta.** O buscador, os links de fora, as bios e as respostas de
IA guardam o endereço antigo. Se ele passa a dar 404 sem aviso, o sinal da página se perde e a volta leva semanas. Este é o assunto que mais custa errar.

O GitHub Pages **não tem redirecionamento 301 do servidor**. O que se faz é uma página no endereço antigo que diz ao buscador onde está a nova. É um
sinal mais fraco que o 301, e por isso **a página antiga fica no ar para sempre** (ou até que o Search Console mostre que o novo endereço herdou a posição e
nada mais aponte para o antigo).

## 1. A primeira pergunta: precisa mudar?

- **Artigo: o endereço não muda.** O gerador recusa (trava E4) quando um `/blog/<slug>/` do sitemap atual some. Se a busca-alvo mudou, mude o título, o
  resumo e o texto, nunca o slug. Se for mesmo indispensável trocar ou tirar um artigo, é uma mudança de código no gerador e uma decisão de quem manda
  no site: **pare e peça**, não contorne a trava.
- **Página própria** (`/dados/`, `/dolarizar-patrimonio/`) **e página de produto** (`/assinatura/`, `/consultoria-global/`, `/jovem-2050/`): o endereço também não muda, pelo mesmo motivo. Só se houver razão forte (o nome engana, a
  busca principal é outra). Mude o título e a descrição antes de pensar em mudar o endereço.
- Página **nova** com endereço errado que **ainda não foi ao ar** (não está na `main`): corrija o slug e pronto, sem redirecionamento.

## 2. Trocar o endereço de uma página própria (ou de produto)

Vale o mesmo para a página de produto, que também é `_paginas/<slug>.md`. Além dos pontos da lista abaixo, procure o endereço antigo nos links dos
cartões de produto e do rodapé do `index.html` e em `_modelos/rodape.html` (o rodapé das páginas geradas), que citam as três páginas.

Faça tudo no mesmo commit, e confira antes de abrir o PR. O roteiro foi testado numa cópia do repositório: o gerador aceita o resultado, a segunda geração não
muda nada e os testes passam.

1. **Crie a página no endereço novo**: `git mv _paginas/<antigo>.md _paginas/<novo>.md` e troque `slug:` para `<novo>` (igual ao nome do arquivo; o gerador
   recusa nome reservado, nome de pasta da raiz, nome de artigo e slug que começa por `_` ou ponto).
2. **Troque o endereço em todo lugar que o cita**: `grep -rn "/<antigo>/" index.html _artigos _paginas _ferramentas _testes`. Os pontos conhecidos são o
   rodapé e o menu da página inicial, o `_modelos/rodape.html` (os links das colunas do rodapé das páginas geradas são fixos lá, e um teste confere que batem com o `index.html`),
   os artigos que linkam para a página, o campo `continue` de outras páginas e os testes que citam o endereço.
3. **Apague a pasta gerada do endereço antigo** (`rm -r <antigo>/`). O gerador não apaga pasta fora de `blog/`, e a pasta antiga **com a marca** `gerado-por`
   faria o gerador parar com "a página /<antigo>/ não tem mais arquivo em _paginas".
4. **Escreva à mão a página de redirecionamento** em `<antigo>/index.html`, **sem a marca do gerador**:

   ```html
   <!doctype html>
   <html lang="pt-BR">
   <head>
   <meta charset="utf-8">
   <meta name="viewport" content="width=device-width, initial-scale=1">
   <title>Esta página mudou de endereço | Projeto 2050</title>
   <link rel="canonical" href="https://www.projeto2050.com/<novo>/">
   <meta http-equiv="refresh" content="0; url=https://www.projeto2050.com/<novo>/">
   </head>
   <body>
   <p>Esta página mudou para <a href="https://www.projeto2050.com/<novo>/">https://www.projeto2050.com/<novo>/</a>.</p>
   </body>
   </html>
   ```

   - **Canonical e `refresh` para o endereço novo, completos, com `www` e barra no fim.** O Google trata o `refresh` de 0 segundo como redirecionamento
     e o canonical reforça. Não ponha `noindex` (sinal contrário ao canonical) e não ponha texto da página antiga (duplicaria o novo).
   - O link visível é para quem o navegador não redireciona.
   - **Não vai ao sitemap.** O gerador monta o sitemap só das páginas de `_paginas/` e dos artigos, então o antigo sai e o novo entra sozinho.
5. **Rode o gerador duas vezes** (a segunda não muda nada), `node _testes/testa-base-seo.js`, `node _testes/testa-pagina.js` e
   `python -X utf8 -m unittest discover _testes`. O roteiro do navegador abre o endereço novo (ele está no sitemap); abra o antigo à mão ou com `curl`.
6. **Depois do merge**: `curl -s https://www.projeto2050.com/<antigo>/ | head` mostra o redirecionamento; no Search Console, inspecione o endereço
   antigo e o novo e peça a indexação do **novo**; envie o sitemap de novo (`rotina.md`). Atualize os links de fora que estavam sob controle do dono do site
   (bios, descrição de vídeos, artigos externos) para o endereço novo.
7. **Anote** a data da troca. Em 4 semanas, olhe o Search Console: se o endereço novo recebe impressão e o antigo não, a transferência terminou, mas a
   página antiga continua no lugar.

## 3. Tirar uma página própria (ou de produto) do ar

Tirar é à mão (o gerador não apaga nada fora de `blog/`, para não apagar o que não é dele). É raro; decida antes se há um endereço que a substitui.

1. Apague `_paginas/<slug>.md`.
2. Apague a pasta `<slug>/`.
3. **Tire todo link para ela**: o menu e o rodapé da inicial, o `_modelos/rodape.html`, os artigos, o campo `continue` das outras páginas. Sem isso o gerador
   recusa (link quebrado, trava E8).
4. **Há uma página que a substitui?** Então deixe no lugar da pasta a página de redirecionamento da seção 2, apontando para ela. **Não há?** Deixe dar 404:
   a `404.html` já é a página de erro, e o Google tira a página do índice em semanas. Não faça redirecionamento para a página inicial só para "guardar" o sinal
   (o Google trata como erro leve).
5. Rode o gerador duas vezes e os testes. O sitemap perde o endereço sozinho.
6. Depois do merge: envie o sitemap de novo. A ferramenta de remoção do Search Console só se usa quando um conteúdo errado precisa sumir **agora** (ela é temporária
   e não substitui o 404).

**Artigo não se tira por este roteiro.** O gerador apagaria `blog/<slug>/` sozinho se o arquivo saísse de `_artigos/`, mas a trava E4 recusa porque o endereço está no sitemap.
Tirar artigo é decisão de quem manda no site e mexe no gerador: não improvise.

## 4. Mudar uma imagem de endereço

Imagem em uso (capa, prévia, imagem do corpo) não muda de nome: o WhatsApp, o LinkedIn e o Google Imagens guardam o endereço. Se precisa trocar o arquivo,
mantenha o nome e o formato e troque o conteúdo, e peça a nova leitura da prévia nas ferramentas de depuração de compartilhamento. Se o nome muda, atualize
todas as referências (`grep -rn "<nome-antigo>" .`) e deixe o arquivo antigo no lugar.

## 5. O que nunca fazer

- Apagar a pasta de uma página publicada sem tirar os links e sem o plano do 404 ou do redirecionamento.
- Trocar o slug de um artigo publicado.
- Colocar `noindex` na página de redirecionamento, ou deixá-la no sitemap.
- Redirecionar tudo para a página inicial.
- Mexer no `CNAME`. Mudar de domínio é outro assunto (alteração de endereço no Search Console, redirecionamento do DNS) e não é tarefa desta skill.
