#!/usr/bin/env python3
"""Gerador do blog do Projeto 2050 (PRD 8).

Lê _artigos/*.md, _paginas/*.md (as páginas próprias do PRD 9 e as de produto do PRD 10, que podem não existir), os modelos de
_modelos/ e, do index.html, o menu, o rodapé, o PAISES, as colagens dos cartões e o dateModified e, de js/config.js, o CONFIG.
Escreve a pasta blog/ (dona dela: apaga e escreve de novo), /<slug>/index.html de cada página (só escreve, nunca apaga), o
sitemap.xml e o llms.txt. Nunca escreve no index.html, robots.txt, 404.html, css/, img/, _artigos/ nem _paginas/.

Uso: python -X utf8 _ferramentas/gerar_blog.py          (de qualquer pasta; a raiz é a do repositório)
Sai com código 1 e escreve nada quando há recusa (PRD 8, seção 8.4).
"""
import hashlib
import html
import json
import math
import re
import shutil
import sys
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from string import Template

import markdown
import yaml
from PIL import Image

SITE = 'https://www.projeto2050.com'
PRIMEIRO_NOME = 'Tiago Piassum'
BOTAO = 'Fazer meu planejamento global'
POR_PAGINA = 9
MIN_PARA_CATEGORIAS = 9
MESES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez']
MESES_EXTENSO = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']
E8 = 'o link %s não leva a uma página do site.'
URL_BANCO_MUNDIAL = 'https://data.worldbank.org/indicator/PA.NUS.PPPC.RF'
URL_OWID = 'https://ourworldindata.org/grapher/gdp-price-levels-relative-to-the-us'

# As cinco categorias, com a primeira e a segunda frase de cada página de categoria (PRD 8, 5.3).
CATEGORIAS = [
    ('dolarizacao', 'Dolarização',
     'Quanto do patrimônio ter em dólar, por que a conta parte do que você vai gastar em dólar e como começar.',
     'Os textos trazem a conta do simulador do Projeto 2050, com as premissas à vista, e, quando há, a posição de Tiago Piassum dita como posição dele.'),
    ('comprar-dolar-para-investir', 'Comprar dólar para investir',
     'Quanto comprar de dólar por mês, de uma vez ou aos poucos, a partir da meta que o simulador calcula.',
     'Os textos explicam o método, sem prever o câmbio e sem indicar a hora de comprar.'),
    ('planejamento-patrimonial', 'Planejamento patrimonial',
     'Como organizar o patrimônio pela moeda em que a sua vida vai ser paga, em reais, em dólar ou nas duas.',
     'Os textos tratam do lado financeiro do plano, e holding, herança e imposto sobre herança ficam com o advogado e o contador.'),
    ('viver-fora-e-custo-de-vida', 'Viver fora e custo de vida',
     'Quanto custa a sua vida em outro país pelo poder de compra, e não pelo câmbio, e quanto patrimônio paga essa vida.',
     'Os números vêm do [Banco Mundial](%s) e do simulador do Projeto 2050, que cobre {destinos} destinos com as premissas à vista.' % URL_BANCO_MUNDIAL),
    ('dolar-digital-e-ativos-tokenizados', 'Dólar digital e ativos tokenizados',
     'O que é o dólar digital, o que são ações e ETFs americanos tokenizados e como funciona a autocustódia, com cada termo explicado na primeira vez.',
     'Cada texto traz a fonte oficial com link e mostra o que a peça resolve para quem quer ter parte do patrimônio em dólar.'),
]
CAT_NOME = {s: n for s, n, _, _ in CATEGORIAS}

TRANSPARENCIA_1 = 'Tiago Piassum é CEO da Rivool, plataforma de dólar e ativos digitais.'
TRANSPARENCIA_2 = 'O link para a Rivool nesta página é um link de indicação dele.'
TRANSPARENCIA_3 = 'O simulador é gratuito e não exige conta na Rivool.'
FAIXA_FRASE = 'Sete perguntas para descobrir quanto custa a sua vida em dólar, o patrimônio que paga essa vida e quanto guardar por mês.'
AVISO_CONTAS = 'As contas deste texto são simulações, com as hipóteses à vista em cada uma.'
COMO_FOI_FEITO = 'Os números vêm das fontes acima e do simulador do Projeto 2050 e foram conferidos antes de publicar.'
INDICE_H1 = ('Patrimônio em dólar,', 'com a conta feita')
INDICE_APOIO = ('Quanto ter em dólar, quanto guardar por mês e como planejar o patrimônio em mais de uma moeda. '
                'Textos de Tiago Piassum com a conta do simulador do Projeto 2050 e as fontes à vista.')
INDICE_DESCRICAO = ('Artigos de Tiago Piassum sobre quanto ter em dólar, quanto guardar por mês e planejamento patrimonial '
                    'em mais de uma moeda, com a conta do simulador.')
POLITICA_DESCRICAO = 'Como o site do Projeto 2050 guarda e usa os dados de quem preenche o simulador e os formulários, e como pedir para ver, corrigir ou apagar.'
AUTOR_1 = ('Tiago Piassum é economista pela FURG e CEO da Rivool, plataforma de dólar e ativos digitais. Numa conta só, no nome do cliente, '
           'ela reúne conta em dólar digital que recebe por Pix, renda em dólar com rendimento variável, mais de 400 ações e ETFs '
           'americanos tokenizados (ativos digitais que acompanham o preço de cada ação ou ETF) e, em breve, cartão internacional. '
           'O patrimônio fica em autocustódia, isto é, é do cliente, e só ele assina cada transação.')
AUTOR_2 = 'Fundou a Marco Investimentos, assessoria que saiu do zero ao bilhão de custódia em três anos, e é autor do livro %s.'
LIVRO = 'Declare Independência'
SETA = ('<svg class="seta" viewBox="0 0 24 24" width="%d" height="%d" fill="none" stroke="currentColor" stroke-width="2" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>')

OBRIGATORIOS = ['titulo', 'slug', 'categoria', 'tipo', 'resumo', 'resposta', 'publicado', 'atualizado', 'revisao', 'capa_alt']
ESCOLHAS = {'tipo': ('pergunta', 'guia'), 'revisao': ('trimestral', 'anual')}
BLOCOS = ('conta', 'acao', 'tabela', 'rivool')
BLOCOS_PAGINA = ('destinos', 'destinos-frases')   # só valem em página própria (PRD 9, 8.2); não levam campo, o gerador monta tudo do PAISES
GASTOS_DESTINOS = (10000, 20000, 30000)   # a tabela é a de R$ 20 mil; as frases e a regra do número digitado usam os três (PRD 9, 5.2 e 5.3)
TITULO_FRASES = 'O que a tabela mostra?'
OBRIGATORIOS_PAGINA = ['titulo', 'slug', 'trilha', 'descricao', 'resposta', 'publicado', 'atualizado', 'revisao']
# a página de produto (PRD 10, seção 10): o mesmo cabeçalho, sem a resposta curta e com os textos fixos da abertura
OBRIGATORIOS_PRODUTO = ['titulo', 'slug', 'trilha', 'descricao', 'rotulo', 'h1_forte', 'h1_virada', 'selo', 'botao', 'colagem', 'cadastro',
                        'publicado', 'atualizado', 'revisao']
CADASTROS = ('lista', 'consultoria', 'jovem')
BLOCOS_PRODUTO = ('abertura', 'pontos', 'metodo', 'cadastro')   # só valem no modelo de produto
SLUG_PAGINA = r'[a-z0-9]+(-[a-z0-9]+)*'   # sem "--": o slug vai dentro de um comentário HTML
# a marca que o modelo pagina.html deixa na página; é ela que diz que a pasta é do gerador (PRD 9, 8.3)
MARCA = re.compile(r'﻿?<!doctype html>\r?\n<!-- gerado-por: _ferramentas/gerar_blog\.py, pagina: (%s)\.' % SLUG_PAGINA)   # só vale na linha logo depois do doctype
# o que o gerador escreve na raiz ou o site tem lá por contrato: nenhuma página leva esses nomes, existam ou não na pasta de agora
SLUGS_RESERVADOS = frozenset(('blog', 'sitemap', 'img', 'css', 'fontes', 'privacidade', 'receptor', '404', 'index', 'robots', 'llms', 'cname'))


# ---------------------------------------------------------------------------------------------------------------
# peças pequenas
# ---------------------------------------------------------------------------------------------------------------
def esc(t):
    return html.escape(str(t), quote=False)


def attr(t):
    return html.escape(str(t), quote=True)


def meio_cima(x):
    """O Math.round do index.html: meio para cima (o round do Python arredonda o meio para o par)."""
    return math.floor(x + 0.5)


def n0(x):
    return '{:,}'.format(meio_cima(x)).replace(',', '.')


def num_pt(x, dec=4):
    return ('%.*f' % (dec, x)).rstrip('0').rstrip('.').replace('.', ',')


def data_curta(d):
    return '%d %s %d' % (d.day, MESES[d.month - 1], d.year)


def tempo(d):
    return '<time datetime="%s">%s</time>' % (d.isoformat(), data_curta(d))


def sem_acento(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if not unicodedata.combining(c))
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', t)).strip('-')


def tamanho(arq):
    with Image.open(arq) as im:
        return im.size


def palavras(t):
    return len(re.findall(r'\S+', t))


def tira_markdown(t):
    """O texto escrito, sem os endereços dos links."""
    t = re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', t)
    return re.sub(r'https?://\S+', '', t)


