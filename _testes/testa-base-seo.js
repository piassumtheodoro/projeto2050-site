// Base técnica de SEO: canonical, robots.txt, sitemap.xml e 404.html. Uso: node _testes/testa-base-seo.js
const fs = require('fs'), path = require('path');
const raiz = path.join(__dirname, '..'), SITE = 'https://www.projeto2050.com/';
const ler = f => fs.existsSync(path.join(raiz, f)) ? fs.readFileSync(path.join(raiz, f), 'utf8') : null;

let feitos = 0, falhas = 0;
const ok = (cond, msg) => { feitos++; if (!cond) falhas++; console.log((cond ? '  ✓ ' : '  ✗ FALHOU: ') + msg); };
const secao = t => console.log('\n=== ' + t + ' ===');

secao('index.html, o head');
const index = ler('index.html') || '';
const head = (index.match(/<head>[\s\S]*?<\/head>/) || [''])[0];
const canon = [...head.matchAll(/<link rel="canonical" href="([^"]*)"/g)].map(m => m[1]);
const ogurl = [...head.matchAll(/<meta property="og:url" content="([^"]*)"/g)].map(m => m[1]);
ok(canon.length === 1 && canon[0] === SITE, 'um só canonical, exatamente ' + SITE + ' (achei ' + JSON.stringify(canon) + ')');
ok(ogurl.length === 1 && ogurl[0] === SITE, 'um só og:url, exatamente ' + SITE + ' (achei ' + JSON.stringify(ogurl) + ')');
ok(/<meta property="og:site_name" content="Projeto 2050">/.test(head), 'og:site_name é "Projeto 2050"');
const semWww = [...head.matchAll(/(?:href|content)="(https?:\/\/projeto2050\.com[^"]*)"/g)].map(m => m[1]);
ok(semWww.length === 0, 'nenhum href ou content do head usa projeto2050.com sem www (achei ' + JSON.stringify(semWww) + ')');

secao('robots.txt');
const robots = ler('robots.txt');
ok(robots !== null, 'robots.txt existe');
const linhas = (robots || '').split(/\r?\n/).map(l => l.trim());
ok(linhas.includes('Sitemap: ' + SITE + 'sitemap.xml'), 'aponta para ' + SITE + 'sitemap.xml');
ok(!linhas.includes('Disallow: /'), 'nenhum "Disallow: /" sozinho barrando o site inteiro');
// os robôs de busca, de resposta e de treino chamados pelo nome. Quem tem grupo próprio ignora o "*", então a proibição vai em todo grupo
const ROBOS = ['Googlebot', 'Google-Extended', 'Bingbot', 'OAI-SearchBot', 'ChatGPT-User', 'GPTBot', 'Claude-SearchBot', 'Claude-User', 'ClaudeBot',
  'PerplexityBot', 'Perplexity-User', 'Applebot', 'Applebot-Extended'];
const grupos = [];
let emRegra = true;
for (const l of linhas) {
  const agente = l.match(/^User-agent:\s*(\S+)$/i);
  if (agente) { if (emRegra) grupos.push({ agentes: [], regras: [] }); grupos[grupos.length - 1].agentes.push(agente[1]); emRegra = false; }
  else if (/^(Allow|Disallow):/i.test(l) && grupos.length) { grupos[grupos.length - 1].regras.push(l); emRegra = true; }
}
const semNome = ROBOS.filter(r => !grupos.some(g => g.agentes.includes(r)));
ok(semNome.length === 0, 'os ' + ROBOS.length + ' robôs aparecem pelo nome numa linha User-agent (faltam ' + JSON.stringify(semNome) + ')');
ok(grupos.some(g => g.agentes.includes('*')) && grupos.every(g => g.regras.includes('Allow: /') && g.regras.includes('Disallow: /receptor/')),
  'há o grupo "*" e todo grupo tem "Allow: /" e "Disallow: /receptor/" (grupos: ' + JSON.stringify(grupos) + ')');

