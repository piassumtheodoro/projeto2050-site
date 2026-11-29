// A página inicial fala do alvo (PRD 7, seção 10). Uso: node _testes/testa-pagina.js [--so=A1|A2|A3]
// Cada verificação leva o número da seção 10 do PRD e a tarefa dona (A1, A2 ou A3). Com --so=A1 roda só as da tarefa A1.
const fs = require('fs'), path = require('path');
const raiz = path.join(__dirname, '..');
const so = (process.argv.find(a => a.startsWith('--so=')) || '').slice(5);
const ler = f => fs.existsSync(path.join(raiz, f)) ? fs.readFileSync(path.join(raiz, f), 'utf8') : null;

let feitos = 0, falhas = 0;
const t = (grupo, msg, fn) => {
  if (so && so !== grupo) return;
  feitos++;
  let r, erro = '';
  try { r = fn(); } catch (e) { r = false; erro = ' (erro: ' + e.message + ')'; }
  if (!r) falhas++;
  console.log((r ? '  ✓ ' : '  ✗ FALHOU: ') + grupo + ': ' + msg + erro);
};
const titulo = x => console.log('\n=== ' + x + ' ===');

// ---------- leitura da página ----------
const index = ler('index.html') || '';
const privacidade = ler('privacidade/index.html');
const sitemap = ler('sitemap.xml') || '';
const semComentario = index.replace(/<!--[\s\S]*?-->/g, '');
const head = (semComentario.match(/<head>[\s\S]*?<\/head>/) || [''])[0];
const scriptPrincipal = (index.match(/<script>\s*\(function\(\)\{[\s\S]*?<\/script>/) || [''])[0];
const corpo = semComentario.replace(head, '').replace(/<script[\s\S]*?<\/script>/g, '').replace(/<style[\s\S]*?<\/style>/g, '');
const entidades = { '&nbsp;': ' ', '&amp;': '&', '&quot;': '"', '&#39;': "'", '&lt;': '<', '&gt;': '>' };
const norm = s => s.replace(/&nbsp;|&amp;|&quot;|&#39;|&lt;|&gt;/g, e => entidades[e]).replace(/[ \s]+/g, ' ').trim();
const texto = html => norm(html.replace(/<[^>]*>/g, ' ').replace(/ +/g, ' ').replace(/ ([.,;!?])/g, '$1'));
const secao = id => (corpo.match(new RegExp('<section[^>]*\\bid="' + id + '"[\\s\\S]*?</section>')) || [''])[0];
const rodape = (corpo.match(/<footer[\s\S]*?<\/footer>/) || [''])[0];
const elementos = (html, tag, filtro) => [...html.matchAll(new RegExp('<' + tag + '\\b([^>]*)>([\\s\\S]*?)</' + tag + '>', 'g'))].filter(m => !filtro || filtro.test(m[1])).map(m => ({ attrs: m[1], html: m[2], txt: texto(m[2]) }));
const evalBloco = nome => new Function('return ' + index.match(new RegExp('const ' + nome + ' = (\\{[\\s\\S]*?\\n\\});'))[1])();
const CONFIG = evalBloco('CONFIG'), PAISES = evalBloco('PAISES');
const TEXTO_ACEITE = (index.match(/const TEXTO_ACEITE = "([^"]*)"/) || [])[1], TEXTO_ACEITE_CONS = (index.match(/const TEXTO_ACEITE_CONS = "([^"]*)"/) || [])[1];

// ---------- as contas, refeitas do código ----------
const inteiro = n => String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
const mesUsd = (custo, nivel) => custo / CONFIG.PPC * nivel;
const N_DESTINOS = Object.keys(PAISES).length;
const iMes = Math.pow(1 + CONFIG.RETORNO_REAL_ANO, 1 / 12) - 1;
const fatorAporte = anos => (Math.pow(1 + iMes, 12 * anos) - 1) / iMes;
const esperado = (() => {
  const prt = mesUsd(20000, PAISES.PRT[2]), usa = mesUsd(20000, PAISES.USA[2]), cambio = 20000 / CONFIG.CAMBIO;
  const aporteUsd = prt / CONFIG.RETIRADA_MES / fatorAporte(24);
  return {
    prt: inteiro(prt), usa: inteiro(usa), cambio: inteiro(cambio),
    nivelPrt: (PAISES.PRT[2] * 100).toFixed(2).replace('.', ',') + '%',
    abaixoDoCambio: Object.values(PAISES).filter(p => mesUsd(20000, p[2]) <= cambio).length,
    aporteUsd: inteiro(aporteUsd), aporteBrl: inteiro(Math.round(aporteUsd * CONFIG.CAMBIO / 10) * 10),
    numeroPrt: (prt / CONFIG.RETIRADA_MES / 1e6).toFixed(2).replace('.', ',') + ' milhão',
    cambioTxt: 'R$ ' + CONFIG.CAMBIO.toFixed(2).replace('.', ','),
    retirada: (CONFIG.RETIRADA_MES * 100).toLocaleString('pt-BR') + '%', retorno: (CONFIG.RETORNO_REAL_ANO * 100).toLocaleString('pt-BR') + '%'
  };
})();

// ---------- os textos finais (copiados do PRD) ----------
const TITULO = 'Planejamento patrimonial em dólar, simulador | Projeto 2050';
const DESCRICAO = 'Planeje o patrimônio em dólar. Veja quanto custa a sua vida em 65 países pelo poder de compra e quanto guardar por mês. Simulador gratuito.';
const IMG_ALT = 'Planeje sua vida global. Quanto você precisa poupar ao mês para atingir sua independência em dólar? Projeto 2050, por Tiago Piassum.';
const H2 = ['Quanto patrimônio a sua vida exige', 'Do simulador gratuito ao plano patrimonial', '20 trilhas. Um plano até 2050.', 'Consultoria de planejamento patrimonial', 'Como a conta é feita', 'Como dolarizar o patrimônio', 'Quem faz a conta com você', 'Perguntas frequentes', 'Qual é o seu número?'];
const MENU = [['#simulador', 'Simulador', '01'], ['#produtos', 'Produtos', '02'], ['#consultoria', 'Consultoria', '03'], ['#conta', 'Como a conta é feita', '04'], ['#sobre', 'Sobre', '05'], ['#faq', 'Perguntas', '06']];
const FX = 'Câmbio de referência de ' + esperado.cambioTxt + ', premissa fixa do simulador.';
const TRANSPARENCIA = 'Tiago Piassum é CEO da Rivool, plataforma de dólar e ativos digitais. O link para a Rivool nesta página é um link de indicação dele. O simulador é gratuito e não exige conta na Rivool.';
const LINKS = { owid: 'https://ourworldindata.org/grapher/gdp-price-levels-relative-to-the-us', bm: 'https://data.worldbank.org/indicator/PA.NUS.PPPC.RF' };
const AMAZON = 'https://www.amazon.com.br/Declare-independ%C3%AAncia-matem%C3%A1tica-vidas-Brasil/dp/6586788072';

// ========== 1 e 2: o cabeçalho ==========
titulo('1 e 2. O cabeçalho');
const meta = (attr, nome) => (head.match(new RegExp('<meta ' + attr + '="' + nome + '" content="([^"]*)"')) || [])[1];
t('A1', '1. <title> exato e com até 60 caracteres; og:title igual', () => {
  const ti = (head.match(/<title>([^<]*)<\/title>/) || [])[1];
  return ti === TITULO && ti.length <= 60 && meta('property', 'og:title') === ti;
});
t('A1', '2. description exata, de 120 a 160 caracteres; og:description igual', () => {
  const d = meta('name', 'description');
  return d === DESCRICAO && d.length >= 120 && d.length <= 160 && meta('property', 'og:description') === d;
});
t('A1', '3.1 og:image:alt é o novo', () => meta('property', 'og:image:alt') === IMG_ALT);

// ========== 3: os títulos ==========
titulo('3. Títulos');
const main = (corpo.match(/<main>[\s\S]*<\/main>/) || [''])[0];
const h2Main = elementos(main, 'h2').map(e => e.txt);
t('A1', '3. um só <h1>; os <h2> do <main> na ordem, sem a seção nova; o rodapé sem <h2>', () => {
  const sem = H2.filter(x => x !== 'Como dolarizar o patrimônio');
  return elementos(corpo, 'h1').length === 1 && JSON.stringify(h2Main.filter(x => x !== 'Como dolarizar o patrimônio')) === JSON.stringify(sem) && elementos(rodape, 'h2').length === 0;
});
t('A2', '3. os <h2> do <main>, na ordem, incluem "Como dolarizar o patrimônio"', () => JSON.stringify(h2Main) === JSON.stringify(H2));

// ========== 4: termos proibidos ==========
titulo('4 e 5. Termos proibidos e dois-pontos');
const L = '(?<![\\p{L}\\p{N}])', R = '(?![\\p{L}\\p{N}])';
const PROIBIDOS = [
  ...['oferece conta em dólar', 'regulada pela CVM', 'liquidez imediata', 'cripto', 'garantido', 'sem risco', '66 países', '66 destinos', 'para sempre', 'compre', 'invista'].map(p => new RegExp(L + p + R, 'iu')),
  /(?<![\p{L}\p{N}])garant/iu, /(?<![\p{L}\p{N}])perpétu/iu,   // radicais
  ...['USDC', 'FGV', 'Stellar', 'Base', 'Blend', 'Morpho'].map(p => new RegExp(L + p + R, 'u')),   // nomes próprios, com maiúscula
  /—/
];
const EXCECOES = [/não garantido/gi, /não garante rentabilidade futura/gi];
const semComentarioJs = s => s.replace(/\/\*[\s\S]*?\*\//g, '').replace(/(^|[^:"'\w])\/\/.*$/gm, '$1');
const corpoSemFaq = corpo.replace(secao('faq'), '');   // as perguntas são da tarefa A3: as verificações da A1 não as leem, as da A3 sim
const fontesDeTexto = faq => {
  const f = { 'index.html (texto visível)': texto(faq ? corpo : corpoSemFaq), 'script principal': semComentarioJs(scriptPrincipal) };
  const ld = (index.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/) || [])[1];
  if (ld) f['dados estruturados'] = ld;
  if (privacidade) f['privacidade'] = texto(privacidade.replace(/<style[\s\S]*?<\/style>/g, ''));
  return f;
};
const termos = faq => {
  const achados = [];
  for (const [onde, txt] of Object.entries(fontesDeTexto(faq))) {
    const limpo = EXCECOES.reduce((a, e) => a.replace(e, ''), txt);
    for (const re of PROIBIDOS) { const m = limpo.match(re); if (m) achados.push(onde + ': "' + m[0] + '"'); }
  }
  if (achados.length) console.log('      ' + achados.join('\n      '));
  return achados.length === 0;
};
t('A1', '4. nenhum termo proibido da seção 8 no texto visível (sem as perguntas), no script, nos dados estruturados e na política', () => termos(false));
t('A3', '4. nenhum termo proibido da seção 8 no texto visível inteiro, com as perguntas', () => termos(true));
t('A1', '5. nenhum dois-pontos em <h1>, <h2>, <h3>, <summary>, .btn e .olho (no HTML e nos modelos do script)', () => {
  const alvos = html => [...elementos(html, 'h1'), ...elementos(html, 'h2'), ...elementos(html, 'h3'), ...elementos(html, 'summary'),
    ...elementos(html, 'a', /class="[^"]*\bbtn\b/), ...elementos(html, 'button', /class="[^"]*\bbtn\b/), ...elementos(html, 'p', /class="[^"]*\bolho\b/), ...elementos(html, 'span', /class="[^"]*\bolho\b/)];
  const semExpressao = js => { let a = js, b; while ((b = a.replace(/\$\{[^{}]*\}/g, '§')) !== a) a = b; return a; };   // o que está em ${...} é código, não texto
  const ruins = [...alvos(corpo), ...alvos(semExpressao(scriptPrincipal))].map(e => e.txt).filter(x => x.includes(':') && !/^Em § anos:$/.test(x));
  if (ruins.length) console.log('      ' + ruins.join('\n      '));
  return ruins.length === 0;
});