def para_a_data(v):
    if isinstance(v, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', v):
        try:
            return date.fromisoformat(v)
        except ValueError:
            return None
    return None


class Carregador(yaml.SafeLoader):
    """O YAML sem converter nada: data, número, sim e não chegam como o texto escrito (10.000 não vira 10.0, No não vira False)."""


_CONVERTIDOS = {'tag:yaml.org,2002:%s' % n for n in ('timestamp', 'int', 'float', 'bool', 'null')}
Carregador.yaml_implicit_resolvers = {
    k: [(tag, rx) for tag, rx in v if tag not in _CONVERTIDOS] for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()}


class ErroSite(Exception):
    pass


@dataclass
class Resultado:
    recusas: list = field(default_factory=list)   # (arquivo, mensagem)
    avisos: list = field(default_factory=list)
    escrito: bool = False


# ---------------------------------------------------------------------------------------------------------------
# o que se lê do index.html
# ---------------------------------------------------------------------------------------------------------------
@dataclass
class Site:
    config: dict
    paises: dict
    ids: set
    menu: list            # [(href, rotulo, numero)]
    redes: list           # html de cada link do rodapé
    perfis: list          # [(nome, href)] do autor
    ano: str
    aviso_legal: str
    date_modified: str
    og_alt: str
    colagens: dict = None   # {'col-mala': (estilo, papel pardo, texto alternativo)}, lidas dos cartões da página inicial
    raiz: Path = None

    @property
    def cambio(self): return float(self.config['CAMBIO'])
    @property
    def ppc(self): return float(self.config['PPC'])
    @property
    def retorno(self): return float(self.config['RETORNO_REAL_ANO'])
    @property
    def retirada(self): return float(self.config['RETIRADA_MES'])


def ler_config(cfg_js):
    """O bloco CONFIG, que mora em js/config.js (PRD 10, seção 8); o index.html e as páginas de produto o carregam de lá."""
    m = re.search(r'const CONFIG = \{(.*?)\n\};', cfg_js, re.S)
    if not m:
        raise ErroSite('js/config.js: não achei o bloco CONFIG.')
    cfg, textos = {}, set()
    for l in re.finditer(r"""^[ \t]*([A-Z_0-9]+):[ \t]*(?:"([^"]*)"|'([^']*)'|([^,\n]*?))[ \t]*(?:,|//|$)""", m.group(1), re.M):
        cfg[l.group(1)] = next(g for g in l.groups()[1:] if g is not None).strip()
        if l.group(4) is None:
            textos.add(l.group(1))
    for k in ('CAMBIO', 'PPC', 'RETORNO_REAL_ANO', 'RETIRADA_MES'):
        if k not in cfg:
            raise ErroSite('js/config.js: falta CONFIG.%s.' % k)
        if not re.fullmatch(r'\d+(\.\d+)?', cfg[k]):
            raise ErroSite('js/config.js: CONFIG.%s precisa ser um número escrito por inteiro (achei "%s"), e não uma conta nem notação científica.' % (k, cfg[k]))
    for k in ('CONTA_GLOBAL_URL', 'LIVRO_URL', 'POLITICA_URL', 'NEWSLETTER_URL'):
        if k in cfg and k not in textos:
            raise ErroSite('js/config.js: CONFIG.%s precisa ser um texto entre aspas (achei "%s").' % (k, cfg[k]))
    return cfg


# A preposição de PAISES já diz se o nome leva artigo; "em" é o nome sem artigo (Portugal, Singapura, Israel).
ARTIGO_DA_PREP = {'na': 'a', 'no': 'o', 'nas': 'as', 'nos': 'os', 'em': ''}


def ler_paises(idx):
    m = re.search(r'const PAISES = \{(.*?)\n\};', idx, re.S)
    if not m:
        raise ErroSite('index.html: não achei o objeto PAISES.')
    p = {c: (n, prep, float(niv)) for c, n, prep, niv in re.findall(r'([A-Z]{3}):\["([^"]+)","([^"]+)",([\d.]+),"[a-z]+"\]', m.group(1))}
    if not p:
        raise ErroSite('index.html: PAISES sem nenhum país.')
    if len(p) != len(re.findall(r'\b[A-Z]{3}:\[', m.group(1))):
        raise ErroSite('index.html: há país em PAISES que o gerador não lê (a forma é CODIGO:["Nome","prep",nivel,"regiao"]).')
    for n, prep, _ in p.values():
        if prep not in ARTIGO_DA_PREP:
            raise ErroSite('index.html: o país %s em PAISES tem a preposição "%s", e o gerador não sabe o artigo dele (vale na, no, nas, nos e em).' % (n, prep))
    return p


def ler_menu(idx):
    m = re.search(r'<nav class="menu"[^>]*>(.*?)</nav>', idx, re.S)
    if not m:
        raise ErroSite('index.html: não achei o menu (nav.menu).')
    itens = []
    for a in re.finditer(r'<a\b([^>]*)>(.*?)</a>', m.group(1), re.S):
        href = re.search(r'href="([^"]*)"', a.group(1))
        rot = re.search(r'<span>(.*?)</span>', a.group(2), re.S)
        if not (href and rot):
            raise ErroSite('index.html: um item do menu (nav.menu) não tem href ou span: %s' % re.sub(r'\s+', ' ', a.group(0))[:80])
        num = re.search(r'<sup>(.*?)</sup>', a.group(2), re.S)
        itens.append((('/' + href.group(1)) if href.group(1).startswith('#') else href.group(1), rot.group(1), num.group(1) if num else ''))
    return itens


def ler_rodape(idx, cfg):
    m = re.search(r'<footer class="rodape".*?</footer>', idx, re.S)
    if not m:
        raise ErroSite('index.html: não achei o rodapé.')
    rod = m.group(0)
    nav = re.search(r'<nav class="redes"[^>]*>(.*?)</nav>', rod, re.S)
    legal = re.search(r'<p class="legal">(.*?)</p>', rod, re.S)
    ano = re.search(r'<span id="ano">(\d{4})</span>', rod)
    if not (nav and legal and ano):
        raise ErroSite('index.html: o rodapé não tem as redes, o aviso legal e o ano.')
    redes, perfis = [], []
    for a in re.finditer(r'<a\b[^>]*>.*?</a>', nav.group(1), re.S):
        tag = a.group(0)
        if 'id="news-link"' in tag:
            if not cfg.get('NEWSLETTER_URL'):
                continue
            tag = re.sub(r'\s+id="news-link"|\s+hidden(?=[\s>])', '', tag).replace('href="#"', 'href="%s"' % attr(cfg['NEWSLETTER_URL']), 1)
        redes.append(tag)
        href = re.search(r'href="([^"]*)"', tag)
        if not href:
            raise ErroSite('index.html: um link das redes do rodapé não tem href: %s' % re.sub(r'\s+', ' ', tag)[:80])
        href = href.group(1)
        for dom, nome in (('instagram.com', 'Instagram'), ('linkedin.com', 'LinkedIn'), ('youtube.com', 'YouTube')):
            if dom in href:
                perfis.append((nome, href))
    return redes, perfis, ano.group(1), legal.group(1)


def ler_colagens(idx):
    """A colagem de cada cartão de produto da página inicial: o estilo, o papel pardo e o texto alternativo. A página de produto usa a mesma."""
    rx = (r'<div class="cartao-v"[^>]*>\s*<figure class="colagem[^"]*" style="([^"]*)">\s*<img class="col-pardo" src="img/([^"]+)"[^>]*>\s*'
          r'<img class="col-obj" src="img/([^"]+)\.webp" alt="([^"]*)"')
    return {m.group(3): (m.group(1), m.group(2), html.unescape(m.group(4))) for m in re.finditer(rx, idx)}


def ler_site(raiz):
    idx = (raiz / 'index.html').read_text(encoding='utf-8')
    cfg_js = raiz / 'js' / 'config.js'
    if not cfg_js.exists():
        raise ErroSite('js/config.js: o arquivo não existe (o CONFIG saiu do index.html para ele).')
    cfg = ler_config(cfg_js.read_text(encoding='utf-8'))
    redes, perfis, ano, legal = ler_rodape(idx, cfg)
    dm = re.search(r'"dateModified"\s*:\s*"(\d{4}-\d{2}-\d{2})', idx)
    if not dm:
        raise ErroSite('index.html: não achei o dateModified do bloco de dados estruturados.')
    alt = re.search(r'<meta property="og:image:alt" content="([^"]*)"', idx)
    return Site(cfg, ler_paises(idx), set(re.findall(r'\bid="([^"]+)"', idx)), ler_menu(idx), redes, perfis, ano, legal, dm.group(1),
                alt.group(1) if alt else '', ler_colagens(idx), raiz)


# ---------------------------------------------------------------------------------------------------------------
# o estilo comum e os tokens (PRD 8, 8.5)
# ---------------------------------------------------------------------------------------------------------------
def tokens_de(css):
    """{'': tokens do :root, '(min-width:760px)': tokens do :root dentro de @media (min-width:760px)}."""
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    out = {'': {}, '(min-width:760px)': {}}
    def pega(corpo):
        return {n: re.sub(r'\s+', ' ', v.strip()) for n, v in re.findall(r'(--[\w-]+)\s*:\s*([^;]+?)\s*(?:;|$)', corpo.strip())}
    m = re.search(r'@media\s*\(min-width:760px\)\s*\{\s*:root\s*\{([^}]*)\}\s*\}', css)
    if m:
        out['(min-width:760px)'] = pega(m.group(1))
        css = css[:m.start()] + css[m.end():]
    m = re.search(r':root\s*\{([^}]*)\}', css)
    if m:
        out[''] = pega(m.group(1))
    return out


def comparar_tokens(index_html, site_css):
    """Lista de diferenças entre os tokens do index.html e os do css/site.css, dizendo qual mudou e de que lado."""
    estilo = '\n'.join(re.findall(r'<style>(.*?)</style>', index_html, re.S))
    a, b = tokens_de(estilo), tokens_de(site_css)
    dif = []
    for ctx in ('', '(min-width:760px)'):
        onde = ' em @media (min-width:760px)' if ctx else ''
        for nome in sorted(set(a[ctx]) | set(b[ctx])):
            if nome not in b[ctx]:
                dif.append('%s%s falta no css/site.css (index.html=%s)' % (nome, onde, a[ctx][nome]))
            elif nome not in a[ctx]:
                dif.append('%s%s falta no index.html (css/site.css=%s)' % (nome, onde, b[ctx][nome]))
            elif a[ctx][nome] != b[ctx][nome]:
                dif.append('%s%s mudou: index.html=%s, css/site.css=%s' % (nome, onde, a[ctx][nome], b[ctx][nome]))
    return dif


MARCA_REGRAS = 'páginas de produto: regras copiadas do index.html'   # o comentário que abre a seção copiada do css/site.css


def regras_de(css):
    """Cada regra de primeiro nível (e cada @media, @supports ou @keyframes inteiro) do CSS, sem comentário e com o espaço normalizado."""
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    regras, i = [], 0
    while i < len(css):
        if css[i].isspace():
            i += 1
            continue
        j, prof = i, 0
        while j < len(css):
            if css[j] == '{':
                prof += 1
            elif css[j] == '}':
                prof -= 1
                if prof == 0:
                    j += 1
                    break
            j += 1
        regras.append(re.sub(r'\s+', ' ', css[i:j]).strip())
        i = j
    return regras


def secao_copiada(site_css):
    """As regras da seção do css/site.css que abre em MARCA_REGRAS (o comentário inteiro), ou None se a seção não existe."""
    i = site_css.find(MARCA_REGRAS)
    return regras_de(site_css[site_css.rfind('/*', 0, i):]) if i >= 0 else None


def comparar_regras(index_html, site_css):
    """Lista de diferenças entre as regras copiadas para o css/site.css (a seção que abre em MARCA_REGRAS) e as do index.html."""
    copiadas = secao_copiada(site_css)
    if copiadas is None:
        return ['css/site.css: falta a seção "%s".' % MARCA_REGRAS]
    casa = regras_de('\n'.join(re.findall(r'<style>(.*?)</style>', index_html, re.S)))
    seletor = lambda r: r.split('{')[0].strip()
    dif = ['%s: a regra do css/site.css é diferente da do index.html, ou não existe mais lá' % seletor(r) for r in copiadas if r not in casa]
    donos = {seletor(r) for r in copiadas if not r.startswith('@')}
    dif += ['%s: o index.html tem uma regra que o css/site.css não copiou (%s)' % (seletor(r), r[:60]) for r in casa
            if not r.startswith('@') and seletor(r) in donos and r not in copiadas]
    return dif


# ---------------------------------------------------------------------------------------------------------------
# a conta do simulador (PRD 8, 4.10), com as constantes lidas do index.html
# ---------------------------------------------------------------------------------------------------------------
def patrimonio_texto(x):
    if meio_cima(x / 1e3) >= 1000:
        m = meio_cima(x / 1e4) / 100
        return 'cerca de US$ %s %s' % (('%.2f' % m).replace('.', ','), 'milhão' if m < 2 else 'milhões')
    return 'cerca de US$ %s mil' % n0(x / 1e3)


def cambio_texto(site):
    return ('%.2f' % site.cambio if round(site.cambio, 2) == site.cambio else repr(site.cambio)).replace('.', ',')


def calcular_conta(site, destino, custo, anos):
    nome, prep, nivel = site.paises[destino]
    usd = custo / site.ppc * nivel
    ref = custo / site.cambio
    pat = usd / site.retirada
    r_ret, r_ano = num_pt(site.retirada * 100, 3) + '%', num_pt(site.retorno * 100, 3) + '%'
    cambio_txt = cambio_texto(site)
    passos = [
        ('01', 'Poder de compra, não câmbio',
         'R$ %s por mês no Brasil compram %s %s o mesmo que US$ %s por mês. Pelo câmbio de referência do simulador, R$ %s, seriam US$ %s.'
         % (n0(custo), prep, nome, n0(usd), cambio_txt, n0(ref)),
         'R$ %s ÷ %s × %s = US$ %s por mês' % (n0(custo), num_pt(site.ppc), num_pt(nivel), n0(usd))),
        ('02', 'A regra de retirada', 'O patrimônio que paga essa vida é o custo mensal em dólar dividido por %s ao mês.' % r_ret,
         'US$ %s ÷ %s ao mês = %s' % (n0(usd), r_ret, patrimonio_texto(pat))),
    ]
    if anos:
        prazo = '%d %s' % (anos, 'ano' if anos == 1 else 'anos')
        i = (1 + site.retorno) ** (1 / 12) - 1
        ap = pat / (((1 + i) ** (12 * anos) - 1) / i)
        brl = meio_cima(ap * site.cambio / 10) * 10
        passos.append(('03', 'Quanto guardar por mês',
                       'Partindo do zero, com %s de prazo e a hipótese de %s ao ano acima da inflação, em dólar.' % (prazo, r_ano),
                       '%s em %s = US$ %s por mês' % (patrimonio_texto(pat), prazo, n0(ap))))
        resultado = ('Quanto guardar por mês', 'US$ %s por mês' % n0(ap), 'R$ %s no câmbio de referência' % n0(brl))
    else:
        resultado = ('Patrimônio que paga essa vida', 'US$ %s' % n0(pat), None)
    legenda = ('Média nacional de cada país, sem o ajuste por estado que o simulador faz. Hipóteses do simulador do Projeto 2050, '
               'câmbio de referência de R$ %s (premissa fixa do simulador), paridade de poder de compra do <a href="%s" target="_blank" rel="noopener">Banco Mundial</a> (2024), '
               '%s ao ano acima da inflação, em dólar, e retirada de %s ao mês.' % (cambio_txt, URL_BANCO_MUNDIAL, r_ano, r_ret))
    premissas = '|'.join(repr(float(x)) for x in (site.cambio, site.ppc, site.retorno, site.retirada, nivel))
    return passos, resultado, legenda, premissas


# ---------------------------------------------------------------------------------------------------------------
# os blocos da página (funções separadas, para as páginas da parte 5 usarem as mesmas)
# ---------------------------------------------------------------------------------------------------------------
def html_conta(site, d):
    passos, res, legenda, premissas = calcular_conta(site, d['destino'], d['custo'], d.get('anos'))
    ps = ''.join('<article class="passo"><div class="n">%s</div><h3>%s</h3><p>%s</p><code>%s</code></article>' % (n, esc(t), esc(p), esc(f))
                 for n, t, p, f in passos)
    r = '<div class="cb-res"><span class="rot">%s</span><span class="val">%s</span>%s</div>' % (
        esc(res[0]), esc(res[1]), '<span class="brl">%s</span>' % esc(res[2]) if res[2] else '')
    return ('<div class="conta-bloco" data-fundo="tinta" data-premissas="%s"><p class="cb-t">A conta, passo a passo</p>'
            '<div class="cb-passos">%s</div>%s<p class="legal">%s</p></div>' % (premissas, ps, r, legenda))


def html_botao(href):
    return '<a class="btn" href="%s"><span>%s</span>%s</a>' % (attr(href), BOTAO, SETA % (18, 18))


def html_acao(frase, utm, colagem):
    (c_obj, c_pardo) = colagem
    return ('<div class="acao-bloco" data-fundo="tinta"><p class="ac-t">Faça a sua conta</p><p class="ac-f">%s</p>%s'
            '<figure class="colagem acao-col" style="--giro:-5deg;--pr:7deg;--px:-8%%;--py:22%%;--ps:84%%">'
            '<img class="col-pardo" src="/img/papel-pardo-a.webp" alt="" width="%d" height="%d" loading="lazy">'
            '<img class="col-obj" src="/img/col-calculadora.webp" alt="" width="%d" height="%d" loading="lazy"></figure></div>'
            % (esc(frase), html_botao(utm), c_pardo[0], c_pardo[1], c_obj[0], c_obj[1]))


def html_faixa(utm):
    return ('<div class="faixa" data-fundo="tinta"><div><p class="ac-t">Faça a sua conta</p><p class="ac-f">%s</p></div>%s</div>'
            % (esc(FAIXA_FRASE), html_botao(utm)))


def transparencia(site, com_link=True):
    """A frase do item A. A segunda frase só vale onde há link de indicação na página e ele existe."""
    return ' '.join([TRANSPARENCIA_1] + ([TRANSPARENCIA_2] if com_link and site.config.get('CONTA_GLOBAL_URL') else []) + [TRANSPARENCIA_3])


def html_rivool(site, texto):
    url = site.config.get('CONTA_GLOBAL_URL')
    link = ('<a class="link" href="%s" target="_blank" rel="sponsored noopener">Conhecer a Rivool<span aria-hidden="true">%s</span></a>'
            % (attr(url), SETA % (16, 16))) if url else ''
    return '<div class="rivool"><p>%s</p>%s<p class="legal">%s</p></div>' % (esc(texto), link, esc(transparencia(site)))


def celula(c):
    # na célula, a moeda não se separa do número quando a coluna aperta no celular
    return re.sub(r'(US\$|R\$) (?=\d)', r'\1&nbsp;', esc(c))


def html_tabela(d, como_a_inicial=False):
    """como_a_inicial: a marcação da tabela da página inicial (legenda em caption, destino em th de linha), e a legenda sai só uma vez."""
    cols, linhas = d['colunas'], d['linhas']
    cel = lambda i, c: ('<th scope="row">%s</th>' if como_a_inicial and i == 0 else '<td>%s</td>') % celula(c)
    rotulo = 'Tabela dos %d destinos' % len(linhas) if como_a_inicial else 'Tabela, %s' % attr(d['legenda'])   # com caption a legenda já está dita
    t = ('<div class="tb" role="region" tabindex="0" aria-label="%s"><table>%s<thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
         % (rotulo, '<caption>%s</caption>' % esc(d['legenda']) if como_a_inicial else '',
            ''.join('<th scope="col">%s</th>' % esc(c) for c in cols),
            ''.join('<tr>%s</tr>' % ''.join(cel(i, c) for i, c in enumerate(l)) for l in linhas)))
    legenda = '' if como_a_inicial else '<span>%s</span>' % esc(d['legenda'])
    return t + '<p class="legal">%s<a href="%s" target="_blank" rel="noopener">%s</a></p>' % (legenda, attr(d['fonte_url']), esc(d['fonte']))


def destinos_ordenados(site, gasto=GASTOS_DESTINOS[1]):
    """(nome, nível, custo por mês em US$ sem arredondar), do menor custo ao maior: a conta e a ordem de gerar_tabela_destinos.js."""
    return sorted(((n, niv, gasto / site.ppc * niv) for n, _, niv in site.paises.values()), key=lambda l: (l[2], sem_acento(l[0]), l[0]))


def nivel_de(site, nome):
    return next((niv for n, _, niv in site.paises.values() if n == nome), None)


def com_artigo(site, nome):
    a = ARTIGO_DA_PREP[next(p for n, p, _ in site.paises.values() if n == nome)]
    return '%s %s' % (a, nome) if a else nome


def no_plural(site, nome):
    return next(p for n, p, _ in site.paises.values() if n == nome) in ('nos', 'nas')


def usd_nb(x):
    return 'US$\xa0' + n0(x)


def html_destinos(site):
    legenda = ('Quanto custa por mês, em dólar, a vida de quem gasta R$\xa020.000 por mês no Brasil, na média nacional, e o patrimônio que paga essa vida '
               'pela regra de retirada de %s%% ao mês. Do menor custo ao maior.' % num_pt(site.retirada * 100, 3))
    linhas = destinos_ordenados(site)
    # fechada como na página inicial: 65 linhas abertas empurram o texto para longe (pedido do Leonardo, 30/11/2026)
    return ('<details class="tabela"><summary><span class="t-fechada">Ver os %d destinos</span><span class="t-aberta">Fechar a tabela</span></summary>' % len(linhas)
            + html_tabela({
                'colunas': ['Destino', 'Nível de preços (EUA = 1)', 'Custo por mês, US$', 'Patrimônio, US$'],
                'linhas': [[nome, ('%.4f' % niv).replace('.', ','), n0(mes), n0(mes / site.retirada)] for nome, niv, mes in linhas],
                'legenda': legenda, 'fonte': 'Banco Mundial, via Our World in Data', 'fonte_url': URL_OWID}, como_a_inicial=True)
            + '</details>')


def primeira_maiuscula(s):
    return s[:1].upper() + s[1:]


def lista_pt(nomes):
    return nomes[0] if len(nomes) == 1 else '%s e %s' % (', '.join(nomes[:-1]), nomes[-1])


def html_frases_destinos(site):
    """As cinco frases da /dados/ (PRD 9, 5.2), com os valores da conta; 10 e 30 mil saem do gasto, e não do valor já arredondado."""
    linhas = destinos_ordenados(site)
    baixo, medio, alto = GASTOS_DESTINOS
    ref, acima = medio / site.cambio, [n for n, niv, _ in linhas if niv > 1]
    menos, pt = sum(1 for _, _, mes in linhas if mes < ref), nivel_de(site, 'Portugal')
    frases = [
        'O destino de menor custo %s %s, com %s por mês, e o de maior custo %s %s, com %s.'
        % ('são' if no_plural(site, linhas[0][0]) else 'é', com_artigo(site, linhas[0][0]), usd_nb(linhas[0][2]),
           'são' if no_plural(site, linhas[-1][0]) else 'é', com_artigo(site, linhas[-1][0]), usd_nb(linhas[-1][2])),
        'Em %d dos %d destinos, a vida custa menos em dólar do que os mesmos R$\xa020.000 convertidos pelo câmbio de referência do simulador, R$\xa0%s, que dão %s. '
        'Nos outros %d, custa mais.' % (menos, len(linhas), cambio_texto(site), usd_nb(ref), len(linhas) - menos),
        ('%s %s nível de preços acima do dos Estados Unidos.' % (primeira_maiuscula(lista_pt([com_artigo(site, n) for n in acima])), 'têm' if len(acima) > 1 or no_plural(site, acima[0]) else 'tem')) if acima
        else 'Nenhum destino tem nível de preços acima do dos Estados Unidos.',
        'Para quem gasta R$\xa010.000 por mês, os valores são a metade, e para quem gasta R$\xa030.000, uma vez e meia. Em Portugal, %s e %s por mês.'
        % (usd_nb(baixo / site.ppc * pt), usd_nb(alto / site.ppc * pt)),
        'A conta é o gasto em reais dividido por %s, o fator de poder de compra do Brasil, e multiplicado pelo nível de preços do destino.' % num_pt(site.ppc)]
    return '\n'.join('<p>%s</p>' % esc(f) for f in frases)


def valores_da_tabela(site):
    """Os custos e patrimônios inteiros que a tabela gera para R$ 10, 20 e 30 mil."""
    v = set()
    for g in GASTOS_DESTINOS:
        for _, _, mes in destinos_ordenados(site, g):
            v |= {meio_cima(mes), meio_cima(mes / site.retirada)}
    return v


def html_resposta(a):
    return ('<div class="resposta" data-fundo="tinta"><p class="rotulo"><span>Resposta curta</span></p>%s<p>%s</p></div>'
            % ('<span class="numero">%s</span>' % esc(a.numero) if a.numero else '', esc(a.resposta)))


def html_linha_autor(a):
    s = ('<p class="autor-l"><span class="quem"><img src="/img/tiago-avatar.webp" alt="" width="28" height="28"><span>Por '
         '<a href="/#sobre">%s</a></span></span><span class="sep sep1" aria-hidden="true">·</span><span>Publicado em %s</span>' % (PRIMEIRO_NOME, tempo(a.publicado)))
    if a.atualizado > a.publicado:
        s += '<span class="sep" aria-hidden="true">·</span><span>Atualizado em %s</span>' % tempo(a.atualizado)
    return s + '</p>'


def html_sumario(a):
    itens = [(i, t) for t, i in a.h2s] + ([('perguntas-frequentes', 'Perguntas frequentes')] if a.perguntas else [])
    if not itens:
        return ''
    lis = ''.join('<li><a href="#%s"><span class="n">%02d</span><span>%s</span></a></li>' % (i, n + 1, esc(t)) for n, (i, t) in enumerate(itens))
    return ('<details class="sumario" open><summary>Neste artigo</summary><ol>%s</ol></details>\n'
            '<script>\nvar s=document.querySelector(".sumario");\n'
            'if(s&&matchMedia("(max-width:759px)").matches)s.removeAttribute("open");\n</script>' % lis)


def html_faq(a):
    if not a.perguntas:
        return ''
    its = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (esc(p['pergunta']), esc(p['resposta'])) for p in a.perguntas)
    return '<h2 id="perguntas-frequentes">Perguntas frequentes</h2><div class="faq">%s</div>' % its


