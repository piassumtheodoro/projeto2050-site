"""O roteiro no navegador: abre cada página do mapa do site, em 1.280 e 390 px, sem janela, e confere o que o buscador e o leitor veem.

Serve a raiz do repositório numa porta local, abre as páginas do sitemap.xml mais /404.html e confere em cada uma: um só h1, canonical igual
ao endereço do mapa, JSON-LD que abre como JSON, nenhum erro de console, nenhum pedido que falhou ou voltou 4xx e 5xx, nenhuma imagem quebrada,
nenhuma rolagem horizontal. Onde há botão de cadastro (`data-abrir`), abre a janela e fecha com Esc, sem digitar nada. Tira o print da página inteira. O formulário do site NUNCA é enviado: script.google.com e os pixels de terceiros
são cortados antes de qualquer clique.

Uso:  python -X utf8 .claude/skills/seo-do-site/scripts/roteiro_navegador.py [--saida PASTA] [/caminho/ ...]
Sem caminho, abre tudo. Os prints vão para a pasta temporária do sistema (ou --saida): olhe cada um. Sai com código 1 se algo falhou.
Pede o Playwright:  pip install playwright && playwright install chromium
"""
import argparse
import functools
import http.server
import json
import re
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parents[4]
SITE = 'https://www.projeto2050.com'
LARGURAS = ((1280, 800), (390, 844))
CORTADOS = re.compile(r'script\.google\.com|connect\.facebook\.net|facebook\.com/tr|google-analytics|googletagmanager')


def servir():
    class Quieto(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quieto, directory=str(RAIZ)))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, 'http://127.0.0.1:%d' % s.server_port


def conferir(browser, base, caminho, largura, altura, saida):
    erros, cortados = [], []
    ctx = browser.new_context(viewport={'width': largura, 'height': altura})
    ctx.route(CORTADOS, lambda r: (cortados.append(r.request.url), r.abort() if 'script.google.com' in r.request.url else r.fulfill(status=200, content_type='application/javascript', body='')))
    page = ctx.new_page()
    page.on('console', lambda m: m.type == 'error' and erros.append('console: ' + m.text[:160]))
    page.on('pageerror', lambda e: erros.append('erro de script: ' + str(e)[:160]))
    page.on('requestfailed', lambda r: r.url not in cortados and erros.append('pedido falhou: ' + r.url))
    page.on('response', lambda r: r.status >= 400 and caminho != '/404.html' and erros.append('%d em %s' % (r.status, r.url)))
    page.goto(base + caminho, wait_until='networkidle')
    for y in range(0, page.evaluate('document.body.scrollHeight'), 600):   # as imagens preguiçosas só carregam rolando
        page.evaluate('window.scrollTo(0, %d)' % y)
        page.wait_for_timeout(60)
    page.evaluate('window.scrollTo(0, 0)')
    page.wait_for_timeout(300)
    achado = page.evaluate('''() => ({
        h1: document.querySelectorAll('h1').length,
        canonical: [...document.querySelectorAll('link[rel=canonical]')].map(l => l.href),
        ld: [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => s.textContent),
        quebradas: [...document.images].filter(i => i.complete && i.naturalWidth === 0 && i.offsetParent !== null).map(i => i.getAttribute('src')),
        largura: document.documentElement.scrollWidth - document.documentElement.clientWidth})''')
    esperado = SITE + caminho if caminho != '/404.html' else None
    if achado['h1'] != 1:
        erros.append('h1: são %d, e o certo é 1' % achado['h1'])
    if esperado and achado['canonical'] != [esperado]:
        erros.append('canonical %s, esperado %s' % (achado['canonical'], esperado))
    for bloco in achado['ld']:
        try:
            json.loads(bloco)
        except ValueError as e:
            erros.append('JSON-LD não abre: %s' % e)
    if achado['quebradas']:
        erros.append('imagem quebrada: %s' % achado['quebradas'])
    if achado['largura'] > 0:
        erros.append('rolagem horizontal de %d px' % achado['largura'])
    if page.query_selector('[data-abrir]') and page.query_selector('#dlg'):   # página de produto: abre a janela de cadastro e fecha, sem preencher nem enviar
        page.click('[data-abrir]')
        page.wait_for_timeout(300)
        if not page.evaluate('document.getElementById("dlg").open'):
            erros.append('a janela de cadastro não abriu')
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        if page.evaluate('document.getElementById("dlg").open'):
            erros.append('a janela de cadastro não fechou com Esc')
    nome = (caminho.strip('/').replace('/', '-') or 'inicio') + '-%d.png' % largura
    page.screenshot(path=str(saida / nome), full_page=True)
    ctx.close()
    return erros


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--saida', default='')
    a.add_argument('caminhos', nargs='*')
    a = a.parse_args()
    saida = Path(a.saida) if a.saida else Path(tempfile.mkdtemp(prefix='p2050-prints-'))
    saida.mkdir(parents=True, exist_ok=True)
    mapa = (RAIZ / 'sitemap.xml').read_text(encoding='utf-8')
    caminhos = a.caminhos or [loc.replace(SITE, '') for loc in re.findall(r'<loc>([^<]+)</loc>', mapa)] + ['/404.html']
    servidor, base = servir()
    falhou = False
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for caminho in caminhos:
            for largura, altura in LARGURAS:
                erros = conferir(browser, base, caminho, largura, altura, saida)
                falhou |= bool(erros)
                print(('FALHOU ' if erros else 'ok     ') + '%s em %d px' % (caminho, largura) + ''.join('\n    ' + e for e in erros))
        browser.close()
    servidor.shutdown()
    print('\nprints em ' + str(saida))
    raise SystemExit(1 if falhou else 0)


if __name__ == '__main__':
    main()
