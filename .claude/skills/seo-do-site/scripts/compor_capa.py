"""Compõe a capa de um artigo do blog com a cara dos cartões do site.

Um recorte do site (img/col-*.webp, objeto em preto e branco com contorno de adesivo) sobre uma tira de papel pardo girada
(img/papel-pardo-*.webp), sobre o fundo tinta com brilho radial, com sombra, e uma palavra ou número em Hedvig no canto
inferior esquerdo. Sai em 1.200 por 675 (JPG até 150 KB) e em 640 por 360 (até 50 KB), com o nome <saida>-640.jpg.

Uso:  python -X utf8 .claude/skills/seo-do-site/scripts/compor_capa.py col-globo-regua img/blog/<slug>.jpg --palavra "Dólar."
      [--papel a|b] [--angulo -5]

Os símbolos que não são letra nem número ($, %, /, ponto final) saem em azul-tinta, como o site faz. Palavra curta, até uns 8
caracteres. Pede só o Pillow (já está em _ferramentas/requisitos.txt).
"""
import argparse
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parents[4]
IMG = RAIZ / "img"
L, A = 1200, 675
TINTA = (11, 13, 14)
BRILHO = (35, 39, 45)          # #23272D, o centro do brilho radial dos cartões
AZUL_TINTA = (179, 173, 248)   # #B3ADF8
BRANCO = (244, 245, 246)


def fundo():
    """O mesmo gradiente dos cartões do site: elipse de 80% por 90%, centrada em 30% e 25%, de #23272D a #0B0D0E."""
    paradas = [(0.0, BRILHO), (0.5, (20, 23, 27)), (1.0, TINTA)]

    def cor(t, canal):
        for (t0, c0), (t1, c1) in zip(paradas, paradas[1:]):
            if t <= t1:
                return round(c0[canal] + (c1[canal] - c0[canal]) * (t - t0) / (t1 - t0))
        return paradas[-1][1][canal]

    dist = Image.radial_gradient("L").resize((int(2 * 0.8 * L), int(2 * 0.9 * A)), Image.BICUBIC)  # 0 no centro, 255 na borda da elipse
    canais = [dist.point([cor(v / 255, c) for v in range(256)]) for c in range(3)]
    elipse = Image.merge("RGB", canais)
    base = Image.new("RGB", (L, A), TINTA)
    base.paste(elipse, (int(0.30 * L - elipse.width / 2), int(0.25 * A - elipse.height / 2)))
    return base


def sombra(img, desloca=(0, 9), borda=12, opacidade=0.55):
    """Sombra suave a partir do alfa do objeto (6 px a 10 px de desfoque no site; aqui em escala de capa)."""
    alfa = img.getchannel("A").point(lambda v: int(v * opacidade))
    pad = borda * 3
    tela = Image.new("L", (img.width + pad * 2, img.height + pad * 2), 0)
    tela.paste(alfa, (pad, pad))
    tela = tela.filter(ImageFilter.GaussianBlur(borda))
    preto = Image.new("RGBA", tela.size, (0, 0, 0, 0))
    preto.putalpha(tela)
    return preto, pad


def colar(base, img, centro, desloca=(0, 9)):
    sb, pad = sombra(img)
    x = int(centro[0] - img.width / 2)
    y = int(centro[1] - img.height / 2)
    base.paste(sb, (x - pad + desloca[0], y - pad + desloca[1]), sb)
    base.paste(img, (x, y), img)


def abrir_recorte(nome):
    p = Path(nome)
    if not p.exists():
        for ext in ("", ".webp", ".png"):
            q = IMG / (nome + ext)
            if q.exists():
                p = q
                break
    if not p.exists():
        sys.exit(f"Recorte não encontrado: {nome}. Os do site estão em {IMG}.")
    return Image.open(p).convert("RGBA")


def desenha_palavra(base, palavra, margem_esq=64, base_y=A - 56, largura_max=520):
    caminho = RAIZ / "fontes" / "hedvig-letters-serif.woff2"
    tam = 230
    while tam > 60:
        fonte = ImageFont.truetype(str(caminho), tam)
        if fonte.getlength(palavra) <= largura_max:
            break
        tam -= 6
    d = ImageDraw.Draw(base)
    x = margem_esq
    for ch in palavra:
        cor = BRANCO if ch.isalnum() else AZUL_TINTA
        d.text((x, base_y), ch, font=fonte, fill=cor, anchor="ls")
        x += fonte.getlength(ch)
    return base


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("recorte")
    a.add_argument("saida")
    a.add_argument("--palavra", default="")
    a.add_argument("--papel", default="b", choices=["a", "b"], help="b é a tira alta dos cartões de produto; a é a tira larga")
    a.add_argument("--angulo", type=float, default=-5.0, help="giro do papel pardo, de -3 a -6 graus")
    a = a.parse_args()

    base = fundo()
    obj = abrir_recorte(a.recorte)
    alvo_alt = int(A * 0.80)                       # o objeto ocupa 80% da altura, no centro, para o corte 1,91:1 não pegá-lo
    obj = obj.resize((int(obj.width * alvo_alt / obj.height), alvo_alt), Image.LANCZOS)
    if obj.width > 560:                              # objeto largo (mala, estrada) não invade a palavra
        obj = obj.resize((560, int(obj.height * 560 / obj.width)), Image.LANCZOS)

    cx, cy = 880, A // 2
    papel = Image.open(IMG / f"papel-pardo-{a.papel}.webp").convert("RGBA")
    if a.papel == "b":      # tira alta, atrás e à esquerda do objeto, como nos cartões
        ph = int(obj.height * 0.88)
        papel = papel.resize((int(papel.width * ph / papel.height), ph), Image.LANCZOS)
        centro_papel = (cx - obj.width * 0.30, cy + obj.height * 0.10)
    else:                   # tira larga, atrás da base do objeto
        pw = int(obj.width * 1.22)
        papel = papel.resize((pw, int(papel.height * pw / papel.width)), Image.LANCZOS)
        centro_papel = (cx - obj.width * 0.18, cy + obj.height * 0.20)
    papel = papel.rotate(a.angulo, expand=True, resample=Image.BICUBIC)
    colar(base, papel, centro_papel, desloca=(0, 5))
    colar(base, obj, (cx, cy))

    if a.palavra:
        desenha_palavra(base, a.palavra, largura_max=int(cx - obj.width / 2 - 64 - 24))

    saida = Path(a.saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    # as duas larguras do blog: a de 1.200 (até 150 KB) e a de 640 por 360 para o cartão (até 50 KB)
    for img, destino, limite in ((base, saida, 150), (base.resize((640, 360), Image.LANCZOS), saida.with_name(saida.stem + "-640.jpg"), 50)):
        for q in range(90, 49, -5):
            img.save(destino, "JPEG", quality=q, progressive=True, optimize=True)
            kb = destino.stat().st_size / 1024
            if kb <= limite:
                print(f"{destino} {img.width}x{img.height} {kb:.0f} KB (qualidade {q})")
                break
        else:
            sys.exit(f"{destino.name} não coube em {limite} KB nem com qualidade 50 ({kb:.0f} KB). Simplifique o recorte.")


if __name__ == "__main__":
    main()