def html_fontes(a):
    if not a.fontes:   # PRD 9, 4.1: sem fontes, sem o bloco, sem "Como este texto foi feito" e sem o aviso das contas
        return ''
    its = ''.join('<li><a href="%s" target="_blank" rel="noopener">%s</a><span>lido em %s</span></li>' % (attr(f['url']), esc(f['nome']), data_curta(f['lido_em_d']))
                  for f in a.fontes)
    feito = '<b>Como este texto foi feito.</b> ' + COMO_FOI_FEITO
    if a.atualizado > a.publicado:
        feito += ' Atualizado em %s. %s' % (data_curta(a.atualizado), esc(a.mudanca))
    return ('<div class="fontes"><p class="rotulo"><span>Fontes</span></p><ul>%s</ul></div><p class="legal">%s</p><p class="legal">%s</p>'
            % (its, feito, esc(AVISO_CONTAS)))


def html_autor(site, com_transparencia):
    livro = site.config.get('LIVRO_URL')
    nome = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (attr(livro), LIVRO) if livro else LIVRO
    redes = ' <span aria-hidden="true">·</span> '.join('<a class="link" href="%s" target="_blank" rel="me noopener">%s</a>' % (attr(h), n) for n, h in site.perfis)
    return ('<div class="autor-b"><img src="/img/tiago-avatar.webp" alt="%s" width="96" height="96" loading="lazy"><div><b>%s</b><p>%s</p><p>%s</p>%s%s</div></div>'
            % (PRIMEIRO_NOME, PRIMEIRO_NOME, esc(AUTOR_1), AUTOR_2 % nome, '<p class="redes-linha">%s</p>' % redes if redes else '',
               '<p class="legal">%s</p>' % esc(transparencia(site, False)) if com_transparencia else ''))


def html_cartao(a, link_categoria, eager=False, sizes='(min-width:980px) 373px, (min-width:760px) 45vw, 100vw'):
    tag = '<span class="tag">%s</span>' % (('<a href="/blog/categoria/%s/">%s</a>' % (a.categoria, CAT_NOME[a.categoria])) if link_categoria else CAT_NOME[a.categoria])
    return ('<article class="cartao clicavel"><img class="card-capa" src="/img/blog/%s-640.jpg" srcset="/img/blog/%s-640.jpg 640w, /img/blog/%s.jpg 1200w" '
            'sizes="%s" alt="" width="640" height="360"%s>'
            '<div class="cartao-c">%s<h2><a href="/blog/%s/">%s</a></h2><p class="res">%s</p><p class="meta">%s · %s · %d min de leitura</p></div></article>'
            % (a.slug, a.slug, a.slug, sizes, '' if eager else ' loading="lazy"', tag, a.slug, esc(a.titulo), esc(a.resumo), PRIMEIRO_NOME, data_curta(a.publicado), a.minutos))


def html_paginacao(pagina, total):
    if total <= 1:
        return ''
    def href(n):
        return '/blog/' if n == 1 else '/blog/pagina/%d/' % n
    its = ['<a href="%s">Anterior</a>' % href(pagina - 1)] if pagina > 1 else []
    its += ['<a href="%s"%s>%d</a>' % (href(n), ' aria-current="page"' if n == pagina else '', n) for n in range(1, total + 1)]
    its += ['<a href="%s">Próxima</a>' % href(pagina + 1)] if pagina < total else []
    return '<nav class="pag" aria-label="Paginação">%s</nav>' % ''.join(its)


def html_filtros(categorias_com_artigo, ativa=None):
    todos = '<a class="btn peq" href="/blog/"%s><span>Todos</span></a>' % (' aria-current="page"' if ativa is None else '')
    return '<nav class="filtros" aria-label="Categorias">%s%s</nav>' % (todos, ''.join(
        '<a href="/blog/categoria/%s/"><span>%s</span></a>' % (s, CAT_NOME[s]) for s in categorias_com_artigo))


