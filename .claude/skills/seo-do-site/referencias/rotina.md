# Rotina: depois do merge, todo mês, todo trimestre, todo ano

SEO não termina no merge. Sem a leitura do Search Console, qualquer trabalho é feito às cegas, e o texto envelhece sem ninguém ver. Esta rotina é manual, feita por quem tem
acesso às contas. **O agente não cria conta, não verifica propriedade e não mexe em DNS**: ele diz o que fazer e confere o que dá para conferir sem login.

## 1. Depois de cada merge que muda conteúdo

1. **Espere o Pages publicar** e confira no ar (`conferencia.md`, seção 2).
2. **Search Console** (a propriedade é de **domínio**, `projeto2050.com`, verificada por registro TXT no DNS: **o registro nunca se remove**, ou a verificação cai):
   - **Sitemaps**: se o sitemap mudou (página ou artigo novo, endereço trocado), reenvie `sitemap.xml`. O status tem de ficar "Êxito", e o número de páginas descobertas, igual ao do arquivo.
   - **Inspeção de URL**: cole o endereço **novo ou muito mudado**, veja "A URL está no Google?", o **canonical escolhido pelo Google** (tem de ser o seu) e clique em "Solicitar indexação".
     A cota é pequena (algumas dezenas por dia): peça só para a página nova ou muito mudada, não para o site inteiro.
3. **Bing Webmaster Tools** (importado do Search Console): reenvie o sitemap e use "Enviar URLs" para a página nova. O Bing alimenta o Copilot e, por tabela, outros assistentes. O IndexNow (arquivo de chave
   na raiz e uma chamada por endereço) também cabe no Pages, mas não está instalado: só vale instalar se o Bing demorar a indexar.
4. **Links de fora**: o que o dono do site controla (bios das redes, descrição de vídeo, links da Rivool para o site) usa `https://www.projeto2050.com/...`, com origem marcada
   (`?utm_source=<rede>&utm_medium=bio`). Se o endereço de uma página mudou, atualize-os.
5. **Prévia de compartilhamento**: se a imagem de prévia mudou, peça a nova leitura no depurador de compartilhamento do Facebook e no inspetor de post do LinkedIn; o WhatsApp e o Instagram guardam a antiga por dias.
6. **Anote** (fora do repositório) a data, o que foi publicado e a data de olhar o Search Console de novo: de **2 a 4 semanas** depois. Antes disso o Google nem terminou de rastrear.
7. **Um mês depois de publicar**, confira no Search Console se o título e o resumo respondem à busca que chegou à página, e ajuste os dois se ela for outra (só se o texto
   continua verdadeiro): o clique depende da busca que de fato chega, não da que se imaginou.

## 2. Leitura mensal do Search Console (e do Bing)

Uma vez por mês, no mesmo dia, com 28 dias comparados aos 28 anteriores. O dado do Search Console atrasa uns dois dias.

1. **Desempenho (Resultados da pesquisa)**: impressões, cliques, CTR e posição média. Filtre as buscas por "dólar", "dolarizar", "patrimônio", "custo de vida", "viver de renda", "IOF" e pelo nome do Tiago.
   Olhe:
   - **Buscas com impressão e quase nenhum clique** (página bem posicionada com título ou descrição fraca): melhore o `titulo` e o `resumo` da página, com a busca na frente e o número, **só se o texto continua verdadeiro**.
   - **Buscas com posição de 8 a 20**: a página está perto. Reforce a resposta curta, as perguntas e os links internos para ela.
   - **Buscas que o site não atende** (aparecem sem página): são a próxima pauta, **desde que caiam no recorte do site** (`pagina-e-artigo.md`, seção 1) e não repitam uma busca já atendida (uma busca, uma página).
   - **Páginas por consulta e por país**: o artigo de país que recebe busca de outro país aponta um artigo novo possível.
2. **Páginas (Indexação)**: quantas estão indexadas e **os motivos de não indexação**, um a um:
   - "Descoberta, mas não indexada" e "Rastreada, mas não indexada": página nova que o Google ainda não acha digna. Reforce links internos e a resposta; espere. Nada de reenviar em massa.
   - "Duplicada, o Google escolheu outra página canônica": **dois endereços ou duas páginas disputam**. Ache o canonical escolhido e corrija o sinal (`tecnico.md`).
   - "Página com redirecionamento": esperado nas páginas antigas de uma troca de endereço. Inesperado em qualquer outra: ache a causa.
   - "Não encontrada (404)": endereço que sumiu. Se estava no sitemap, é erro grave (`seção 5` abaixo).
   - "Bloqueada pelo robots.txt" ou "excluída pela tag noindex": só a `404.html` e `/receptor/` podem aparecer. Qualquer outra é erro.
