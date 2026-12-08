<p align="center"><img src="artspectro/docs/logo.png" alt="Artspectro Remote" width="128"></p>

<h1 align="center">Artspectro Remote</h1>

<p align="center">Acesso remoto da <a href="https://artspectro.com.br">Artspectro</a> para suporte técnico.</p>

O Artspectro Remote já vem configurado com o servidor da Artspectro. Para receber suporte:
instale, abra e informe ao técnico o **ID** e a **senha** que aparecem na tela.

## Instalar

Baixe o arquivo do seu sistema na página de
[Releases](https://github.com/luizsantosws/artspectro-remote/releases/latest):

| Sistema | Arquivo | Observação |
|---|---|---|
| Windows 10/11 | `ArtspectroRemote-<versão>-x86_64.exe` | Roda sem instalar; dentro dele há a opção de instalar |
| Windows (instalador) | `ArtspectroRemote-<versão>-x86_64.msi` | Para instalar direto ou distribuir em várias máquinas |
| Mac Apple Silicon (M1 em diante) | `ArtspectroRemote-<versão>-aarch64.dmg` | Arraste para Aplicativos |
| Mac Intel | `ArtspectroRemote-<versão>-x86_64.dmg` | Arraste para Aplicativos |
| Android | `ArtspectroRemote-<versão>-aarch64-signed.apk` | Permita "instalar apps desconhecidos" |
| Linux (Debian/Ubuntu) | `ArtspectroRemote-<versão>-x86_64.deb` | `sudo apt install ./arquivo.deb` |

### Avisos na primeira vez

Os instaladores ainda não têm assinatura de código paga, então o sistema avisa:

- **Windows:** "O Windows protegeu o computador" → **Mais informações** → **Executar assim mesmo**.
- **Mac:** abra uma vez; quando bloquear, vá em **Ajustes do Sistema → Privacidade e Segurança** →
  **Abrir mesmo assim**. Depois libere **Gravação de Tela** e **Acessibilidade** para o Artspectro Remote
  (o próprio programa mostra o caminho).
- **Android:** ao abrir, ative o serviço de acessibilidade e a captura de tela que o app pede.

## Licença

Distribuído sob a [AGPL-3.0](LICENCE). O Artspectro Remote é baseado no
[RustDesk](https://github.com/rustdesk/rustdesk) (© Purslane Tech Pte. Ltd.), cujos avisos de
copyright e licença são mantidos no código e na tela "Sobre". O código-fonte completo desta versão é
este repositório. Artspectro® é marca da Artspectro; este projeto não é afiliado à Purslane.