def md_para_html(t):
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: '<a href="%s">%s</a>' % (attr(m.group(2)), esc(m.group(1))), esc(t).replace('&amp;', '&'))


# ---------------------------------------------------------------------------------------------------------------
# o arquivo do artigo (PRD 8, seção 7) e as recusas (8.4)
# ---------------------------------------------------------------------------------------------------------------
@dataclass
class Artigo:
    stem: str
    recusas: list = field(default_factory=list)
    slug: str = ''
    titulo: str = ''
    categoria: str = ''
    resumo: str = ''
    resposta: str = ''
    numero: str = ''
    publicado: date = None
    atualizado: date = None
    mudanca: str = ''
    revisao: str = ''
    capa_alt: str = ''
    perguntas: list = field(default_factory=list)
    fontes: list = field(default_factory=list)
    nodes: list = field(default_factory=list)   # ('h2', texto, id) ('h3', texto) ('prosa', md) ('bloco', nome, dados, posição)
    h2s: list = field(default_factory=list)     # [(texto, id)]
    textos: list = field(default_factory=list)  # [(texto, isento_de_T7)]
    links: list = field(default_factory=list)   # o href de cada link do corpo, como o Markdown o gerou
    imagens: list = field(default_factory=list)  # o src de cada imagem do corpo
    capa: tuple = (1200, 675)
    minutos: int = 1
    eh_pagina: bool = False                    # página própria (PRD 9): _paginas/<slug>.md, sem capa, sem categoria
    trilha: str = ''
    descricao: str = ''
    continue_: list = field(default_factory=list)   # os slugs de artigo do "Continue lendo" fixo da página
    modelo: str = ''                           # 'produto' (PRD 10) ou '' (a página do PRD 9)
    rotulo: str = ''
    h1_forte: str = ''
    h1_virada: str = ''
    selo: str = ''
    botao: str = ''
    colagem: str = ''
    cadastro: str = ''
    abertura: str = ''                         # o parágrafo do bloco abertura

    @property
    def utm(self):
        return utm_pagina(self.slug) if self.eh_pagina else utm_artigo(self.slug)

    def recusa(self, msg):
        if msg not in self.recusas:
            self.recusas.append(msg)


REGRAS_TEXTO = [
    ('T1', re.compile(r'—|(?<=\s)–(?=\s)'), 'troque o travessão em "%s" por vírgula ou ponto.', 15),
    ('T2', re.compile(r':'), 'o texto tem dois-pontos em "%s". Quebre em duas frases ou troque por vírgula.', 15),
    ('T3', re.compile(r'(?<!\w)(?:garantia|garantido|garante|sem risco|risco zero|baixo risco|como renda fixa|liquidez imediata|saque imediato|regulada pela CVM)(?!\w)'
                      r'|(?<!\w)(?:rende|rendimento de)\s+(?:(?:até|cerca de|mais de|quase)\s+)?(?:US\$|R\$)?\s*\d[\d.,]*%?', re.I),
     'promessa não entra. Achei "%s".', 0),
    ('T4', re.compile(r'(?<!\w)(?:para sempre|perp[eé]tu(?:o|a)s?)(?!\w)', re.I), 'a regra de retirada se descreve como a página inicial descreve. Achei "%s".', 0),
    ('T5', re.compile(r'(?<!\w)66 (?:países|destinos)(?!\w)', re.I), 'o número de destinos sai da contagem do simulador. Achei "%s".', 0),
    ('T6', re.compile(r'(?<!\w)(?:tu|teu|tua|teus|tuas|contigo)(?!\w)', re.I), 'o site fala "você". Achei "%s".', 0),
    ('T7', re.compile(r'(?<!\w)(?:eu|meu|minha|meus|minhas|comigo)(?!\w)', re.I), 'a posição do Tiago se escreve em terceira pessoa. Achei "%s".', 0),
]


def regras_de_texto(a):
    for cod, rx, msg, contexto in REGRAS_TEXTO:
        for texto, isento7 in a.textos:
            if cod == 'T7' and isento7:
                continue
            texto = re.sub(r'\s+', ' ', texto)   # quebra de linha, espaço duplo e espaço não separável contam como um espaço
            for m in rx.finditer(texto):
                if contexto:
                    trecho = re.sub(r'\s+', ' ', texto[max(0, m.start() - contexto):m.end() + contexto]).strip()
                else:
                    trecho = m.group(0)
                a.recusa(msg % trecho)


def cabecalho_e_corpo(texto):
    m = re.match(r'---\n(.*?)\n---[ \t]*(?:\n(.*))?\Z', texto, re.S)
    return (m.group(1), m.group(2) or '') if m else (None, texto)


def ler_artigo(caminho, raiz, pagina=False):
    a = Artigo(stem=caminho.stem, eh_pagina=pagina)
    texto = caminho.read_text(encoding='utf-8-sig').replace('\r\n', '\n')
    cab, corpo = cabecalho_e_corpo(texto)
    if cab is None:
        a.recusa('o cabeçalho YAML não abre: o arquivo precisa começar com uma linha --- e fechar o cabeçalho com outra.')
        return a
    try:
        h = yaml.load(cab, Loader=Carregador)
        if not isinstance(h, dict):
            raise yaml.YAMLError('o cabeçalho não é uma lista de campos')
    except yaml.YAMLError as e:
        a.recusa('o cabeçalho YAML não abre: %s' % str(e).splitlines()[0])
        return a   # sem cabeçalho não há campo para conferir: uma recusa, e não uma por campo

    def campo(nome):
        a.recusa('falta o campo %s, ou a data %s não está em AAAA-MM-DD.' % (nome, nome))

    modelo = str(h.get('modelo') or '').strip() if pagina else ''
    if modelo and modelo != 'produto':
        a.recusa('o campo modelo só aceita produto.')
    a.modelo = 'produto' if modelo == 'produto' else ''
    for nome in (OBRIGATORIOS_PRODUTO if a.modelo else OBRIGATORIOS_PAGINA if pagina else OBRIGATORIOS):
        v = h.get(nome)
        if nome in ('publicado', 'atualizado'):
            d = para_a_data(v)
            if d is None:
                campo(nome)
            setattr(a, nome, d)
        elif v is None or not str(v).strip() or isinstance(v, (list, dict)) or (nome in ESCOLHAS and str(v).strip() not in ESCOLHAS[nome]):
            campo(nome)
        else:
            setattr(a, nome, str(v).strip())
    a.numero = '' if pagina else str(h.get('numero') or '').strip()
    a.mudanca = str(h.get('mudanca') or '').strip()
    if a.publicado and a.atualizado and a.atualizado > a.publicado and not a.mudanca:
        campo('mudanca')
    if a.publicado and a.atualizado and a.atualizado < a.publicado:
        campo('atualizado')

    fontes = h.get('fontes')
    if a.modelo and (fontes not in (None, '', []) or h.get('continue') not in (None, '', [])):
        a.recusa('a página de produto não leva fontes nem continue.')
    elif pagina and fontes in (None, '', []):
        pass   # PRD 9, 4.1: a página pode não ter fontes
    elif not isinstance(fontes, list) or not fontes:
        campo('fontes')
    else:
        for i, f in enumerate(fontes, 1):
            f = f if isinstance(f, dict) else {}
            for k in ('nome', 'url', 'lido_em'):
                if k == 'lido_em':
                    if para_a_data(f.get(k)) is None:
                        campo('fontes[%d].lido_em' % i)
                elif not str(f.get(k) or '').strip():
                    campo('fontes[%d].%s' % (i, k))
            if str(f.get('url') or '').strip() and not str(f['url']).strip().startswith('https://'):
                a.recusa(E8 % str(f['url']).strip())
            elif all(str(f.get(k) or '').strip() for k in ('nome', 'url')) and para_a_data(f.get('lido_em')):
                a.fontes.append({'nome': str(f['nome']).strip(), 'url': str(f['url']).strip(), 'lido_em_d': para_a_data(f['lido_em'])})
    perguntas = h.get('perguntas')
    if perguntas not in (None, ''):
        if not isinstance(perguntas, list):
            campo('perguntas')
        else:
            for i, p in enumerate(perguntas, 1):
                p = p if isinstance(p, dict) else {}
                for k in ('pergunta', 'resposta'):
                    if not str(p.get(k) or '').strip():
                        campo('perguntas[%d].%s' % (i, k))
                if all(str(p.get(k) or '').strip() for k in ('pergunta', 'resposta')):
                    a.perguntas.append({'pergunta': str(p['pergunta']).strip(), 'resposta': str(p['resposta']).strip()})

    if a.slug and pagina and a.slug[0] in '_.':
        a.recusa('o slug %s não pode começar com _ nem com ponto.' % a.slug)
    elif a.slug and pagina and a.slug != a.stem:
        a.recusa('o slug %s não é o nome do arquivo.' % a.slug)
    elif a.slug and pagina and not re.fullmatch(SLUG_PAGINA, a.slug):
        a.recusa('o slug %s só pode ter letras minúsculas, números e hífen simples.' % a.slug)
    elif a.slug and (a.slug != a.stem or not re.fullmatch(r'[a-z0-9-]+', a.slug)):
        a.recusa('o slug precisa ser igual ao nome do arquivo e não pode repetir outro artigo.')
    if a.categoria and a.categoria not in CAT_NOME:
        a.recusa('a categoria %s não existe.' % a.categoria)
    if pagina:
        valida_pagina(a, h.get('continue'))

    # os textos que as regras T1 a T7 leem: cabeçalho e corpo, sem endereço
    for nome in (('descricao', 'trilha', 'resposta', 'mudanca') + (('rotulo', 'h1_forte', 'h1_virada', 'selo', 'botao') if a.modelo else ())
                 if pagina else ('resumo', 'resposta', 'numero', 'mudanca', 'capa_alt')):
        a.textos.append((getattr(a, nome), False))
    a.textos.append((a.titulo, True))
    for p in a.perguntas:
        # na página de produto a resposta pode levar link [texto](/endereço/): o endereço não é texto, e o link entra na conferência de links
        a.textos += [(p['pergunta'], True), (tira_markdown(p['resposta']) if a.modelo else p['resposta'], False)]
        if a.modelo:
            a.links += re.findall(r'\]\(([^)]+)\)', p['resposta'])
    for f in a.fontes:
        a.textos.append((f['nome'], False))

    ler_corpo(a, corpo)
    capa = [raiz / 'img' / 'blog' / (a.stem + s) for s in ('.jpg', '-640.jpg')]
    if pagina:
        pass   # a página não tem capa: a prévia de link é a imagem padrão do site
    elif not all(c.is_file() for c in capa):
        a.recusa('falta a capa img/blog/%s.jpg ou a de 640 px.' % a.stem)
    else:
        a.capa = tamanho(capa[0])
    if 'rivool.finance' in texto.lower():
        a.recusa('o link para a Rivool só entra pelo bloco rivool, que leva a frase de transparência.')
    regras_de_texto(a)
    return a


def valida_pagina(a, continue_):
    """As faixas de tamanho e o "continue" da página (PRD 9, 8.1). O conferidor da skill só lê _artigos/, e por isso o gerador confere aqui."""
    for nome, lo, hi in (('titulo', 20, 60), ('trilha', 3, 30), ('descricao', 120, 160)):
        n = len(getattr(a, nome))
        if getattr(a, nome) and not lo <= n <= hi:
            a.recusa('o campo %s precisa ter de %d a %d caracteres, e tem %d.' % (nome, lo, hi, n))
    if a.cadastro and a.cadastro not in CADASTROS:
        a.recusa('o campo cadastro precisa ser lista, consultoria ou jovem.')
    n = palavras(a.resposta)
    if a.resposta and not 40 <= n <= 60:
        a.recusa('o campo resposta precisa ter de 40 a 60 palavras, e tem %d.' % n)
    if a.perguntas and not 3 <= len(a.perguntas) <= 6:
        a.recusa('a página precisa de nenhuma pergunta ou de 3 a 6, e tem %d.' % len(a.perguntas))
    if continue_ in (None, '', []):
        return
    if not (isinstance(continue_, list) and all(isinstance(s, str) and s.strip() for s in continue_)):
        a.recusa('o campo continue está fora da forma: precisa ser uma lista de slugs de artigo.')
        return
    a.continue_ = [s.strip() for s in continue_]
    for s in dict.fromkeys(a.continue_):
        if a.continue_.count(s) > 1:
            a.recusa('o campo continue repete %s.' % s)