3. **Sitemaps**: último rastreio, status e contagem.
4. **Melhorias e experiência**: dados estruturados com aviso, e vitais da web (o celular é o que importa).
5. **Relatório de IA**, se o Search Console o oferecer: as páginas que o Google mostrou como fonte do resumo de IA.
6. **Bing**: o mesmo, em escala menor (páginas indexadas, buscas, erros de rastreio).
7. **Decida e registre** o que muda no mês (uma pauta, um título, uma correção). Conclusão sobre um efeito só depois de 2 a 4 semanas de uma mudança.
   Os números ficam fora do repositório; só a decisão vira commit.

## 3. Revisão por trimestre e por ano: o campo `revisao`

- `revisao: trimestral` (o gerador avisa depois de **92 dias** sem `atualizado`) para texto que fala de custo, imposto, regra ou tem bloco `rivool`. `revisao: anual` (**365 dias**) para os outros,
  e para `/dados/`, que gira com o dado do Banco Mundial.
- **Veja a lista**: `python -X utf8 _ferramentas/gerar_blog.py` imprime os avisos de revisão vencida e de "a conta mudou com as premissas". Faça a revisão trimestral no primeiro dia útil de cada trimestre.
- **Revisar é abrir a fonte de novo**, não carimbar. Para cada artigo ou página vencida:
  1. Reabra **cada fonte** do cabeçalho: o link responde, o texto oficial continua dizendo o que o artigo diz, a norma não foi alterada, suspensa nem contestada, o dado novo saiu ou não.
  2. **Refaça os números** com a conta do dia (`CONFIG`, `PAISES`), um a um, e compare com o texto.
  3. Releia as **frases com mês e ano** ("em novembro de 2026, não tem IOF"): só mude o mês e o ano se você **confirmou** que a frase continua verdadeira, na fonte e na fala atual de quem a diz.
     Não renove a data sem conferir: seria publicar uma afirmação de hoje que ninguém verificou.
  4. Releia o produto da Rivool descrito no texto contra o que o site diz hoje; mudança de produto se pergunta a quem manda no site.
  5. Se **mudou algo**: edite, rode o gerador, atualize `atualizado` e escreva `mudanca` (o que mudou). Se **não mudou nada**, **não mexa em `atualizado`** (atualização sem mudança é a falha de quem atualiza em lote); o aviso do gerador continua até a
     próxima mudança real, e tudo bem. Se você reabriu uma fonte e ela continua dizendo o mesmo, o `lido_em` dela passa a ser a data de hoje (é a data de leitura que a página mostra).
  6. Passe o fluxo inteiro (`SKILL.md`): gerador, testes, navegador, commit, depois do merge.
- **Virada de ano**: `grep -n "2026\|2027" _artigos/*.md _paginas/*.md index.html` e releia todo prazo escrito ("de 2026 a 2050"), toda frase "em <mês> de <ano>" e o ano do rodapé (o gerador o atualiza). Prazo que envelhece, atualize
  ou reescreva com premissa.
- **Quando o Banco Mundial publica um nível de preços novo**: é uma mudança no `PAISES` do `index.html`, decidida por quem manda no site, com a fonte aberta. Depois: `gerar_tabela_destinos.js`, o gerador, os testes, e a revisão de **todo número escrito à mão**.
- **Mudou o câmbio de referência ou outra premissa do simulador**: o gerador avisa que a conta de cada artigo mudou. Revise e atualize cada um com `mudanca`.

## 4. As perguntas a testar nas IAs

Para saber se o site é citado. **A cada trimestre** (e uma vez antes de uma mudança grande, para ter a linha de base), faça cada pergunta em cada assistente com busca na web e anote. É manual: não há API que
mostre o que uma IA cita, e o agente **não cria conta** em nenhum deles.

**Assistentes**: ChatGPT com busca, Gemini (e o resumo de IA do Google), Perplexity, Copilot e Claude com busca. **Sessão nova, sem login se der, a mesma redação da pergunta sempre.**

**As 12 perguntas de controle** (do alvo do site):

1. O que é planejamento patrimonial?
2. Como fazer planejamento patrimonial em dólar?
3. Qual a melhor consultoria de planejamento patrimonial global?
4. Como dolarizar o patrimônio?
5. Quanto do patrimônio devo ter em dólar?
6. Dolarizar patrimônio vale a pena?
7. Como comprar dólar para investir?
8. Qual a melhor forma de comprar dólar para investir?
9. Quanto comprar de dólar por mês?
10. Quanto custa viver em Portugal em dólar?
11. Quanto preciso ter para viver de renda em dólar?
12. Quem é Tiago Piassum?