// ========== 6: links das fontes ==========
titulo('6. Links das fontes');
const fontesComLink = html => {
  const ancoras = elementos(html, 'a');
  const certas = ancoras.filter(a => /Our World in Data|Banco Mundial/.test(a.txt));
  const bom = a => {
    const href = (a.attrs.match(/href="([^"]*)"/) || [])[1], rel = (a.attrs.match(/rel="([^"]*)"/) || [])[1] || '';
    const esp = a.txt === 'Our World in Data' ? LINKS.owid : a.txt === 'Banco Mundial' ? LINKS.bm : null;
    return href === esp && /target="_blank"/.test(a.attrs) && /\bnoopener\b/.test(rel) && /\bnoreferrer\b/.test(rel) && !/nofollow/.test(rel);
  };
  const solto = texto(html.replace(/<a\b[\s\S]*?<\/a>/g, ' '));
  return certas.length > 0 && certas.every(bom) && !/Our World in Data|Banco Mundial/.test(solto);
};
t('A1', '6. todo "Our World in Data" e "Banco Mundial" do texto visível (sem as perguntas) está num <a> com o endereço certo, target e rel sem nofollow', () => fontesComLink(corpoSemFaq));
t('A3', '6. o mesmo no texto visível inteiro, com as respostas 10 e 13', () => fontesComLink(corpo));