def ler_corpo(a, corpo):
    E5 = 'o corpo fora do formato do PRD 8, seção 7.2.'
    linhas = corpo.split('\n')
    prosa, i = [], 0
    ids = {'conteudo'} | ({'perguntas-frequentes'} if a.perguntas else set()) | ({'cadastro'} if a.modelo else set())   # os ids que o modelo e o bloco de perguntas já usam

    def abre_h2(t, *partes):
        id_ = sem_acento(t) or 'secao'
        base, n = id_, 2
        while id_ in ids:
            id_ = '%s-%d' % (base, n); n += 1
        ids.add(id_)
        a.h2s.append((t, id_))
        a.nodes.append(('h2', t, id_) + partes)

    def fecha_prosa():
        if any(l.strip() for l in prosa):
            md = '\n'.join(prosa).strip('\n')
            a.nodes.append(('prosa', md))
            for par in re.split(r'\n\s*\n', md):
                q = par.lstrip().startswith('>')
                a.textos.append((tira_markdown(re.sub(r'(?m)^[ \t]*(?:>[ \t]?)+', '', par) if q else par), q))
            h = MD.convert(md)
            MD.reset()
            if a.modelo and re.search(r'<(?!/?(?:p|a|strong|em)\b)[a-z]', h):
                a.recusa('a página de produto aceita só parágrafos, com link e ênfase.')
            a.links += [html.unescape(x) for x in re.findall(r'<a\b[^>]*?\bhref="([^"]*)"', h)]
            a.imagens += [html.unescape(x) for x in re.findall(r'<img\b[^>]*?\bsrc="([^"]*)"', h)]
        prosa.clear()

    while i < len(linhas):
        l = linhas[i]
        f = re.match(r'```\s*([\w-]*)\s*$', l)
        if f:
            fecha_prosa()
            nome, buf, j = f.group(1), [], i + 1
            while j < len(linhas) and not re.match(r'```\s*$', linhas[j]):
                buf.append(linhas[j]); j += 1
            if j >= len(linhas):
                a.recusa(E5); break
            if nome not in BLOCOS + BLOCOS_PAGINA + BLOCOS_PRODUTO:
                a.recusa(E5)
            elif nome in BLOCOS_PRODUTO and not a.modelo:
                a.recusa('o bloco %s só vale na página de produto (modelo: produto).' % nome)
            elif a.modelo and nome not in BLOCOS_PRODUTO:
                a.recusa('o bloco %s não vale na página de produto.' % nome)
            elif nome in BLOCOS_PAGINA and not a.eh_pagina:
                a.recusa('o bloco %s só vale em página própria, e não em artigo.' % nome)
            else:
                if nome in BLOCOS_PAGINA or nome == 'metodo':
                    d = {} if not any(l.strip() for l in buf) else None   # sem campo: o gerador monta tudo dos dados do index.html
                else:
                    try:
                        d = yaml.load('\n'.join(buf), Loader=Carregador)
                        if not isinstance(d, list if nome == 'pontos' else dict):
                            raise yaml.YAMLError('não é uma lista de campos')
                    except yaml.YAMLError:
                        d = None
                if nome == 'destinos-frases':
                    abre_h2(TITULO_FRASES)
                a.nodes.append(('bloco', nome, d, len(a.nodes)))
            i = j + 1
            continue
        h2 = re.match(r'## +(.+?)\s*$', l)
        h3 = re.match(r'### +(.+?)\s*$', l)
        if h2 or h3:
            fecha_prosa()
            t = (h2 or h3).group(1)
            partes = ()
            if a.modelo and h3:
                a.recusa('a página de produto só tem seções ##.')
            elif a.modelo:   # "Forte | virada" e, se a seção não segue o revezamento dos fundos, "{papel}" ou "{tinta}" no fim
                m = re.fullmatch(r'(.+?)\s*\|\s*(.+?)(?:\s+\{(papel|tinta)\})?', t)
                if m and not re.search(r'[{}]', m.group(1) + m.group(2)):
                    partes, t = (m.group(1), m.group(2), m.group(3) or ''), m.group(1) + ' ' + m.group(2)
                elif m or re.search(r'[{}]', t):
                    a.recusa('o título da seção "%s" só aceita { } no fim e só como {papel} ou {tinta}, depois de uma virada.' % t)
                    partes = (t, '', '')
                else:
                    a.recusa('o título da seção "%s" precisa de duas partes, a forte e a da virada, separadas por |.' % t)
                    partes = (t, '', '')
            a.textos.append((t, True))
            if h2:
                abre_h2(t, *partes)
            else:
                a.nodes.append(('h3', t))
        else:
            if re.match(r'#{1}(\s|$)', l) or re.match(r'#{4,}\s', l):
                a.recusa(E5)
            if re.search(r'<[A-Za-z/!]', l):
                a.recusa(E5)
            if re.match(r'\s*\|.*\|\s*$', l) or re.match(r'\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?\s*$', l):
                a.recusa(E5)
            prosa.append(l)
        i += 1
    fecha_prosa()
    validar_blocos(a)
    a.minutos = max(1, math.ceil(palavras(' '.join(a.resposta.split()) + ' ' + ' '.join(p['resposta'] for p in a.perguntas) + ' ' + texto_do_corpo(a)) / 200))


def texto_do_corpo(a):
    partes = []
    for n in a.nodes:
        if n[0] in ('h2', 'h3'):
            partes.append(n[1])
        elif n[0] == 'prosa':
            partes.append(re.sub(r'[>*_#`]', ' ', tira_markdown(n[1])))
    return ' '.join(partes)


def validar_blocos(a):
    """As regras de forma dos blocos (E6 e E7). Os destinos são conferidos depois, com o PAISES na mão (confere_destinos)."""
    if a.modelo:
        return validar_produto(a)
    blocos = [n for n in a.nodes if n[0] == 'bloco']
    cont = {b: [n for n in blocos if n[1] == b] for b in BLOCOS}
    def fora(b): a.recusa('o bloco %s está fora da regra da seção %s.' % (b, '8.2 do PRD 9' if b in BLOCOS_PAGINA else '7.2'))
    if len(cont['conta']) > 2:
        fora('conta')
    if len(cont['acao']) != 1:
        fora('acao')
    elif cont['conta'] and cont['acao'][0][3] < cont['conta'][0][3]:
        fora('acao')
    elif a.eh_pagina and a.nodes[-1] is not cont['acao'][0]:   # PRD 9, seção 4: o botão fecha o corpo da página
        a.recusa('o bloco acao precisa ser o último elemento do corpo da página.')
    if len(cont['rivool']) > 1:
        a.recusa('o link para a Rivool só entra pelo bloco rivool, que leva a frase de transparência.')
    for _, nome, d, _ in blocos:
        if d is None:
            fora(nome); continue
        if nome == 'acao':
            if not str(d.get('frase') or '').strip() or set(d) - {'frase'}:
                fora('acao')
            else:
                a.textos.append((str(d['frase']), False))
        elif nome == 'rivool':
            if not str(d.get('texto') or '').strip() or set(d) - {'texto'}:
                fora('rivool')
            else:
                a.textos.append((str(d['texto']), False))
        elif nome == 'conta':
            custo, anos = str(d.get('custo')), d.get('anos') or None   # o YAML entrega texto: o número se confere aqui
            ok = set(d) <= {'destino', 'custo', 'anos'} and isinstance(d.get('destino'), str)
            ok = ok and re.fullmatch(r'\d+(\.\d+)?', custo) and 1000 <= float(custo) <= 1000000
            ok = ok and (anos is None or (re.fullmatch(r'\d+', str(anos)) and 1 <= int(anos) <= 60))
            if not ok:
                fora('conta')
            else:
                d['custo'], d['anos'] = (float(custo) if '.' in custo else int(custo)), (int(anos) if anos else None)
        elif nome == 'tabela':
            cols, linhas = d.get('colunas'), d.get('linhas')
            ok = isinstance(cols, list) and 1 <= len(cols) <= 3 and isinstance(linhas, list) and linhas
            ok = ok and all(isinstance(l, list) and len(l) == len(cols) for l in linhas)
            ok = ok and all(str(d.get(k) or '').strip() for k in ('legenda', 'fonte', 'fonte_url')) and set(d) <= {'legenda', 'colunas', 'linhas', 'fonte', 'fonte_url'}
            ok = ok and str(d.get('fonte_url')).strip().startswith('https://')
            if not ok:
                fora('tabela')
            else:
                a.textos += [(str(d['legenda']), False), (str(d['fonte']), False)] + [(str(c), False) for c in cols] + [(str(c), False) for l in linhas for c in l]


def validar_produto(a):
    """A forma do corpo da página de produto (PRD 10, seção 10): abertura, seções ## com texto, pontos e método, e o cadastro no fim."""
    nos = a.nodes
    de = lambda nome: [n for n in nos if n[0] == 'bloco' and n[1] == nome]
    fora = lambda nome: a.recusa('o bloco %s está fora da regra da seção 10 do PRD 10.' % nome)
    if len(de('abertura')) != 1 or not (nos and nos[0] is de('abertura')[0]):
        a.recusa('a página de produto abre com um bloco abertura, um só.')
    if len(de('cadastro')) != 1 or nos[-1] is not de('cadastro')[0]:
        a.recusa('a página de produto fecha com um bloco cadastro, um só.')
    if len(de('metodo')) > 1:
        fora('metodo')
    secao = None   # [o título, quantos itens tem]
    vazia = lambda: a.recusa('a seção "%s" não tem texto nem bloco.' % secao[0][1])
    for n in nos[1:-1]:
        if n[0] == 'h2':
            if secao and not secao[1]:
                vazia()
            secao = [n, 0]
        elif secao is None:
            a.recusa('o texto e os blocos da página de produto ficam dentro de uma seção, que abre com ## e o título em duas partes.')
            break
        else:
            secao[1] += 1
    if secao and not secao[1]:
        vazia()
    for _, nome, d, _ in (n for n in nos if n[0] == 'bloco'):
        valores = d.items() if nome in ('abertura', 'cadastro') and isinstance(d, dict) else [kv for i in d for kv in i.items() if isinstance(i, dict)] if nome == 'pontos' and isinstance(d, list) else []
        ruins = [k for k, v in valores if v is not None and not isinstance(v, str)]   # uma lista ou um número saía na página como Python
        if ruins:
            for campo in dict.fromkeys(ruins):
                a.recusa('o campo %s do bloco %s precisa ser um texto.' % (campo, nome))
        elif d is None:
            fora(nome)
        elif nome == 'abertura':
            if set(d) != {'texto'} or not str(d['texto'] or '').strip():
                fora(nome)
            else:
                a.abertura = str(d['texto']).strip()
                a.textos.append((a.abertura, False))
        elif nome == 'cadastro':
            if not str(d.get('frase') or '').strip() or set(d) - {'frase', 'aviso'}:
                fora(nome)
            else:
                a.textos += [(str(d[k]), False) for k in ('frase', 'aviso') if d.get(k)]
        elif nome == 'pontos':
            chaves = {frozenset(i) if isinstance(i, dict) else None for i in d}
            tipo = 'rotulo' if chaves == {frozenset(('rotulo', 'nome', 'texto'))} else 'numero' if chaves == {frozenset(('numero', 'nome', 'texto'))} else None
            if not d or not tipo or not all(str(v or '').strip() for i in d for v in i.values()):
                fora(nome)
            else:
                a.textos += [(str(v), False) for i in d for v in i.values()]
        elif nome == 'metodo' and d != {}:
            fora(nome)


def confere_produto(a, site):
    if not a.modelo or not a.colagem:
        return
    if a.colagem not in site.colagens:
        a.recusa('o campo colagem leva a %s, que não é a colagem de um cartão da página inicial.' % a.colagem)
    else:
        for img in (a.colagem + '.webp', site.colagens[a.colagem][1]):
            if not (site.raiz / 'img' / img).is_file():
                a.recusa('falta a imagem img/%s.' % img)


def confere_destinos(a, site):
    for n in a.nodes:
        if n[0] == 'bloco' and n[1] == 'conta' and isinstance(n[2], dict) and (not isinstance(n[2].get('destino'), str) or n[2]['destino'] not in site.paises):
            a.recusa('o bloco conta está fora da regra da seção 7.2.')
    blocos = {n[1] for n in a.nodes if n[0] == 'bloco'}
    if 'destinos-frases' in blocos and nivel_de(site, 'Portugal') is None:
        a.recusa('o bloco destinos-frases dá o exemplo de Portugal, e Portugal não está em PAISES.')
    if not blocos & set(BLOCOS_PAGINA):
        return
    total = len(site.paises)
    for campo in ('titulo', 'descricao'):   # PRD 9, 5.1: o número de destinos da página é o da contagem de PAISES
        for m in re.finditer(r'(?<!\w)(\d+)\s+(?:destinos|países)(?!\w)', getattr(a, campo)):
            if int(m.group(1)) != total:
                a.recusa('o campo %s diz %s destinos, e o PAISES do index.html tem %d.' % (campo, m.group(1), total))
    valores = valores_da_tabela(site)   # PRD 9, 5.3: todo valor em dólar escrito pelo time é um valor que a tabela gera
    for texto, _ in a.textos:
        for m in re.finditer(r'(?:US\$|(?<!\w)USD|(?<!\w)\$)\s*(\d+(?:\.\d{3})*(?:,\d+)?)(\s+(?:mil|milhão|milhões)(?!\w))?|(?<![\w.,])(\d+(?:\.\d{3})*(?:,\d+)?)(\s+(?:mil|milhão|milhões))?\s+(?:dólar(?:es)?|USD)(?!\w)', texto):
            num, mil = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
            if mil or ',' in num or int(num.replace('.', '')) not in valores:
                valor = 'US$ %s%s' % (num, mil or '') if m.group(1) else m.group(0)
                a.recusa('o valor %s não é o custo nem o patrimônio de nenhum destino para R$ 10, 20 ou 30 mil. Na página de dados só entra valor em dólar que a tabela gera.' % valor)


