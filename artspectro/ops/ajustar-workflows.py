"""Enxuga o CI do upstream para o fork da Artspectro. Idempotente.

Uso: python3 -I artspectro/ops/ajustar-workflows.py   (na raiz do repo)
- Repositório privado paga minutos (macOS conta 10x): só compila Windows x64,
  macOS x64+arm64, Android arm64 e Linux x64 (.deb). O resto fica com `if: false`.
- Apaga os workflows de CI/PR/agendados (rodariam a cada push e gastariam minutos).
- No macOS, o .app se chama ArtspectroRemote.app (ver aplicar-marca.py).
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
WF = RAIZ / ".github" / "workflows"
APP = dict(
    l.split("=", 1) for l in (RAIZ / "artspectro/marca/marca.conf").read_text().splitlines()
    if l and not l.startswith("#")
)["APP_NAME"]

APAGAR = ["ci.yml", "flutter-ci.yml", "fdroid.yml", "playground.yml", "pr-evidence-check.yml",
          "update-webpki-roots.yml", "clear-cache.yml"]
DESLIGAR = ["generate-sbom", "build-for-windows-sciter", "build-rustdesk-ios",
            "publish-signed-update-metadata", "publish_unsigned", "build-rustdesk-android-universal",
            "build-rustdesk-linux-riscv64", "build-rustdesk-linux-sciter", "build-appimage",
            "build-flatpak", "build-rustdesk-web"]
# (job, trecho que identifica a entrada da matriz a remover)
TIRAR_DA_MATRIZ = [
    ("build-RustDeskTempTopMostWindow", "target: windows-11-arm,"),
    ("build-for-windows-flutter", "target: aarch64-pc-windows-msvc,"),
    ("build-rustdesk-android", "target: armv7-linux-androideabi,"),
    ("build-rustdesk-android", "target: x86_64-linux-android,"),
    ("build-rustdesk-linux", "target: aarch64-unknown-linux-gnu,"),
]

for nome in APAGAR:
    (WF / nome).unlink(missing_ok=True)

nightly = WF / "flutter-nightly.yml"
t = nightly.read_text()
t = re.sub(r"  schedule:\n(    .*\n)+", "", t)  # sem build diário automático
t = t.replace("name: Flutter Nightly Build", "name: \"Artspectro Remote: compilar\"")
# O repo novo dá só leitura ao GITHUB_TOKEN; os jobs publicam na release (contents: write).
for arq in (nightly, WF / "flutter-tag.yml"):
    tx = t if arq == nightly else arq.read_text()
    if "    permissions:\n      contents: write\n" not in tx:
        tx = re.sub(r"(\n  [a-z-]+:\n)(    uses: \./\.github/workflows/flutter-build\.yml)",
                    r"\1    permissions:\n      contents: write\n\2", tx, count=1)
    if "contents: write" not in tx:
        sys.exit(f"ERRO: não consegui dar permissão em {arq.name}")
    arq.write_text(tx)

# Ao fim da compilação: instaladores com o nome da marca e release com título da Artspectro.
JOB_RENOMEAR = """
  artspectro-renomear:
    needs: [__CHAMADOR__]
    if: ${{ !cancelled() }}
    runs-on: ubuntu-latest
    permissions:
      contents: write
    env:
      GH_TOKEN: ${{ github.token }}
      TAG: __TAG__
    steps:
      - name: Renomear instaladores e a release
        run: |
          set -euo pipefail
          cd "$(mktemp -d)"
          R="$GITHUB_REPOSITORY"
          for a in $(gh release view "$TAG" -R "$R" --json assets --jq '.assets[].name' | grep '^rustdesk-' || true); do
            novo="ArtspectroRemote-${a#rustdesk-}"
            gh release download "$TAG" -R "$R" -p "$a"
            mv "$a" "$novo"
            gh release upload "$TAG" -R "$R" "$novo" --clobber
            gh release delete-asset "$TAG" "$a" -R "$R" -y
          done
          gh release edit "$TAG" -R "$R" --title "Artspectro Remote ($TAG)" \\
            --notes "Instaladores do Artspectro Remote. Como instalar: https://github.com/$R#instalar"