// ========== 7 e 8: Rivool e livro ==========
titulo('7 e 8. Rivool e livro');
t('A1', '7. todo <a> para rivool.finance é igual a CONTA_GLOBAL_URL, com rel sponsored e noopener; vazio, nenhum link nem segunda frase', () => {
  const rv = elementos(corpo, 'a').filter(a => /rivool\.finance/.test(a.attrs));
  if (!CONFIG.CONTA_GLOBAL_URL) return rv.length === 0 && !/O link para a Rivool/.test(texto(corpo));
  return rv.length > 0 && rv.every(a => { const h = (a.attrs.match(/href="([^"]*)"/) || [])[1], rel = (a.attrs.match(/rel="([^"]*)"/) || [])[1] || ''; return h === CONFIG.CONTA_GLOBAL_URL && /\bsponsored\b/.test(rel) && /\bnoopener\b/.test(rel); });
});
t('A1', '7. #sobre contém a frase de transparência inteira', () => texto(secao('sobre')).includes(TRANSPARENCIA));
t('A2', '7. #dolarizar contém a frase de transparência inteira', () => texto(secao('dolarizar')).includes(TRANSPARENCIA));
t('A3', '7. o <details> da pergunta "Como comprar dólar para investir?" contém a frase de transparência inteira', () => {
  const d = elementos(corpo, 'details').find(e => /Como comprar dólar para investir\?/.test(e.txt));
  return !!d && d.txt.includes(TRANSPARENCIA);
});
t('A3', '7. o trecho do PDF contém a versão do PDF da frase', () => { const i = index.indexOf('/* PDF-INICIO */'), f = index.indexOf('/* PDF-FIM */'); return /O botão ao lado/.test(index.slice(i, f)); });
t('A1', '8. todo link para o livro é igual a LIVRO_URL, e LIVRO_URL é o endereço da Amazon', () => {
  const lv = elementos(corpo, 'a').filter(a => /amazon\./.test(a.attrs));
  return CONFIG.LIVRO_URL === AMAZON && lv.length > 0 && lv.every(a => (a.attrs.match(/href="([^"]*)"/) || [])[1] === CONFIG.LIVRO_URL);
});

// ========== 9: a tabela ==========
titulo('9. A tabela dos destinos');
const bloco = (index.match(/<!-- TABELA-DESTINOS-INICIO -->([\s\S]*?)<!-- TABELA-DESTINOS-FIM -->/) || [])[1] || '';
const linhasTabela = [...bloco.matchAll(/<tr><th scope="row">([^<]*)<\/th><td>([^<]*)<\/td><td>([^<]*)<\/td><td>([^<]*)<\/td><\/tr>/g)].map(m => m.slice(1, 5).map(norm));
const linhasEsperadas = Object.values(PAISES).map(p => ({ nome: p[0], nivel: p[2], mes: mesUsd(20000, p[2]) }))
  .sort((a, b) => a.mes - b.mes || a.nome.localeCompare(b.nome, 'pt-BR'))
  .map(p => [p.nome, p.nivel.toFixed(4).replace('.', ','), inteiro(p.mes), inteiro(p.mes / CONFIG.RETIRADA_MES)]);
t('A1', '9. a tabela tem uma linha por destino de PAISES, cada uma com nível, custo e patrimônio refeitos do código, na ordem crescente do custo', () => linhasTabela.length === N_DESTINOS && JSON.stringify(linhasTabela) === JSON.stringify(linhasEsperadas));
t('A1', '9. o resumo diz "Ver os N destinos" com o mesmo N das linhas; é um <details class="tabela"> fechado dentro de #conta, antes de #fontes', () => {
  const c = secao('conta'), i = c.indexOf('<details class="tabela'), f = c.indexOf('id="fontes"');
  return i > c.indexOf('class="tres"') && f > i && !/<details class="tabela[^>]* open/.test(c) && texto(c.slice(i)).includes('Ver os ' + linhasTabela.length + ' destinos') && texto(c.slice(i)).includes('Fechar a tabela');
});
t('A1', '9. as quatro colunas, a legenda e a nota de baixo são as da seção 4', () => {
  const tx = texto(bloco);
  return ['Destino', 'Nível de preços (EUA = 1)', 'Custo por mês, US$', 'Patrimônio, US$'].every(c => tx.includes(c)) &&
    tx.includes('Quanto custa por mês, em dólar, a vida de quem gasta R$ 20.000 por mês no Brasil, na média nacional, e o patrimônio que paga essa vida pela regra de retirada de ' + esperado.retirada.replace('.', ',') + ' ao mês. Do menor custo ao maior.') &&
    tx.includes('sob licença CC BY 4.0. O nível de preços é o da economia inteira de cada país, em média nacional, sem o ajuste por estado que o simulador faz. ' + FX + ' Pelo câmbio, a mesma vida custaria US$ ' + esperado.cambio + ' em qualquer destino.') &&
    /creativecommons\.org\/licenses\/by\/4\.0\/deed\.pt-br/.test(bloco);
});
t('A1', '9. rodar _ferramentas/gerar_tabela_destinos.js sobre o arquivo não muda nada', () => require('../_ferramentas/gerar_tabela_destinos.js').gerar(index) === index);

// ========== 10: os números do texto ==========
titulo('10. Números do texto estático');
t('A1', '10. a frase da introdução traz ' + ['US$ ' + esperado.prt, 'US$ ' + esperado.usa, 'US$ ' + esperado.cambio].join(', ') + ' e "65 destinos" é o número de chaves de PAISES', () => {
  const intro = texto(elementos(corpo, 'section', /class="bloco intro"/)[0].html);
  return intro.includes('US$ ' + esperado.prt) && intro.includes('US$ ' + esperado.usa) && intro.includes('US$ ' + esperado.cambio) && intro.includes('para ' + N_DESTINOS + ' destinos');
});
t('A1', '10. todo "N destinos" do texto visível e do script tem N igual ao de PAISES (ou ao da tabela); todo "Câmbio de referência de R$ x" é o CAMBIO', () => {
  const tudo = texto(corpo) + ' ' + scriptPrincipal;
  const ns = [...tudo.matchAll(/(\d+) destinos/g)].map(m => +m[1]);
  const cambios = [...tudo.matchAll(/Câmbio de referência de (R\$[\s ]*\d+,\d\d)/g)].map(m => norm(m[1]));
  return ns.length > 0 && ns.every(n => n === N_DESTINOS || n === linhasTabela.length) && cambios.every(c => c === esperado.cambioTxt);
});
t('A2', '10. a seção de dolarização traz US$ ' + esperado.aporteUsd + ', R$ ' + esperado.aporteBrl + ', "cerca de US$ ' + esperado.numeroPrt + '", ' + esperado.retorno, () => {
  const d = texto(secao('dolarizar'));
  return d.includes('US$ ' + esperado.aporteUsd) && d.includes('R$ ' + esperado.aporteBrl) && d.includes('US$ ' + esperado.numeroPrt) && d.includes(esperado.retorno);
});
t('A3', '10. as perguntas trazem ' + [esperado.prt, esperado.usa, esperado.cambio, esperado.nivelPrt, '21 dos 65', esperado.aporteUsd, esperado.aporteBrl].join(', '), () => {
  const f = texto(secao('faq'));
  return [esperado.prt, esperado.usa, esperado.cambio, esperado.nivelPrt, esperado.aporteUsd, esperado.aporteBrl].every(x => f.includes(x)) && f.includes(esperado.abaixoDoCambio + ' dos ' + N_DESTINOS);
});

// ========== 11: a premissa de câmbio ==========
titulo('11. Frases repetidas');
t('A1', '11. "' + FX + '" está igual na legenda da introdução, em #fontes e na nota da tabela, sem data', () => {
  const intro = texto(elementos(corpo, 'section', /class="bloco intro"/)[0].html), fontes = texto((corpo.match(/<p[^>]*id="fontes"[\s\S]*?<\/p>/) || [''])[0]);
  return intro.includes(FX) && fontes.includes(FX) && texto(bloco).includes(FX);
});
t('A2', '11. "novembro de 2026" na seção de dolarização e a data de leitura do decreto igual nos dois lugares', () => {
  const d = texto(secao('dolarizar')), f = texto(secao('faq'));
  const dt = x => (x.match(/lido no site do Planalto em (\d\d\/\d\d\/\d{4})/) || [])[1];
  return /novembro de 2026/.test(d) && !!dt(d) && dt(d) === dt(f);
});

// ========== 16: o menu ==========
titulo('16. O menu');
const menu = elementos((corpo.match(/<nav class="menu"[\s\S]*?<\/nav>/) || [''])[0], 'a').map(a => [(a.attrs.match(/href="([^"]*)"/) || [])[1], texto(a.html.replace(/<sup>[\s\S]*<\/sup>/, '')), texto((a.html.match(/<sup>([\s\S]*)<\/sup>/) || [])[1] || '')]);
t('A1', '16. o menu tem os seis itens da seção 3.2, na ordem e com o número em <sup>; cada href aponta para um id que existe', () =>
  (JSON.stringify(menu) === JSON.stringify(MENU) || JSON.stringify(menu.slice(0, 6)) === JSON.stringify(MENU) && menu[6][0] === '/blog/' && menu[6][1] === 'Blog') &&
  menu.filter(m => m[0].startsWith('#')).every(m => new RegExp('\\bid="' + m[0].slice(1) + '"').test(corpo)));
t('A1', '16. #conta e #faq têm data-menu; #dolarizar e a introdução não têm', () => /id="conta"[^>]*data-menu="conta"/.test(corpo) && /id="faq"[^>]*data-menu="faq"/.test(corpo) && !/id="dolarizar"[^>]*data-menu/.test(corpo));

// ========== 17: os aceites ==========
titulo('17. Os aceites');
t('A3', '17. TEXTO_ACEITE e TEXTO_ACEITE_CONS são os da seção 3.15', () =>
  TEXTO_ACEITE === 'Aceito receber meu plano e conteúdos do Projeto 2050 por e-mail e WhatsApp, e que meus dados fiquem também no sistema da Rivool, como explica a política de privacidade. Posso sair quando quiser.' &&
  TEXTO_ACEITE_CONS === 'Aceito ser contatado pela equipe do Tiago Piassum e pelo time da Rivool por e-mail e WhatsApp sobre a Consultoria Global. Posso sair quando quiser.');

// ========== 12 a 15: dados estruturados, perguntas, privacidade e medição ==========
titulo('12 a 15. Dados estruturados, perguntas, privacidade e medição');
const ld = (index.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g) || []);
const grafo = () => JSON.parse(ld[0].replace(/<\/?script[^>]*>/g, ''));
t('A3', '12. o bloco ld+json existe uma vez, é JSON válido, sem "66" nem legalName, Person.name "Tiago Piassum Theodoro", todo @id com www, dateModified igual ao lastmod da página inicial', () => {
  if (ld.length !== 1) return false;
  const g = grafo(), s = JSON.stringify(g), nos = g['@graph'], pessoa = nos.find(n => n['@type'] === 'Person');
  const ids = [...s.matchAll(/"@id":"([^"]*)"/g)].map(m => m[1]);
  const lastmod = (sitemap.match(/<loc>https:\/\/www\.projeto2050\.com\/<\/loc>\s*<lastmod>([^<]*)<\/lastmod>/) || [])[1];
  return !/66/.test(s) && !/legalName/.test(s) && pessoa.name === 'Tiago Piassum Theodoro' && ids.every(i => i.startsWith('https://www.projeto2050.com/')) && nos.find(n => n['@type'] === 'WebPage').dateModified === lastmod;
});
t('A3', '13. o FAQPage tem as mesmas perguntas e respostas do #faq, na mesma ordem', () => {
  const faq = grafo()['@graph'].find(n => n['@type'] === 'FAQPage').mainEntity;
  const det = elementos(secao('faq'), 'details').map(d => [texto(d.html.match(/<summary[^>]*>([\s\S]*?)<\/summary>/)[1]), texto(d.html.replace(/<summary[\s\S]*?<\/summary>/, '').replace(/<\/p>\s*<p/g, '</p> <p'))]);
  return faq.length === det.length && faq.every((q, i) => q.name === det[i][0] && norm(q.acceptedAnswer.text) === det[i][1]);
});
t('A3', '14. privacidade/index.html existe, com lang, description, canonical, sem noindex, no sitemap; POLITICA_URL é /privacidade/; a resposta 17 termina na frase da política', () =>
  !!privacidade && /<html lang="pt-BR">/.test(privacidade) && /<meta name="description"/.test(privacidade) && /<link rel="canonical" href="https:\/\/www\.projeto2050\.com\/privacidade\/">/.test(privacidade) && !/noindex/.test(privacidade) &&
  /<loc>https:\/\/www\.projeto2050\.com\/privacidade\/<\/loc>/.test(sitemap) && CONFIG.POLITICA_URL === '/privacidade/' && /A política de privacidade explica o resto\.<\/p>/.test(secao('faq')));
t('A3', '15. a política só diz "não usa ferramenta de medição" se a página não carrega nenhuma', () => {
  const carrega = !!CONFIG.META_PIXEL_ID || /<script[^>]*src="[^"]*(plausible\.io|static\.cloudflareinsights\.com|gc\.zgo\.at)/.test(index);
  return !!privacidade && /não usa ferramenta de medição/.test(texto(privacidade)) === !carrega;
});

// ========== o que as seções 3.3 a 3.13 mandam e o §10 não numera ==========
titulo('Textos das seções 3.3 a 3.13');
const txtDe = (html, re) => (elementos(html, 'p', re)[0] || {}).txt;
t('A1', '3.3 a linha de apoio do herói e o título principal', () => txtDe(secao('inicio'), /class="olho"/) === 'Planejamento patrimonial em dólar, de quanto custa a sua vida a quanto guardar por mês' && elementos(secao('inicio'), 'h1')[0].txt === 'Planeje sua vida global');
t('A1', '3.4 a introdução diz 65 destinos e a legenda é a nova, com os links', () => {
  const i = elementos(corpo, 'section', /class="bloco intro"/)[0].html;
  return texto(i).includes('O simulador faz essa conta para 65 destinos e devolve três coisas') &&
    txtDe(i, /class="legal"/) === 'Poder de compra pelo Banco Mundial, Programa de Comparação Internacional, 2024, via Our World in Data. Média nacional de cada país; capitais costumam custar mais. ' + FX;
});
t('A1', '3.5 título e passo 01 do simulador, e o rótulo do destino no modelo do script', () => {
  const s = secao('simulador');
  return elementos(s, 'h2')[0].txt === 'Quanto patrimônio a sua vida exige' && /<span>No mundo todo, 65 destinos e os estados americanos\.<\/span>/.test(s) &&
    /<label for="s-pais">Ou escolha entre 65 destinos<\/label>/.test(scriptPrincipal);
});
t('A1', '3.6 e 3.7 os títulos de produtos e da consultoria; LIVRO_URL ligado', () => elementos(secao('produtos'), 'h2')[0].txt === 'Do simulador gratuito ao plano patrimonial' && elementos(secao('consultoria'), 'h2')[0].txt === 'Consultoria de planejamento patrimonial' && /Consultoria Global<\/span><span>03<\/span>/.test(secao('consultoria')));
t('A1', '3.8 #fontes tem o texto novo e o script acrescenta um nó, sem reescrever textContent', () => {
  const f = texto((corpo.match(/<p[^>]*id="fontes"[\s\S]*?<\/p>/) || [''])[0]);
  return f === 'Nível de preços e paridade de poder de compra pelo Banco Mundial, Programa de Comparação Internacional, 2024, via Our World in Data. O nível de preços é a média nacional de cada país; capitais costumam custar mais. ' + FX &&
    !/\$\("#fontes"\)\.textContent\s*\+=/.test(scriptPrincipal) && /\$\("#fontes"\)\.append\(/.test(scriptPrincipal);
});
t('A1', '3.10 o bloco do Tiago: rótulo, dois parágrafos, três fatos com links, redes e transparência', () => {
  const s = secao('sobre'), ps = elementos(s, 'p', /class="txt"/).map(p => p.txt), fatos = elementos(s, 'li').map(l => l.txt);
  const redes = elementos(s, 'a', /rel="me noopener"/).map(a => [a.txt, (a.attrs.match(/href="([^"]*)"/) || [])[1], /target="_blank"/.test(a.attrs)]);
  return /<span>Tiago Piassum, economista<\/span><span>05<\/span>/.test(s) &&
    ps[0] === 'Tiago Piassum é economista pela FURG e CEO da Rivool, plataforma de dólar e ativos digitais. Numa conta só, no nome do cliente, ela reúne conta em dólar digital que recebe por Pix, renda em dólar com rendimento variável, mais de 400 ações e ETFs americanos tokenizados (ativos digitais que acompanham o preço de cada ação ou ETF) e, em breve, cartão internacional. O patrimônio fica em autocustódia, isto é, é do cliente, e nada sai da conta sem a autorização dele.' &&
    ps[1] === 'Fundou a Marco Investimentos, assessoria que saiu do zero ao bilhão de custódia em três anos. É coautor do livro “Declare Independência”, com Leão Serva e Thales Nóbrega, e criou o Projeto 2050 para dar método a quem quer planejar a vida e o patrimônio em mais de uma moeda, com 20 trilhas até 2050.' &&
    JSON.stringify(fatos) === JSON.stringify(['R$ 1 bilhão sob custódia em três anos, na Marco Investimentos', 'Rivool CEO da plataforma de patrimônio global em dólar', 'Declare Independência coautor do livro sobre como a matemática muda vidas no Brasil']) &&
    JSON.stringify(redes) === JSON.stringify([['Instagram', 'https://www.instagram.com/tiagopiassum/', true], ['LinkedIn', 'https://www.linkedin.com/in/tiagopiassum/', true], ['YouTube', 'https://www.youtube.com/@TiagoPiassumCanal', true]]);
});
t('A1', '3.10 sem "fintech global" no bloco, e o nome completo só no dado estruturado', () => !/fintech global/.test(texto(corpo)) && !/Tiago Piassum Theodoro/.test(texto(corpo)));
t('A1', '3.12 "Conecte-se comigo!" é <p>; o rodapé não tem <h2>; o link da política abre na mesma aba e POLITICA_URL aponta para /privacidade/', () => {
  const p = elementos(rodape, 'p', /class="[^"]*rodape-t/)[0];
  const pol = rodape.match(/<a [^>]*id="politica-link"[^>]*>/)[0];
  return !!p && p.txt === 'Conecte-se comigo! Diga oi nas redes.' && !/target=/.test(pol) && CONFIG.POLITICA_URL === '/privacidade/';
});

console.log('\n' + (feitos - falhas) + ' de ' + feitos + ' passaram' + (so ? ' (só ' + so + ')' : '') + '.');
process.exit(falhas ? 1 : 0);