# ---------------------------------------------------------------------------------------------------------------
# os links (E8) e a página
# ---------------------------------------------------------------------------------------------------------------
class Mapa:
    """Os endereços que existem depois desta geração."""

    def __init__(self, raiz, site, artigos, paginas=()):
        self.raiz, self.site = raiz, site
        ids_de = lambda a: {i for _, i in a.h2s} | ({'perguntas-frequentes'} if a.perguntas else set()) | ({'cadastro'} if a.modelo else set())
        self.ids = {a.slug: ids_de(a) for a in artigos if a.slug}
        self.proprias = {p.slug: ids_de(p) for p in paginas if p.slug}   # as páginas de _paginas/ desta rodada ainda não estão em disco
        self.categorias = categorias_com_pagina(artigos)
        self.paginas = max(1, math.ceil(len(artigos) / POR_PAGINA)) if artigos else 0
        self.cache = {}

    def ids_do_arquivo(self, rel):
        if rel not in self.cache:
            self.cache[rel] = set(re.findall(r'\bid="([^"]+)"', (self.raiz / rel).read_text(encoding='utf-8')))
        return self.cache[rel]

    def existe(self, href, slug):
        if href.startswith('https://'):
            return True
        if href.startswith('#'):
            return href[1:] in (self.ids.get(slug) or self.proprias.get(slug) or set())
        if not href.startswith('/'):
            return False
        caminho, _, ancora = href.partition('#')
        caminho = caminho.partition('?')[0]
        if caminho == '/':
            return not ancora or ancora in self.site.ids
        m = re.fullmatch(r'/blog/([a-z0-9-]+)/', caminho)
        if m and m.group(1) in self.ids:
            return not ancora or ancora in self.ids[m.group(1)]
        m = re.fullmatch(r'/([a-z0-9-]+)/', caminho)
        if m and m.group(1) in self.proprias:
            return not ancora or ancora in self.proprias[m.group(1)]
        if caminho == '/blog/':
            return bool(self.ids)
        m = re.fullmatch(r'/blog/pagina/(\d+)/', caminho)
        if m:
            return 2 <= int(m.group(1)) <= self.paginas
        m = re.fullmatch(r'/blog/categoria/([a-z0-9-]+)/', caminho)
        if m:
            return m.group(1) in self.categorias
        rel = caminho.lstrip('/') + ('index.html' if caminho.endswith('/') else '')
        if caminho.startswith('/blog/') or any(p.startswith(('_', '.')) for p in caminho.split('/')) or not (self.raiz / rel).is_file():
            return False   # pasta com _ ou . não é publicada
        return not ancora or not rel.endswith('.html') or ancora in self.ids_do_arquivo(rel)


    def imagem(self, src):
        if not src.startswith('/img/blog/') or '..' in src:
            return False
        try:
            tamanho(self.raiz / src.lstrip('/'))
        except OSError:
            return False
        return True


def categorias_com_pagina(artigos):
    if len(artigos) < MIN_PARA_CATEGORIAS:
        return []
    return [s for s, _, _, _ in CATEGORIAS if any(a.categoria == s for a in artigos)]


def confere_links(a, mapa):
    for href in a.links:
        if not mapa.existe(href, a.slug):
            a.recusa(E8 % href)
    for src in a.imagens:
        if not mapa.imagem(src):
            a.recusa(E8 % src)


class Modelos:
    def __init__(self, raiz):
        arquivos = [n + '.html' for n in ('artigo', 'pagina', 'produto', 'indice', 'categoria', 'cabecalho', 'rodape')] + ['llms.txt']
        for f in arquivos:
            if not (raiz / '_modelos' / f).is_file():
                raise ErroSite('_modelos/%s: o arquivo não existe.' % f)
        self.d = {f.split('.')[0]: Template((raiz / '_modelos' / f).read_text(encoding='utf-8')) for f in arquivos}
        self.css = {'v_' + n: versao_arq(raiz, 'css/%s.css' % n) for n in ('site', 'blog', 'produto')}   # o ?v= dos <link> dos modelos
        self.css['v_medicao'] = versao_arq(raiz, 'js/medicao.js')   # e o do script de medição, que vai em todos eles

    def __call__(self, _modelo, **v):
        return self.d[_modelo].substitute(**self.css, **v)


def menu_html(site, atual=True):
    itens = [(h, r, n) for h, r, n in site.menu]
    if not any(h == '/blog/' for h, _, _ in itens):
        itens.append(('/blog/', 'Blog', '%02d' % (len(itens) + 1)))
    return '\n'.join('    <a href="%s"%s><span>%s</span>%s</a>' % (attr(h), ' aria-current="page"' if atual and h == '/blog/' else '', r, '<sup>%s</sup>' % n if n else '')
                     for h, r, n in itens)


def cabecalho_html(m, site, botao, atual=True):
    return m('cabecalho', menu=menu_html(site, atual), botao=attr(botao))


def rodape_html(m, site):
    fim = ['<span>© <span id="ano">%s</span> Tiago Piassum · 2050 Wealth</span>' % site.ano,
           '<a href="#conteudo">Voltar ao topo <svg class="seta" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" '
           'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M6 11l6-6 6 6"/></svg></a>']
    pol = site.config.get('POLITICA_URL')
    politica = '        <a href="%s">Política de privacidade</a>\n' % attr(pol) if pol else ''
    return m('rodape', redes='\n'.join('        ' + r for r in site.redes), politica=politica, ano=site.ano, fim='\n    '.join(fim), aviso_legal=site.aviso_legal)


def nos_do_site():
    """Os nós do Tiago e da Rivool, iguais em todo artigo e em toda página (a página usa só o do Tiago)."""
    pessoa = {
        '@type': 'Person', '@id': SITE + '/#tiago', 'name': 'Tiago Piassum Theodoro', 'alternateName': 'Tiago Piassum', 'url': SITE + '/#sobre',
        'jobTitle': 'CEO da Rivool',
        'description': 'Economista pela FURG e CEO da Rivool, plataforma de dólar e ativos digitais. Fundou a Marco Investimentos e é autor do livro Declare Independência.',
        'alumniOf': {'@type': 'CollegeOrUniversity', 'name': 'Universidade Federal do Rio Grande', 'alternateName': 'FURG'},
        'worksFor': {'@id': SITE + '/#rivool'},
        'knowsAbout': ['Dolarização de patrimônio', 'Investimentos globais', 'Ativos digitais', 'Tokenização', 'Autocustódia', 'Planejamento patrimonial'],
        'sameAs': ['https://www.instagram.com/tiagopiassum/', 'https://www.linkedin.com/in/tiagopiassum/', 'https://www.youtube.com/@TiagoPiassumCanal']}
    rivool = {'@type': 'Organization', '@id': SITE + '/#rivool', 'name': 'Rivool', 'url': 'https://rivool.finance/',
              'description': 'Plataforma de dólar e ativos digitais. Numa conta só, no nome do cliente, reúne conta em dólar digital que recebe por Pix, renda em dólar, '
                             'mais de 400 ações e ETFs americanos tokenizados e, em breve, cartão internacional, com o patrimônio em autocustódia.'}
    return pessoa, rivool


def no_migalhas(trilha):
    """A BreadcrumbList de uma lista de (nome, endereço); o último item, a própria página, vai sem endereço."""
    cr = []
    for n, (nome, item) in enumerate(trilha, 1):
        e = {'@type': 'ListItem', 'position': n, 'name': nome}
        if item:
            e['item'] = item
        cr.append(e)
    return {'@type': 'BreadcrumbList', 'itemListElement': cr}


def no_faq(perguntas):
    return {'@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': p['pergunta'], 'acceptedAnswer': {'@type': 'Answer', 'text': p['resposta']}} for p in perguntas]}


def json_ld(grafo):
    return json.dumps({'@context': 'https://schema.org', '@graph': grafo}, ensure_ascii=False, indent=2).replace('<', '\\u003c')


def dados_estruturados(a, site, tem_cat):
    url = '%s/blog/%s/' % (SITE, a.slug)
    pessoa, rivool = nos_do_site()
    artigo = {
        '@type': 'BlogPosting', '@id': url + '#artigo', 'mainEntityOfPage': url, 'headline': a.titulo, 'description': a.resumo,
        'image': {'@type': 'ImageObject', 'url': '%s/img/blog/%s.jpg' % (SITE, a.slug), 'width': a.capa[0], 'height': a.capa[1]},
        'datePublished': a.publicado.isoformat(), 'dateModified': a.atualizado.isoformat(), 'inLanguage': 'pt-BR', 'articleSection': CAT_NOME[a.categoria],
        'author': pessoa,
        'publisher': {'@type': 'Organization', '@id': SITE + '/#projeto2050', 'name': 'Projeto 2050', 'alternateName': '2050 Wealth', 'url': SITE + '/',
                      'logo': {'@type': 'ImageObject', 'url': SITE + '/img/icone-2050-180.png', 'width': 180, 'height': 180}}}
    trilha = [('Início', SITE + '/'), ('Blog', SITE + '/blog/')]
    if tem_cat:
        trilha.append((CAT_NOME[a.categoria], '%s/blog/categoria/%s/' % (SITE, a.categoria)))
    trilha.append((a.titulo, None))
    grafo = [artigo, rivool, no_migalhas(trilha)]
    if a.perguntas:
        grafo.append(no_faq(a.perguntas))
    return json_ld(grafo)


def dados_pagina(p, site):
    """WebPage, BreadcrumbList (Início e a página) e FAQPage, com o nó do Tiago igual ao do artigo (PRD 9, seção 9)."""
    url = '%s/%s/' % (SITE, p.slug)
    pagina = {'@type': 'WebPage', '@id': url + '#pagina', 'url': url, 'name': p.titulo, 'description': p.descricao,
              'datePublished': p.publicado.isoformat(), 'dateModified': p.atualizado.isoformat(), 'inLanguage': 'pt-BR', 'author': nos_do_site()[0]}
    grafo = [pagina]
    if any(n[0] == 'bloco' and n[1] == 'destinos' for n in p.nodes):   # PRD 9, seção 9: sem license, a CC BY 4.0 é dos dados de origem e vai no texto
        grafo.append({'@type': 'Dataset', '@id': url + '#dados', 'name': p.titulo, 'description': p.descricao, 'creator': nos_do_site()[0],
                      'temporalCoverage': '2024', 'spatialCoverage': '%d destinos' % len(site.paises), 'isBasedOn': [URL_OWID, URL_BANCO_MUNDIAL],
                      'dateModified': p.atualizado.isoformat()})
    grafo.append(no_migalhas([('Início', SITE + '/'), (p.trilha, None)]))
    if p.perguntas:
        grafo.append(no_faq([{**q, 'resposta': tira_markdown(q['resposta'])} for q in p.perguntas] if p.modelo else p.perguntas))
    return json_ld(grafo)


def corpo_inline(site, a, md):
    """O Markdown de um trecho de texto em HTML, com os links para o simulador marcados com a origem."""
    h = MD.convert(md)
    MD.reset()
    def figura(m):
        at = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
        arq = site.raiz / at['src'].lstrip('/')
        w, hh = tamanho(arq)
        return '<figure class="corpo-img"><img src="%s" alt="%s" width="%d" height="%d" loading="lazy"></figure>' % (at['src'], at.get('alt', ''), w, hh)
    h = re.sub(r'<p><img ([^>]*?)/?></p>', figura, h)
    h = re.sub(r'href="(?:%s)?/#sim"' % re.escape(SITE), lambda _: 'href="%s"' % attr(a.utm), h)
    def citacao(m):
        ps = re.findall(r'<p>.*?</p>', m.group(1), re.S)
        if len(ps) > 1 and re.fullmatch(r'<p><a [^>]*>[^<]*</a></p>', ps[-1]):
            ps[-1] = ps[-1].replace('<p>', '<p class="legal">', 1)
        return '<blockquote>%s</blockquote>' % ''.join(ps)
    return re.sub(r'<blockquote>(.*?)</blockquote>', citacao, h, flags=re.S)


MD = markdown.Markdown(extensions=[], output_format='html')


def utm_artigo(slug):
    return '/?utm_source=blog&utm_medium=artigo&utm_campaign=%s#sim' % slug


def utm_pagina(slug):
    return '/?utm_source=site&utm_medium=pagina&utm_campaign=%s#sim' % slug


UTM_INDICE = '/?utm_source=blog&utm_medium=indice#sim'


def corpo_e_fim(site, a, colagem):
    """O corpo e o fim (faixa, perguntas, fontes e autor) de um artigo ou de uma página própria."""
    utm = a.utm
    partes, tem_rivool = [], False
    for n in a.nodes:
        if n[0] == 'h2':
            partes.append('<h2 id="%s">%s</h2>' % (n[2], esc(n[1])))
        elif n[0] == 'h3':
            partes.append('<h3>%s</h3>' % esc(n[1]))
        elif n[0] == 'prosa':
            partes.append(corpo_inline(site, a, n[1]))
        elif n[1] == 'conta':
            partes.append(html_conta(site, n[2]))
        elif n[1] == 'acao':
            partes.append(html_acao(n[2]['frase'], utm, colagem))
        elif n[1] == 'tabela':
            partes.append(html_tabela(n[2]))
        elif n[1] == 'destinos':
            partes.append(html_destinos(site))
        elif n[1] == 'destinos-frases':
            partes.append(html_frases_destinos(site))
        elif n[1] == 'rivool':
            tem_rivool = True
            partes.append(html_rivool(site, n[2]['texto']))
    corpo = '<div class="corpo">\n%s\n</div>' % '\n'.join(partes)
    # o corpo que termina no bloco de ação já tem o botão, e a faixa repetiria o mesmo convite logo abaixo
    faixa = '' if partes and partes[-1].startswith('<div class="acao-bloco"') else html_faixa(utm)
    fim = '<div class="fim">\n%s\n</div>' % '\n'.join(p for p in (faixa, html_faq(a), html_fontes(a), html_autor(site, not tem_rivool)) if p)
    return corpo, fim


