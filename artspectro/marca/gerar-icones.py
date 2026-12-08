"""Gera os ícones do Artspectro Remote a partir de fonte/artspectro-logo.png.

Uso (sem Pillow no host):
  docker run --rm -v "$PWD/artspectro/marca":/m -w /m python:3.12-slim \
    sh -c "pip install -q pillow==11.3.0 && python -I gerar-icones.py"
Saída em gerado/ (versionada; o aplicar-marca.sh copia por cima do upstream).
"""
from pathlib import Path
from PIL import Image, ImageDraw

BASE = Path(__file__).resolve().parent
SRC = BASE / "fonte" / "artspectro-logo.png"
OUT = BASE / "gerado"
OUT.mkdir(exist_ok=True)

logo = Image.open(SRC).convert("RGBA")
# hexágono (sem o texto ARTSPECTRO): quadrado centrado no "AS"
cx, cy, lado = 668, 700, 1060
hexa = logo.crop((cx - lado // 2, cy - lado // 2, cx + lado // 2, cy + lado // 2))


def quadrado(tam: int, margem: float, raio: float) -> Image.Image:
    """Fundo preto arredondado + hexágono centrado."""
    img = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
    mascara = Image.new("L", (tam, tam), 0)
    ImageDraw.Draw(mascara).rounded_rectangle((0, 0, tam - 1, tam - 1), radius=int(tam * raio), fill=255)
    fundo = Image.new("RGBA", (tam, tam), (0, 0, 0, 255))
    img.paste(fundo, (0, 0), mascara)
    interno = int(tam * (1 - 2 * margem))
    h = hexa.resize((interno, interno), Image.LANCZOS)
    img.alpha_composite(h, ((tam - interno) // 2, (tam - interno) // 2))
    return img



def salvar(img: Image.Image, rel: str, **kw) -> None:
    """Grava em gerado/<caminho do repo>; o aplicar-marca.sh copia gerado/ por cima do repo."""
    destino = OUT / rel
    destino.parent.mkdir(parents=True, exist_ok=True)
    img.save(destino, **kw)


icone = quadrado(1024, 0.02, 0.18)
ICO = dict(sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
salvar(icone, "res/icon.png")
salvar(icone, "flutter/assets/icon.png")
for t, nome in [(32, "32x32.png"), (64, "64x64.png"), (128, "128x128.png"), (256, "128x128@2x.png")]:
    salvar(icone.resize((t, t), Image.LANCZOS), f"res/{nome}")
salvar(icone, "res/icon.ico", **ICO)
salvar(icone, "flutter/windows/runner/resources/app_icon.ico", **ICO)
salvar(icone, "res/tray-icon.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48)])

# macOS: área útil de 824/1024 (grade do Big Sur)
mac = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
mac.alpha_composite(quadrado(824, 0.02, 0.22), (100, 100))
salvar(mac, "res/mac-icon.png")
salvar(mac, "flutter/macos/Runner/AppIcon.icns")

# Android
DENS = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
redondo_masc = Image.new("L", (1024, 1024), 0)
ImageDraw.Draw(redondo_masc).ellipse((0, 0, 1023, 1023), fill=255)
redondo = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
redondo.paste(quadrado(1024, 0.08, 0.5), (0, 0), redondo_masc)
# o "AS" é branco: vira a silhueta do ícone de notificação
branco = hexa.convert("L").point(lambda v: 255 if v > 200 else 0)
notif = Image.new("RGBA", hexa.size, (255, 255, 255, 0))
notif.putalpha(branco)
for d, f in DENS.items():
    base = f"flutter/android/app/src/main/res/mipmap-{d}"
    t = int(48 * f)
    salvar(icone.resize((t, t), Image.LANCZOS), f"{base}/ic_launcher.png")
    salvar(redondo.resize((t, t), Image.LANCZOS), f"{base}/ic_launcher_round.png")
    # adaptativo: 108dp, conteúdo na zona segura de 66dp
    tf = int(108 * f)
    fg = Image.new("RGBA", (tf, tf), (0, 0, 0, 0))
    ti = int(66 * f)
    fg.alpha_composite(hexa.resize((ti, ti), Image.LANCZOS), ((tf - ti) // 2, (tf - ti) // 2))
    salvar(fg, f"{base}/ic_launcher_foreground.png")
    salvar(notif.resize((int(24 * f), int(24 * f)), Image.LANCZOS), f"{base}/ic_stat_logo.png")

# Logo da tela inicial (máx. 300x60): hexágono + texto ARTSPECTRO do original
texto = logo.crop((170, 1225, 1170, 1365))
alt = 60
hx = hexa.resize((alt, alt), Image.LANCZOS)
larg_tx = 300 - alt - 8
alt_tx = min(alt - 10, int(texto.height * larg_tx / texto.width))
tx = texto.resize((int(texto.width * alt_tx / texto.height), alt_tx), Image.LANCZOS)
logo_h = Image.new("RGBA", (alt + 8 + tx.width, alt), (0, 0, 0, 0))
logo_h.alpha_composite(hx, (0, 0))
logo_h.alpha_composite(tx, (alt + 8, (alt - alt_tx) // 2))
salvar(logo_h, "flutter/assets/logo.png")
print("ok:", len([p for p in OUT.rglob("*") if p.is_file()]), "arquivos")