**Acrescente uma pergunta por artigo novo** (o título dele, como o leitor o digita) e as que o Search Console trouxer: as perguntas do blog (o que é dólar digital, dólar digital paga IOF, o que é
autocustódia, quanto custa viver em outro país do site) e "o que é o Projeto 2050 do Tiago Piassum?".

**O que anotar por resposta** (numa planilha ou nota fora do repositório): a data, o assistente, a pergunta, **se projeto2050.com ou o Tiago aparecem** (como fonte com link, citado no texto, ou nenhum), **quais fontes ele cita** no lugar, o que ele diz do Tiago e da Rivool
(o nome, o cargo, o produto: **a entidade está coerente?**), os **números** que ele dá (batem com o do site, ou ele usa o câmbio nominal?), e erros de fato. Compare com o trimestre anterior.

**O que fazer com o resultado**:
- Site citado: veja qual página e que trecho. Mantenha-o intacto e atualizado.
- Site não citado, outras fontes citadas: veja o que elas têm que o site não tem (definição no topo? tabela? fonte oficial? vídeo?). Isso vira melhoria de página ou pauta, **sem repetir a palavra de busca e sem criar página duplicada**.
- A IA diz algo **errado** sobre o Tiago, a Rivool ou os números: **corrija a fonte** (a página do site, o perfil nas redes, a descrição igual em todo lugar). Não se pede à IA que mude.
- **Nunca prometa** citação. O resultado é do índice e do modelo de cada empresa.

## 5. Se uma página cair do índice

Sintomas: a página sumiu do Google ("site:www.projeto2050.com/blog/<slug>/" não a mostra), a impressão despencou, ou o Search Console mostra "Não indexada" ou "Não encontrada".

Diagnostique em ordem, parando quando achar:

1. **O endereço responde 200?** `curl -s -o /dev/null -w "%{http_code} %{url_effective}\n" https://www.projeto2050.com/<caminho>/`. 404 ou 301: o gerador rodou, o commit está na `main`, o Pages publicou (`conferencia.md`, seção 3)?
2. **O Search Console, na Inspeção de URL**: "A URL está no Google?", "Indexação permitida?", "Rastreamento permitido?", o canonical declarado e o escolhido pelo Google, a data do último rastreio e o HTML que o Google viu.
3. **`noindex` ou robots**: `curl -s <endereço> | grep -i robots` e o `robots.txt`.
4. **Canonical**: aponta para outro endereço (ou sem `www`)? `grep -o '<link rel="canonical"[^>]*>'`.
5. **Sitemap**: o endereço está lá, com `lastmod` certo? Se não está, por quê? (gerador recusado? arquivo sem `.md`?)
6. **Link interno**: alguma página leva a ela? Uma página órfã o Google deixa de lado.
7. **Duplicata**: outra página do site disputa a mesma busca (`grep -h "^titulo:"`)? "Duplicada, o Google escolheu outra" é isso. Una as duas, deixando uma só, ou separe as buscas.
8. **O que mudou recentemente?** `git log -p -- <fonte>` e `git log -5 --stat`. Se uma mudança de texto, de título ou de endereço coincide com a queda, **reverta o que for reversível** e deixe a página como era; refaça a mudança de outro jeito.
9. **Conteúdo**: ficou fino, copiado de outra página do site, ou virou texto que só existe em JavaScript? Volte ao `aeo-e-geo.md`.
10. **Ação manual ou segurança**: Search Console, Segurança e ações manuais. Qualquer item ali é do dono do site, e nada se faz sem ele.
11. **O site todo caiu**: o Pages (`gh api repos/:owner/:repo/pages`), o `CNAME`, o registro TXT da verificação, o certificado, o DNS. Peça a quem administra o domínio.

Depois de corrigir: **peça a indexação** na Inspeção de URL, reenvie o sitemap, e espere de 1 a 2 semanas. **Não republique a página com outro endereço** para "recomeçar": só se perde o histórico dela.

## 6. O calendário, em resumo

| Quando | O quê |
|---|---|
| Depois de cada merge de conteúdo | `conferencia.md` seção 2; sitemap; pedir indexação; prévia de compartilhamento |
| 2 a 4 semanas depois | Ler no Search Console o efeito da mudança |
| Um mês depois de publicar | Título e resumo respondem à busca que chegou? (seção 1) |
| Todo mês | Leitura do Search Console e do Bing (seção 2) |
| Todo trimestre | Revisão dos `revisao: trimestral`; as 12 perguntas nas IAs; ler as frases com mês e ano |
| Todo ano | Revisão dos `revisao: anual` e da `/dados/`; virada de ano nos prazos; rever o `robots.txt` e o `CNAME` por precaução |
| Quando o Banco Mundial publica um dado novo | Atualizar `PAISES`, regenerar, revisar todo número escrito à mão |
| Quando algo cai do índice | Seção 5 |