def html_continue(artigos, tem_cat):
    if not artigos:
        return ''
    return ('<div class="rel"><p class="rotulo"><span>Continue lendo</span></p><div class="cards">\n%s\n</div></div>'
            % '\n'.join(html_cartao(x, tem_cat) for x in artigos))


def titulo_da_pagina(titulo):
    """O <title>: o título com o sufixo do site, e sem ele quando passa de 60 caracteres (PRD 8, 4.19)."""
    t = titulo + ' | Projeto 2050'
    return t if len(t) <= 60 else titulo


def pagina_artigo(m, site, a, artigos, tem_cat, colagem):
    utm = a.utm
    rotulo_cat = '<a href="/blog/categoria/%s/">%s</a>' % (a.categoria, CAT_NOME[a.categoria]) if tem_cat else CAT_NOME[a.categoria]
    # no celular a capa de 640 px basta, e sem prioridade: o maior elemento da abertura é o texto da resposta
    capa = ('<figure class="capa"><picture><source media="(max-width:640px)" srcset="/img/blog/%s-640.jpg">'
            '<img src="/img/blog/%s.jpg" srcset="/img/blog/%s-640.jpg 640w, /img/blog/%s.jpg 1200w" sizes="(min-width:920px) 880px, 100vw" '
            'alt="%s" width="%d" height="%d" decoding="async"></picture></figure>' % (a.slug, a.slug, a.slug, a.slug, attr(a.capa_alt), a.capa[0], a.capa[1]))
    topo = '\n'.join([
        '<a class="trilha" href="/blog/">Blog</a>',
        '<p class="rotulo"><span>%s</span><span>%d min de leitura</span></p>' % (rotulo_cat, a.minutos),
        '<h1>%s</h1>' % esc(a.titulo), html_linha_autor(a), html_resposta(a), capa, html_sumario(a)])
    corpo, fim = corpo_e_fim(site, a, colagem)
    irmaos = sorted((x for x in artigos if x is not a), key=lambda x: (x.categoria != a.categoria,) + chave_ordem(x))[:3]
    url = '%s/blog/%s/' % (SITE, a.slug)
    return m('artigo', titulo_pagina=esc(titulo_da_pagina(a.titulo)), descricao=attr(a.resumo), url=url, titulo=attr(a.titulo), og_imagem='%s/img/blog/%s.jpg' % (SITE, a.slug),
             og_largura=a.capa[0], og_altura=a.capa[1], og_alt=attr(a.capa_alt), publicado_iso=a.publicado.isoformat(), atualizado_iso=a.atualizado.isoformat(),
             dados_estruturados=dados_estruturados(a, site, tem_cat), cabecalho=cabecalho_html(m, site, utm), topo=topo, corpo=corpo, fim=fim,
             continue_lendo=html_continue(irmaos, tem_cat), rodape=rodape_html(m, site))


def pagina_propria(m, site, p, artigos, tem_cat, colagem, previa):
    """A página de _paginas/ (PRD 9, seção 4): sem capa, sem sumário, trilha sem link, prévia de link padrão."""
    topo = '\n'.join(['<p class="rotulo"><span>%s</span></p>' % esc(p.trilha), '<h1>%s</h1>' % esc(p.titulo), html_linha_autor(p), html_resposta(p)])
    corpo, fim = corpo_e_fim(site, p, colagem)
    por_slug = {a.slug: a for a in artigos}
    return m('pagina', slug=p.slug, titulo_pagina=esc(titulo_da_pagina(p.titulo)), descricao=attr(p.descricao), url='%s/%s/' % (SITE, p.slug), titulo=attr(p.titulo),
             og_imagem=SITE + '/img/previa-2.jpg', og_largura=previa[0], og_altura=previa[1], og_alt=attr(site.og_alt), dados_estruturados=dados_pagina(p, site),
             cabecalho=cabecalho_html(m, site, p.utm, atual=False), topo=topo, corpo=corpo, fim=fim,
             continue_lendo=html_continue([por_slug[s] for s in p.continue_], tem_cat), rodape=rodape_html(m, site))


FIO_CURVAS = {'a': 'M0,20 C333,4 667,36 1000,20', 'b': 'M0,20 C333,36 667,4 1000,20', 'c': 'M0,20 C250,8 750,8 1000,20'}
JS_COMUNS = ('movimento', 'config', 'cadastro')


def versao_arq(raiz, rel):
    """Os 8 primeiros caracteres do sha256 de js/<nome>.js ou css/<nome>.css (sem diferença de fim de linha): o ?v= dos <script src> e <link>, para o cache não servir arquivo velho."""
    arq = Path(raiz) / rel
    if not arq.is_file():
        raise ErroSite('%s: o arquivo não existe.' % rel)
    return hashlib.sha256(arq.read_bytes().replace(b'\r\n', b'\n')).hexdigest()[:8]


def html_fio(onda):
    return ('<div class="fio rev" data-fio="corre" data-onda="%s" aria-hidden="true"><svg viewBox="0 0 1000 40" preserveAspectRatio="none">'
            '<path pathLength="1" d="%s"/></svg></div>' % (onda, FIO_CURVAS[onda]))


def html_titulo(forte, virada, tag='h2', id_=None):
    return '<%s class="titulo rev"%s><span class="t-forte">%s</span> <span class="t-virada">%s</span></%s>' % (
        tag, ' id="%s"' % id_ if id_ else '', esc(forte), esc(virada), tag)


def html_botao_cadastro(p):
    return '<button type="button" class="btn rev" data-abrir="%s"><span>%s</span>%s</button>' % (p.cadastro, esc(p.botao), SETA % (18, 18))


def html_abertura(site, p):
    estilo, pardo, alt = site.colagens[p.colagem]
    (ow, oh), (pw, ph) = tamanho(site.raiz / 'img' / (p.colagem + '.webp')), tamanho(site.raiz / 'img' / pardo)
    return ('<section class="bloco p-topo" data-fundo="tinta">'
            '<nav class="p-trilha" aria-label="Trilha"><a href="/">Início</a><span aria-hidden="true">/</span><span aria-current="page">%s</span></nav>'
            '<div class="p-abre"><div class="cartao-v p-col" data-fundo="tinta"><figure class="colagem rev" style="%s">'
            '<img class="col-pardo" src="/img/%s" alt="" width="%d" height="%d" decoding="async">'
            '<img class="col-obj" src="/img/%s.webp" alt="%s" width="%d" height="%d" decoding="async"></figure></div>'
            '<div class="p-txt"><div class="rotulo"><span>%s</span></div>%s<p class="txt rev">%s</p><span class="p-selo rev">%s</span>%s</div></div>%s</section>'
            % (esc(p.trilha), attr(estilo), pardo, pw, ph, p.colagem, attr(alt), ow, oh, esc(p.rotulo), html_titulo(p.h1_forte, p.h1_virada, 'h1'),
               esc(p.abertura), esc(p.selo), html_botao_cadastro(p), html_fio('c')))


def html_pontos(itens):
    if 'rotulo' in itens[0]:
        lis = ''.join('<li><span class="k">%s</span><span><b>%s</b><span>%s</span></span></li>' % (esc(i['rotulo']), esc(i['nome']), esc(i['texto'])) for i in itens)
        return '<ul class="pilares rev">%s</ul>' % lis
    lis = ''.join('<li><span class="n">%s</span><b>%s</b><span>%s</span></li>' % (esc(i['numero']), esc(i['nome']), esc(i['texto'])) for i in itens)
    return '<ol class="etapas rev">%s</ol>' % lis


def html_metodo():
    """O desenho 20/50 da página inicial, com os mesmos valores de exemplo (PRD 10, seção 5)."""
    seg = '<i class="on"></i>' * 7 + '<i></i>' * 13
    return ('<div class="metodo rev" aria-label="Método 20/50, com valores de exemplo">'
            '<div class="metodo-c"><div class="n">20<span>Formação</span></div><div class="medida"><div class="seg" role="img" aria-label="Exemplo: 7 de 20 trilhas concluídas">%s</div>'
            '<span class="medida-v num" aria-hidden="true">7 de 20 trilhas</span></div><p>Trilhas concluídas de 20. Mede o que você aprendeu e praticou.</p></div>'
            '<div class="metodo-c"><div class="n">50<span>Patrimônio</span></div><div class="medida"><div class="trilho" role="img" aria-label="Exemplo: 21%% da meta"><i></i></div>'
            '<span class="medida-v num" aria-hidden="true">21%% da meta</span></div><p>Patrimônio atual comparado à sua meta para 2050, em valores de hoje.</p></div>'
            '<p class="exemplo">Valores de exemplo.</p></div>' % seg)


def html_texto(site, p, md):
    return corpo_inline(site, p, md).replace('<p>', '<p class="txt">')


def corpo_produto(site, p):
    """A abertura, as seções ## (fundo que alterna, fio que gira entre a, b e c), as perguntas e o cadastro (PRD 10, seção 4)."""
    secoes = []
    for n in p.nodes[1:-1]:   # a abertura e o cadastro são o primeiro e o último
        if n[0] == 'h2':
            secoes.append((n, []))
        else:
            secoes[-1][1].append(n)
    partes, tom, onda = [html_abertura(site, p)], 'tinta', 'c'
    alterna = lambda x: 'papel' if x == 'tinta' else 'tinta'
    for i, (h, itens) in enumerate(secoes, 1):
        tem_metodo = any(n[0] == 'bloco' and n[1] == 'metodo' for n in itens)
        tom = h[5] or ('tinta' if tem_metodo else alterna(tom))   # o método é desenhado para a tinta
        onda = 'abc'[('abc'.index(onda) + 1) % 3]
        dentro, k = [], 0
        while k < len(itens):
            n = itens[k]
            if n[0] == 'prosa':
                dentro.append('<div class="p-corpo rev">%s</div>' % html_texto(site, p, n[1]))
            elif n[1] == 'pontos':
                dentro.append(html_pontos(n[2]))
            else:   # o método, com o texto que vem depois dele ao lado
                texto = []
                while k + 1 < len(itens) and itens[k + 1][0] == 'prosa':
                    k += 1
                    texto.append(html_texto(site, p, itens[k][1]))
                dentro.append('<div class="duo alto">%s<div class="duo-c rev">%s</div></div>' % (html_metodo(), ''.join(texto)))
            k += 1
        partes.append('<section class="bloco p-sec" data-fundo="%s"><div class="rotulo"><span>%s</span><span>%02d</span></div>%s%s%s</section>'
                      % (tom, esc(p.rotulo), i, html_titulo(h[3], h[4], 'h2', h[2]), ''.join(dentro), html_fio(onda)))
    if p.perguntas:
        tom = alterna(tom)
        its = ''.join('<details%s><summary>%s</summary><p>%s</p></details>' % (' open' if i == 0 else '', esc(q['pergunta']), md_para_html(q['resposta']))
                      for i, q in enumerate(p.perguntas))
        partes.append('<section class="bloco p-sec" data-fundo="%s">%s<div class="faq rev">%s</div></section>'
                      % (tom, html_titulo('Perguntas', 'frequentes', 'h2', 'perguntas-frequentes'), its))
    d = p.nodes[-1][2]
    partes.append('<section class="bloco p-sec p-fim" id="cadastro" data-fundo="%s"><div class="p-corpo rev"><p class="txt forte">%s</p>%s%s</div></section>'
                  % (alterna(tom), esc(d['frase']), html_botao_cadastro(p), '<p class="legal">%s</p>' % esc(d['aviso']) if d.get('aviso') else ''))
    return '\n'.join(partes)


def pagina_produto(m, site, p, previa, versoes):
    """A página de produto (PRD 10): a cara da página inicial, com a janela de cadastro e os três scripts comuns."""
    return m('produto', slug=p.slug, titulo_pagina=esc(p.titulo), descricao=attr(p.descricao), url='%s/%s/' % (SITE, p.slug), titulo=attr(p.titulo),
             og_imagem=SITE + '/img/previa-2.jpg', og_largura=previa[0], og_altura=previa[1], og_alt=attr(site.og_alt), dados_estruturados=dados_pagina(p, site),
             cabecalho=cabecalho_html(m, site, p.utm, atual=False), corpo=corpo_produto(site, p), rodape=rodape_html(m, site),
             **{'v_' + k: v for k, v in versoes.items()})


def chave_ordem(a):
    return (-a.publicado.toordinal(), a.titulo.casefold())


def pagina_indice(m, site, cartoes, pagina, total, filtros, previa):
    sufixo = '' if pagina == 1 else ', página %d' % pagina
    titulo = 'Blog sobre patrimônio em dólar%s | Projeto 2050' % sufixo
    url = SITE + ('/blog/' if pagina == 1 else '/blog/pagina/%d/' % pagina)
    return m('indice', titulo_pagina=esc(titulo), descricao=attr(INDICE_DESCRICAO), url=url, titulo=attr(titulo), og_imagem=SITE + '/img/previa-2.jpg',
             og_largura=previa[0], og_altura=previa[1], og_alt=attr(site.og_alt), cabecalho=cabecalho_html(m, site, UTM_INDICE),
             h1_forte=INDICE_H1[0], h1_virada=INDICE_H1[1], apoio=esc(INDICE_APOIO), filtros=filtros,
             cartoes='\n'.join(html_cartao(a, bool(filtros), eager=i < 3) for i, a in enumerate(cartoes)), paginacao=html_paginacao(pagina, total), rodape=rodape_html(m, site))


