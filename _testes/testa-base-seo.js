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

console.log('\n' + (feitos - falhas) + ' de ' + feitos + ' passaram.');
process.exit(falhas ? 1 : 0);