"""
for arq, chamador, tag in ((nightly, "run-flutter-nightly-build", "nightly"),
                           (WF / "flutter-tag.yml", "run-flutter-tag-build", "${{ github.ref_name }}")):
    tx = arq.read_text()
    if "artspectro-renomear:" not in tx:
        tx = tx.rstrip("\n") + "\n" + JOB_RENOMEAR.replace("__CHAMADOR__", chamador).replace("__TAG__", tag)
        arq.write_text(tx)

p = WF / "flutter-build.yml"
t = p.read_text()


def bloco_job(texto: str, job: str) -> tuple[int, int]:
    m = re.search(rf"^  {re.escape(job)}:\n", texto, re.M)
    if not m:
        sys.exit(f"ERRO: job {job} sumiu do upstream")
    fim = re.search(r"^  [A-Za-z0-9_-]+:\n", texto[m.end():], re.M)
    return m.start(), m.end() + (fim.start() if fim else len(texto) - m.end())


for job in DESLIGAR:
    ini, fim = bloco_job(t, job)
    bloco = t[ini:fim]
    if re.search(r"^    if: false", bloco, re.M):
        continue
    if re.search(r"^    if: .*$", bloco, re.M):
        bloco = re.sub(r"^    if: .*$", "    if: false # artspectro: desligado", bloco, count=1, flags=re.M)
    else:
        bloco = bloco.replace(f"  {job}:\n", f"  {job}:\n    if: false # artspectro: desligado\n", 1)
    t = t[:ini] + bloco + t[fim:]

for job, marca in TIRAR_DA_MATRIZ:
    ini, fim = bloco_job(t, job)
    bloco = t[ini:fim]
    if marca not in bloco:
        continue  # já removido
    novo = re.sub(r"\n +- \{\n(?:(?! +- \{).*\n)*?.*" + re.escape(marca) + r"\n(?:.*\n)*? +\}\n", "\n", bloco, count=1)
    if novo == bloco:
        sys.exit(f"ERRO: não consegui tirar {marca} de {job}")
    t = t[:ini] + novo + t[fim:]

# macOS: o bundle passa a ser <APP>.app
ini, fim = bloco_job(t, "build-for-macOS")
t = t[:ini] + t[ini:fim].replace("RustDesk.app/Contents/MacOS/RustDesk", f"{APP}.app/Contents/MacOS/{APP}").replace("RustDesk.app", f"{APP}.app") + t[fim:]

# Windows: o MSI procura <app-name>.exe no dist; o template de MSI só serve à assinatura da RustDesk.
TROCAS_WIN = [
    ("          python preprocess.py --arp -d ../../rustdesk\n",
     f"          Move-Item ../../rustdesk/rustdesk.exe ../../rustdesk/{APP}.exe\n"
     f"          python preprocess.py --arp -d ../../rustdesk --app-name {APP} -m \"Artspectro\"\n"),
    ("        if: env.UPLOAD_ARTIFACT == 'true'\n        run: |\n          git checkout -- res/msi\n          cp -r ./rustdesk ./rustdesk-msi-template\n",
     "        if: false # artspectro: desligado\n        run: |\n          git checkout -- res/msi\n          cp -r ./rustdesk ./rustdesk-msi-template\n"),
    ("      - name: Upload unsigned msi template\n        if: env.UPLOAD_ARTIFACT == 'true'\n",
     "      - name: Upload unsigned msi template\n        if: false # artspectro: desligado\n"),
]
ini, fim = bloco_job(t, "build-for-windows-flutter")
bloco = t[ini:fim]
for antigo, novo in TROCAS_WIN:
    if novo in bloco:
        continue
    if antigo not in bloco:
        sys.exit(f"ERRO: trecho do Windows sumiu do upstream: {antigo[:60]!r}")
    bloco = bloco.replace(antigo, novo, 1)
t = t[:ini] + bloco + t[fim:]
p.write_text(t)
print("ok: workflows ajustados")