def pagina_categoria(m, site, slug, artigos, previa):
    _, nome, f1, f2 = next(c for c in CATEGORIAS if c[0] == slug)
    f2 = f2.replace('{destinos}', str(len(site.paises)))
    titulo = '%s | Blog do Projeto 2050' % nome
    return m('categoria', titulo_pagina=esc(titulo), descricao=attr(f1), url='%s/blog/categoria/%s/' % (SITE, slug), titulo=attr(titulo),
             og_imagem=SITE + '/img/previa-2.jpg', og_largura=previa[0], og_altura=previa[1], og_alt=attr(site.og_alt), cabecalho=cabecalho_html(m, site, UTM_INDICE),
             nome=esc(nome), frase1=esc(f1), frase2=md_para_html(f2),
             cartoes='\n'.join(html_cartao(a, False, eager=i < 3) for i, a in enumerate(artigos)), rodape=rodape_html(m, site))


# ---------------------------------------------------------------------------------------------------------------
# o mapa do site (8.5)
# ---------------------------------------------------------------------------------------------------------------
def data_politica(raiz, url):
    arq = raiz / (url.strip('/') + '/index.html')
    m = arq.is_file() and re.search(r'Atualizada em (\d{1,2}) de (\w+) de (\d{4})', arq.read_text(encoding='utf-8'))
    if not m or m.group(2) not in MESES_EXTENSO:
        raise ErroSite('%s: não achei a data de "Atualizada em", e o mapa do site precisa dela para o lastmod da política.' % arq.relative_to(raiz).as_posix())
    return date(int(m.group(3)), MESES_EXTENSO.index(m.group(2)) + 1, int(m.group(1))).isoformat()


def montar_sitemap(raiz, site, artigos, tem_cat_lista, paginas=()):
    ent = [(SITE + '/', site.date_modified)]
    pol = site.config.get('POLITICA_URL')
    if pol and pol.startswith('/'):
        ent.append((SITE + pol, data_politica(raiz, pol)))
    ent += [('%s/%s/' % (SITE, p.slug), p.atualizado.isoformat()) for p in sorted(paginas, key=lambda p: p.slug)]
    if artigos:
        ordem = sorted(artigos, key=chave_ordem)
        ent.append((SITE + '/blog/', max(a.atualizado for a in artigos).isoformat()))
        for s in tem_cat_lista:
            ent.append(('%s/blog/categoria/%s/' % (SITE, s), max(a.atualizado for a in artigos if a.categoria == s).isoformat()))
        ent += [('%s/blog/%s/' % (SITE, a.slug), a.atualizado.isoformat()) for a in ordem]
    corpo = ''.join('  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n  </url>\n' % (loc, mod) for loc, mod in ent)
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % corpo


def montar_llms(m, site, artigos, paginas):
    """O llms.txt: a parte escrita à mão vem de _modelos/llms.txt, e as listas, do que o gerador leu. Os endereços são os do mapa do site."""
    def linha(titulo, caminho, frase):
        return '- [%s](%s%s): %s' % (titulo, SITE, caminho, tira_markdown(frase))

    linhas = [linha(p.titulo, '/%s/' % p.slug, p.descricao) for p in sorted(paginas, key=lambda p: (p.slug != 'consultoria-global', p.slug))]
    if artigos:
        linhas.append(linha('Blog', '/blog/', INDICE_DESCRICAO))
    pol = site.config.get('POLITICA_URL')
    if pol and pol.startswith('/'):
        linhas.append(linha('Política de privacidade', pol, POLITICA_DESCRICAO))
    cats, blocos = categorias_com_pagina(artigos), []
    for slug, nome, frase, _ in CATEGORIAS:
        itens = [linha(a.titulo, '/blog/%s/' % a.slug, a.resposta) for a in sorted(artigos, key=chave_ordem) if a.categoria == slug]
        if slug in cats:
            itens.insert(0, linha(nome, '/blog/categoria/%s/' % slug, frase))
        if itens:
            blocos.append('## %s\n\n%s\n\n' % (nome, '\n'.join(itens)))
    return m('llms', paginas='\n'.join(linhas), artigos=''.join(blocos))


# ---------------------------------------------------------------------------------------------------------------
# a geração
# ---------------------------------------------------------------------------------------------------------------
def gerar(raiz, hoje=None):
    raiz = Path(raiz)
    hoje = hoje or date.today()
    res = Resultado()
    sitemap_arq = raiz / 'sitemap.xml'
    sitemap_atual = sitemap_arq.read_text(encoding='utf-8') if sitemap_arq.is_file() else ''
    try:
        site = ler_site(raiz)
        modelos = Modelos(raiz)
        arquivos = sorted((raiz / '_artigos').glob('*.md')) if (raiz / '_artigos').is_dir() else []
        artigos = [ler_artigo(f, raiz) for f in arquivos]
        paginas = [ler_artigo(f, raiz, True) for f in sorted((raiz / '_paginas').glob('*.md'))] if (raiz / '_paginas').is_dir() else []
        mapa = Mapa(raiz, site, artigos, paginas)
        for a in artigos + paginas:
            confere_produto(a, site)
            confere_destinos(a, site)
            confere_links(a, mapa)
        res.recusas += confere_paginas(raiz, paginas, artigos)
        slugs = {a.stem for a in artigos}
        for s in re.findall(r'<loc>%s/blog/([^/<]+)/</loc>' % re.escape(SITE), sitemap_atual):
            if s not in slugs:
                res.recusas.append(('_artigos/%s.md' % s, 'o endereço /blog/%s/ já foi publicado e sumiu. Endereço publicado não muda.' % s))
        for a in artigos:
            res.recusas += [('_artigos/%s.md' % a.stem, m) for m in a.recusas]
        for p in paginas:
            res.recusas += [('_paginas/%s.md' % p.stem, m) for m in p.recusas]
        if res.recusas:
            return res

        saida = {**montar_blog(raiz, site, modelos, artigos), **montar_paginas(raiz, site, modelos, paginas, artigos)}
        saida['llms.txt'] = montar_llms(modelos, site, artigos, paginas)
        res.avisos += avisos_de(raiz, site, artigos + paginas, hoje)
        escrever(raiz, saida, montar_sitemap(raiz, site, artigos, categorias_com_pagina(artigos), paginas), sitemap_arq)
        res.escrito = True
    except ErroSite as e:
        res.recusas.append(('index.html', str(e)))
    return res


def marca_da_pasta(pasta):
    """O slug que a marca do gerador diz que a pasta tem, ou None se a pasta não é uma página do gerador."""
    arq = pasta / 'index.html'
    m = arq.is_file() and MARCA.match(arq.read_text(encoding='utf-8', errors='replace'))
    return m.group(1) if m else None


def confere_paginas(raiz, paginas, artigos):
    """As recusas da seção 8.3 que dependem do resto do repositório. Devolve a lista (arquivo, mensagem)."""
    recusas, slugs_artigo, existentes = [], {a.stem for a in artigos}, {x.name.casefold() for x in raiz.iterdir()}   # o disco do Windows e do Mac não separa maiúscula de minúscula
    for p in paginas:
        if p.stem in slugs_artigo:
            p.recusa('o slug %s é o de um artigo.' % p.stem)
        elif p.stem.casefold() in existentes and marca_da_pasta(raiz / p.stem) != p.stem:
            p.recusa('o slug %s é o nome de uma pasta ou arquivo que já existe na raiz do site e que não é uma página do gerador.' % p.stem)
        elif p.stem in SLUGS_RESERVADOS:
            p.recusa('o slug %s é um nome que o site usa na raiz, e a página não pode ter esse nome.' % p.stem)
        for s in p.continue_:
            if s not in slugs_artigo:
                p.recusa('o campo continue leva a %s, que não é um artigo.' % s)
    donos = {p.stem for p in paginas}
    for d in sorted(raiz.iterdir()):   # pasta do gerador cujo arquivo saiu de _paginas/: endereço publicado não some sozinho
        if d.is_dir() and not d.name.startswith(('_', '.')) and d.name not in donos and marca_da_pasta(d) == d.name:
            recusas.append(('_paginas/%s.md' % d.name, 'a página /%s/ não tem mais arquivo em _paginas; apague a pasta à mão ou devolva o arquivo' % d.name))
    return recusas


def colagem_de(raiz):
    return (tamanho(raiz / 'img' / 'col-calculadora.webp'), tamanho(raiz / 'img' / 'papel-pardo-a.webp'))


def montar_paginas(raiz, site, modelos, paginas, artigos):
    if not paginas:
        return {}
    tem_cat, previa, colagem = bool(categorias_com_pagina(artigos)), tamanho(raiz / 'img' / 'previa-2.jpg'), colagem_de(raiz)
    versoes = {k: versao_arq(raiz, 'js/%s.js' % k) for k in JS_COMUNS} if any(p.modelo for p in paginas) else {}
    return {'%s/index.html' % p.slug: pagina_produto(modelos, site, p, previa, versoes) if p.modelo else pagina_propria(modelos, site, p, artigos, tem_cat, colagem, previa)
            for p in paginas}


def montar_blog(raiz, site, modelos, artigos):
    saida = {}
    if not artigos:
        return saida
    artigos = sorted(artigos, key=chave_ordem)
    cats = categorias_com_pagina(artigos)
    tem_cat = bool(cats)
    previa = tamanho(raiz / 'img' / 'previa-2.jpg')
    colagem = colagem_de(raiz)
    for a in artigos:
        saida['blog/%s/index.html' % a.slug] = pagina_artigo(modelos, site, a, artigos, tem_cat, colagem)
    total = math.ceil(len(artigos) / POR_PAGINA)
    filtros = html_filtros(cats) if tem_cat else ''
    for p in range(1, total + 1):
        rel = 'blog/index.html' if p == 1 else 'blog/pagina/%d/index.html' % p
        saida[rel] = pagina_indice(modelos, site, artigos[(p - 1) * POR_PAGINA:p * POR_PAGINA], p, total, filtros, previa)
    for s in cats:
        saida['blog/categoria/%s/index.html' % s] = pagina_categoria(modelos, site, s, [a for a in artigos if a.categoria == s], previa)
    return saida


def avisos_de(raiz, site, artigos, hoje):
    """Artigos e páginas."""
    avisos = []
    for a in sorted(artigos, key=lambda x: (x.eh_pagina, x.slug)):
        limite = 92 if a.revisao == 'trimestral' else 365
        dias = (hoje - a.atualizado).days
        if dias > limite:
            avisos.append('%s/%s.md: a revisão %s venceu, o texto foi atualizado há %d dias. Revise os números e atualize os campos atualizado e mudanca.'
                          % ('_paginas' if a.eh_pagina else '_artigos', a.stem, a.revisao, dias))
        velho = raiz / ('' if a.eh_pagina else 'blog') / a.slug / 'index.html'
        if velho.is_file():
            antes = re.findall(r'data-premissas="([^"]*)"', velho.read_text(encoding='utf-8'))
            agora = [calcular_conta(site, n[2]['destino'], n[2]['custo'], n[2].get('anos'))[3] for n in a.nodes if n[0] == 'bloco' and n[1] == 'conta']
            if antes != agora:
                avisos.append('A conta de %s mudou com as premissas do simulador. Revise os números escritos no texto e atualize os campos atualizado e mudanca.' % a.slug)
    return avisos


def escrever(raiz, saida, sitemap, sitemap_arq):
    blog = raiz / 'blog'
    novos = {raiz / rel: txt.encode('utf-8') for rel, txt in saida.items()}
    if blog.exists():
        for p in [p for p in blog.rglob('*') if p.is_file() and p not in novos]:
            p.unlink()
        for d in sorted((d for d in blog.rglob('*') if d.is_dir()), key=lambda d: len(d.parts), reverse=True):
            if not any(d.iterdir()):
                d.rmdir()
        if not any(blog in p.parents for p in novos):
            shutil.rmtree(blog, ignore_errors=True)
    for p, dados in novos.items():
        if not p.is_file() or p.read_bytes() != dados:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(dados)
    dados = sitemap.encode('utf-8')
    if not sitemap_arq.is_file() or sitemap_arq.read_bytes() != dados:
        sitemap_arq.write_bytes(dados)


def main(argv):
    raiz = Path(argv[1]) if len(argv) > 1 else Path(__file__).resolve().parent.parent
    res = gerar(raiz)
    for arq, msg in res.recusas:
        print('%s: %s' % (arq, msg), file=sys.stderr)
    for av in res.avisos:
        print('aviso: %s' % av)
    if res.recusas:
        print('nada foi escrito: %d recusa(s).' % len(res.recusas), file=sys.stderr)
        return 1
    n = len(list((raiz / 'blog').rglob('index.html'))) if (raiz / 'blog').exists() else 0
    proprias = len(list((raiz / '_paginas').glob('*.md'))) if (raiz / '_paginas').is_dir() else 0
    print('gerado: %d página(s) do blog e %d página(s) própria(s), sitemap.xml.' % (n, proprias))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
