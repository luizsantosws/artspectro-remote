<p align="center"><img src="docs/logo.png" alt="Artspectro Remote" width="128"></p>

# Artspectro Remote

Acesso remoto da Artspectro, feito a partir do [RustDesk](https://github.com/rustdesk/rustdesk)
(AGPL-3.0). O programa já vem configurado com o servidor da Artspectro: é só instalar, abrir e passar
o **ID** e a **senha** que aparecem na tela para quem vai dar o suporte.

## Instalar

Baixe o arquivo do seu sistema na página de
[Releases](https://github.com/luizsantosws/artspectro-remote/releases/latest):

| Sistema | Arquivo | Observação |
|---|---|---|
| Windows 10/11 | `rustdesk-<versão>-x86_64.exe` | Roda sem instalar. Para instalar, use o `.msi` |
| Windows (instalador) | `rustdesk-<versão>-x86_64.msi` | |
| Mac Apple Silicon (M1 em diante) | `rustdesk-<versão>-aarch64.dmg` | Arraste para Aplicativos |
| Mac Intel | `rustdesk-<versão>-x86_64.dmg` | Arraste para Aplicativos |
| Android | `rustdesk-<versão>-aarch64-signed.apk` | Permita "instalar apps desconhecidos" |
| Linux (Debian/Ubuntu) | `rustdesk-<versão>-x86_64.deb` | `sudo apt install ./arquivo.deb` |

### Avisos na primeira vez

Os instaladores não têm assinatura paga de código, então o sistema avisa:

- **Windows:** "O Windows protegeu o computador" → **Mais informações** → **Executar assim mesmo**.
- **Mac:** abra uma vez; quando bloquear, vá em **Ajustes do Sistema → Privacidade e Segurança** →
  **Abrir mesmo assim**. Depois libere **Gravação de Tela** e **Acessibilidade** para o Artspectro Remote
  (o próprio programa mostra o caminho).
- **Android:** ao abrir, ative o serviço de acessibilidade e a captura de tela que o app pede.

## Como é feito

O código é o do RustDesk com a marca aplicada por scripts, para dar para atualizar quando sai versão nova:

```
artspectro-remote/
├── artspectro/                 o que é da Artspectro
│   ├── marca/                  marca.conf (nome, servidor, chave pública), gerar-icones.py, aplicar-marca.py
│   │   ├── fonte/              logo original
│   │   └── gerado/             ícones prontos, nos mesmos caminhos do repositório
│   ├── ops/                    ajustar-workflows.py (CI enxugado), atualizar-upstream.sh
│   └── docs/                   logo
├── .github/workflows/          compilação no GitHub Actions (Windows, macOS, Android, Linux)
├── libs/hbb_common/            do RustDesk, vendorizado: leva o servidor e a chave pública
├── flutter/  src/  libs/  res/ código do RustDesk (com ícones e nomes trocados)
└── README.md                   README original do RustDesk, com um cabeçalho apontando para cá
```

- Nome interno `ArtspectroRemote` (no Linux continua `RustDesk`, porque o pacote `.deb` e o serviço
  dependem do binário se chamar `rustdesk`); Android `br.com.artspectro.remote`.
- A atualização automática do RustDesk fica desligada: as versões novas saem por aqui.
- Compilar: Actions → **Artspectro Remote: compilar** → *Run workflow*. Os arquivos vão para a release `nightly`.

## Licença e código-fonte

AGPL-3.0, igual ao RustDesk. O código-fonte completo desta versão é este repositório.
RustDesk é marca da Purslane Ltd.; este projeto não é afiliado a ela.
