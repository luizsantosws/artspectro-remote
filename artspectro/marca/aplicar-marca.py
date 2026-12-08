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
        if antigo in novo:
            novo = novo.replace(antigo, atual)
        elif atual not in novo:
            erros.append(f"{rel}: trecho não encontrado: {antigo[:70]!r}")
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

# 2b) Textos e links das telas: tudo aponta para a Artspectro. O aviso de copyright do RustDesk
#     na tela "Sobre" FICA (AGPL-3.0, seção 5: avisos legais apropriados), com a Artspectro antes.
SITE = "https://artspectro.com.br"
DOWNLOAD = "https://github.com/luizsantosws/artspectro-remote/releases/latest"
trocar("flutter/lib/common.dart", [
    ("if (bind.mainGetBuildinOption(key: \"hide-powered-by-me\") == 'Y') {",
     "if (true || bind.mainGetBuildinOption(key: \"hide-powered-by-me\") == 'Y') {"),
    ("launchUrl(Uri.parse('https://rustdesk.com'));", f"launchUrl(Uri.parse('{SITE}'));"),
])
trocar("flutter/lib/desktop/pages/connection_page.dart", [
    ('const url = "https://rustdesk.com/pricing";', f'const url = "{DOWNLOAD}";'),
])
trocar("flutter/lib/desktop/pages/desktop_home_page.dart", [
    ("Uri.parse('https://rustdesk.com/download');", f"Uri.parse('{DOWNLOAD}');"),
])
trocar("flutter/lib/desktop/pages/install_page.dart", [
    ("'https://rustdesk.com/privacy.html'),", f"'{SITE}'),"),
    ("message: 'https://rustdesk.com/privacy.html',", f"message: '{SITE}',"),
])
trocar("flutter/lib/desktop/pages/desktop_setting_page.dart", [
    ("launchUrlString('https://rustdesk.com/privacy.html');", f"launchUrlString('{SITE}');"),
    ("launchUrlString('https://rustdesk.com');", f"launchUrlString('{SITE}');"),
    ("'Copyright © ${DateTime.now().toString().substring(0, 4)} Purslane Tech Pte. Ltd.\\n$license',",
     f"'{NOME} · Artspectro®\\nBaseado no RustDesk (AGPL-3.0) · Copyright © ${{DateTime.now().toString().substring(0, 4)}} Purslane Tech Pte. Ltd.\\n$license',"),
])
trocar("flutter/lib/desktop/widgets/tabbar_widget.dart", [
    ('child: const Text(\n                              "RustDesk",',
     f'child: const Text(\n                              "{NOME}",'),
])
trocar("flutter/lib/mobile/pages/connection_page.dart", [
    ("final url = 'https://rustdesk.com/download';", f"final url = '{DOWNLOAD}';"),
])
trocar("flutter/lib/mobile/pages/settings_page.dart", [
    ("const url = 'https://rustdesk.com/';\n", f"const url = '{SITE}';\n"),
    ("launchUrlString('https://rustdesk.com/privacy.html'),", f"launchUrlString('{SITE}'),"),
    ("              const url = 'https://rustdesk.com/';", f"              const url = '{SITE}';"),
])
_arq = RAIZ / "flutter/lib/mobile/pages/settings_page.dart"
_t = _arq.read_text(encoding="utf-8")
if "Text('rustdesk.com'," in _t:
    _arq.write_text(_t.replace("Text('rustdesk.com',", "Text('artspectro.com.br',"), encoding="utf-8")
    print("marca: flutter/lib/mobile/pages/settings_page.dart (rótulos do site)")
trocar("flutter/linux/my_application.cc", [
    ('gtk_header_bar_set_title(header_bar, "rustdesk");', f'gtk_header_bar_set_title(header_bar, "{NOME}");'),
    ('gtk_window_set_title(window, "rustdesk");', f'gtk_window_set_title(window, "{NOME}");'),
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