secao('sitemap.xml');
const sitemap = ler('sitemap.xml');
ok(sitemap !== null, 'sitemap.xml existe');
const locs = [...(sitemap || '').matchAll(/<loc>([^<]*)<\/loc>/g)].map(m => m[1]);
const datas = [...(sitemap || '').matchAll(/<lastmod>([^<]*)<\/lastmod>/g)].map(m => m[1]);
ok(locs.includes(SITE), '<loc> da página inicial presente');
ok(locs.every(l => l.startsWith(SITE)), 'todo <loc> começa com ' + SITE + ' (achei ' + JSON.stringify(locs) + ')');
ok(datas.every(d => /^\d{4}-\d{2}-\d{2}$/.test(d)), 'todo <lastmod> em AAAA-MM-DD (achei ' + JSON.stringify(datas) + ')');

secao('404.html');
const e404 = ler('404.html');
ok(e404 !== null, '404.html existe');
ok(/<meta name="robots" content="noindex">/.test(e404 || ''), 'tem noindex');
const relativos = [...(e404 || '').matchAll(/(?:\bsrc|\bhref)="([^"]*)"|url\(\s*["']?([^"')]*)/g)].map(m => m[1] ?? m[2])
  .filter(u => !/^(\/|#|data:|https:\/\/www\.projeto2050\.com)/.test(u));
ok(relativos.length === 0, 'nenhum src, href ou url() relativo (achei ' + JSON.stringify(relativos) + ')');

secao('ícone e prévia nas páginas escritas à mão');
const meta = (h, p) => ((h.match(new RegExp('<meta (?:property|name)="' + p + '" content="([^"]*)"')) || [])[1]);
ok(/<link rel="apple-touch-icon" href="\/img\/icone-2050-180\.png">/.test(e404 || ''), '404.html tem o apple-touch-icon');
ok(!/property="og:/.test(e404 || ''), '404.html continua sem og:');
const priv = ler('privacidade/index.html') || '';
const privHead = (priv.match(/<head>[\s\S]*?<\/head>/) || [''])[0];
ok(/<link rel="apple-touch-icon" href="\/img\/icone-2050-180\.png">/.test(privHead), 'privacidade tem o apple-touch-icon');
const privTitulo = (privHead.match(/<title>([^<]*)<\/title>/) || [])[1], privDesc = meta(privHead, 'description');
ok(meta(privHead, 'og:type') === 'website' && meta(privHead, 'og:locale') === 'pt_BR' && meta(privHead, 'og:site_name') === 'Projeto 2050', 'privacidade tem og:type website, og:locale pt_BR e og:site_name Projeto 2050');
ok(meta(privHead, 'og:url') === SITE + 'privacidade/', 'privacidade: og:url é o endereço dela, com www');
ok(!!privTitulo && meta(privHead, 'og:title') === privTitulo && !!privDesc && meta(privHead, 'og:description') === privDesc, 'privacidade: og:title e og:description iguais ao title e à description');
ok(meta(privHead, 'og:image') === SITE + 'img/previa-2.jpg' && meta(privHead, 'og:image:width') === '1200' && meta(privHead, 'og:image:height') === '630' && meta(privHead, 'og:image:alt') === meta(head, 'og:image:alt') && !!meta(head, 'og:image:alt'), 'privacidade: og:image previa-2.jpg 1200 x 630 e o mesmo alt da home');
ok(meta(privHead, 'twitter:card') === 'summary_large_image', 'privacidade: twitter:card summary_large_image');
ok(/<meta name="robots" content="noindex">/.test(e404 || '') && !/noindex/.test(priv), '404 com noindex, privacidade sem');

secao('ícone e imagem de prévia apontam para arquivo que existe');
// o endereço do próprio site vira caminho no repositório (relativo à página, se não começa por / nem por https); variável de modelo ($capa) fica de fora
const noRepo = (u, pagina) => {
  if (u.includes('$')) return null;
  const p = u.replace(/[?#].*$/, '');
  if (/^https:\/\/www\.projeto2050\.com\//.test(p)) return p.slice(SITE.length);
  if (/^[a-z]+:\/\//.test(p) || p.startsWith('data:')) return null;
  return p.startsWith('/') ? p.slice(1) : path.posix.join(path.posix.dirname(pagina), p);
};
const imagensDe = (html, pagina) => {
  const urls = [...html.matchAll(/<link rel="(?:icon|apple-touch-icon)"[^>]*\bhref="([^"]*)"/g)].map(m => m[1])
    .concat([...html.matchAll(/<meta (?:property|name)="(?:og:image|twitter:image)" content="([^"]*)"/g)].map(m => m[1]));
  const ld = (html.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/) || [])[1];
  const anda = v => { if (v && typeof v === 'object') for (const [k, x] of Object.entries(v)) { if (['logo', 'image', 'primaryImageOfPage'].includes(k)) urls.push(typeof x === 'string' ? x : x && x.url); anda(x); } };
  if (ld && !ld.trim().startsWith('$')) anda(JSON.parse(ld));   // o modelo traz só a variável do bloco
  return urls.filter(Boolean).map(u => [u, noRepo(u, pagina)]).filter(x => x[1]);
};
const paginas = ['index.html', '404.html', 'privacidade/index.html'].concat(fs.readdirSync(path.join(raiz, '_modelos')).filter(f => f.endsWith('.html') && !/^(cabecalho|rodape)/.test(f)).map(f => '_modelos/' + f));
for (const pg of paginas) {
  const html = ler(pg) || '', itens = imagensDe(html, pg), faltam = itens.filter(x => !fs.existsSync(path.join(raiz, x[1]))).map(x => x[0]);
  ok(itens.length > 0 && faltam.length === 0, pg + ': ' + itens.length + ' ícone(s) e imagem(ns) de prévia, todos com arquivo (faltam ' + JSON.stringify(faltam) + ')');
}
const geradas = []; const varre = d => { for (const e of fs.readdirSync(path.join(raiz, d), { withFileTypes: true })) { if (e.isDirectory()) varre(d + '/' + e.name); else if (e.name === 'index.html') geradas.push(d + '/' + e.name); } };
varre('blog');
const semAlternativo = geradas.filter(f => /"@id": "https:\/\/www\.projeto2050\.com\/#projeto2050",\s*"name": "Projeto 2050",(?!\s*"alternateName": "2050 Wealth")/.test(ler(f)));
ok(semAlternativo.length === 0, 'todo Organization do projeto nas páginas do blog leva alternateName "2050 Wealth" (sem: ' + JSON.stringify(semAlternativo) + ')');

secao('medição de visitas em toda página publicada, menos na política (que não leva script)');
const medicaoJs = ler('js/medicao.js');
const vMedicao = require('crypto').createHash('sha256').update((medicaoJs || '').replace(/\r\n/g, '\n')).digest('hex').slice(0, 8);
const TAG = '<script src="/js/medicao.js?v=' + vMedicao + '" defer></script>';
const publicadas = [...(sitemap || '').matchAll(/<loc>([^<]*)<\/loc>/g)].map(m => m[1].slice(SITE.length) + 'index.html').concat('404.html').filter(f => f !== 'privacidade/index.html');
const semTag = publicadas.filter(f => { const h = ler(f) || ''; return h.split(TAG).length !== 2 || h.split('medicao.js').length !== 2; });
ok(!priv.includes('<script'), 'a política de privacidade não carrega script nenhum');
ok(medicaoJs !== null && publicadas.length > 1 && semTag.length === 0, 'as ' + publicadas.length + ' páginas (o mapa sem a política, e a 404) carregam medicao.js uma vez, com defer e ?v=' + vMedicao + ' (sem: ' + JSON.stringify(semTag) + ')');
ok(medicaoJs !== null && Buffer.byteLength(medicaoJs.replace(/\r\n/g, '\n')) < 3072, 'js/medicao.js tem menos de 3 KB');

console.log('\n' + (feitos - falhas) + ' de ' + feitos + ' passaram.');
process.exit(falhas ? 1 : 0);
