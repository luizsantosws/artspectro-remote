"""Aplica a marca Artspectro sobre o código do RustDesk. Idempotente.

Uso: python3 -I artspectro/marca/aplicar-marca.py   (a partir da raiz do repo)
Roda de novo depois de cada merge do upstream (ver artspectro/ops/atualizar-upstream.sh).
Falha alto se algum trecho esperado sumiu do upstream, para ninguém publicar meia marca.
"""
import shutil
import sys
from pathlib import Path

MARCA = Path(__file__).resolve().parent
RAIZ = MARCA.parent.parent
conf = dict(
    linha.split("=", 1)
    for linha in (MARCA / "marca.conf").read_text().splitlines()
    if linha and not linha.startswith("#")
)
APP, NOME = conf["APP_NAME"], conf["NOME_EXIBIDO"]
SERV, CHAVE = conf["SERVIDOR"], conf["CHAVE_PUBLICA"]
erros: list[str] = []


def trocar(rel: str, pares: list[tuple[str, str]]) -> None:
    arq = RAIZ / rel
    txt = arq.read_text(encoding="utf-8")
    novo = txt
    for antigo, atual in pares:
        if atual in novo:
            continue  # já aplicado
        if antigo not in novo:
            erros.append(f"{rel}: trecho não encontrado: {antigo[:70]!r}")
            continue
        novo = novo.replace(antigo, atual)
    if novo != txt:
        arq.write_text(novo, encoding="utf-8")
        print("marca:", rel)


# 1) Nome interno, servidor e chave (hbb_common é vendorizado neste repo).
#    No Linux o nome interno continua "RustDesk": o pacote .deb, o serviço systemd e o
#    "ps | grep" de linux.rs dependem do binário se chamar rustdesk.
trocar("libs/hbb_common/src/config.rs", [
    ('pub static ref APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned());',
     f'pub static ref APP_NAME: RwLock<String> = RwLock::new(if cfg!(target_os = "linux") {{ "RustDesk" }} else {{ "{APP}" }}.to_owned());'),
    ('pub const RENDEZVOUS_SERVERS: &[&str] = &["rs-ny.rustdesk.com"];',
     f'pub const RENDEZVOUS_SERVERS: &[&str] = &["{SERV}"];'),
    ('pub const RS_PUB_KEY: &str = "OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw=";',
     f'pub const RS_PUB_KEY: &str = "{CHAVE}";'),
])

# No Linux o nome interno é "RustDesk", então is_custom_client() é falso: sem isto ele
# oferecia a atualização do RustDesk oficial (que volta para os servidores públicos).
trocar("src/common.rs", [
    ("pub fn check_software_update() {\n    if is_custom_client() {",
     "pub fn check_software_update() {\n    if is_custom_client() || cfg!(target_os = \"linux\") {"),
])

# 2) Nomes exibidos por plataforma
trocar("flutter/windows/runner/Runner.rc", [
    ('VALUE "FileDescription", "RustDesk Remote Desktop" "\\0"', f'VALUE "FileDescription", "{NOME}" "\\0"'),
    ('VALUE "ProductName", "RustDesk" "\\0"', f'VALUE "ProductName", "{NOME}" "\\0"'),
])
trocar("flutter/android/app/src/main/AndroidManifest.xml", [
    ('android:label="RustDesk"', f'android:label="{NOME}"'),
    ('android:label="RustDesk Input"', f'android:label="{NOME} Input"'),
])
# applicationId próprio: instala ao lado do RustDesk oficial. O namespace e o pacote
# Kotlin continuam com.carriez.flutter_hbb (o JNI depende dos nomes das classes).
trocar("flutter/android/app/build.gradle", [
    ('applicationId "com.carriez.flutter_hbb"', 'applicationId "br.com.artspectro.remote"'),
])
trocar("flutter/android/app/src/main/res/values/ic_launcher_background.xml", [
    ('<color name="ic_launcher_background">#ffffff</color>', '<color name="ic_launcher_background">#000000</color>'),
])

# macOS: o .app e o executável precisam se chamar APP_NAME, porque macos.rs monta
# /Applications/<APP_NAME>.app/Contents/MacOS/<APP_NAME> nos plists do launchd.
trocar("flutter/macos/Runner/Configs/AppInfo.xcconfig", [
    ("PRODUCT_NAME = RustDesk", f"PRODUCT_NAME = {APP}"),
])
trocar("build.py", [
    ("./build/macos/Build/Products/Release/RustDesk.app/Contents/MacOS/')",
     f"./build/macos/Build/Products/Release/{APP}.app/Contents/MacOS/')"),
])

# 3) Ícones e logo gerados por gerar-icones.py
for origem in (MARCA / "gerado").rglob("*"):
    if origem.is_file():
        destino = RAIZ / origem.relative_to(MARCA / "gerado")
        if not destino.exists() or destino.read_bytes() != origem.read_bytes():
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(origem, destino)
            print("ícone:", destino.relative_to(RAIZ))

if erros:
    print("\n".join(["ERRO: o upstream mudou; revisar aplicar-marca.py:"] + erros), file=sys.stderr)
    sys.exit(1)
print(f"ok: {NOME} ({APP}) -> {SERV}")
