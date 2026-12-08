#!/usr/bin/env bash
# Traz uma versão nova do RustDesk para o Artspectro Remote.
#   bash artspectro/ops/atualizar-upstream.sh            (na raiz do repo, árvore limpa)
# Depois: revisar `git status`, testar com o workflow e só então dar push.
set -euo pipefail
cd "$(dirname "$0")/../.."
[[ -z "$(git status --porcelain)" ]] || { echo "✖ árvore suja: faça commit antes" >&2; exit 1; }

git fetch upstream master
# Conflitos esperados: workflows apagados (manter apagados), README (manter o cabeçalho),
# libs/hbb_common (era submódulo; resolvido abaixo).
if ! git merge --no-edit upstream/master; then
  for f in $(git diff --name-only --diff-filter=U); do
    case "$f" in
      .github/workflows/*) git rm -q "$f" 2>/dev/null || git checkout --theirs -- "$f" ;;
    esac
  done
  echo "⚠ resolva os conflitos restantes (git status), rode este script de novo a partir do passo do hbb_common"
fi

# hbb_common: o upstream fixa um commit do submódulo; copiamos esse commit por cima do vendorizado.
NOVO=$(git ls-tree upstream/master libs/hbb_common | awk '{print $3}')
ATUAL=$(cat artspectro/ops/hbb_common.upstream)
if [[ -n "$NOVO" && "$NOVO" != "$ATUAL" ]]; then
  TMP=$(mktemp -d)
  git clone -q https://github.com/rustdesk/hbb_common "$TMP/hbb"
  git -C "$TMP/hbb" checkout -q "$NOVO"
  rm -rf libs/hbb_common && mkdir -p libs/hbb_common
  (cd "$TMP/hbb" && git archive HEAD) | tar -x -C libs/hbb_common
  rm -rf "$TMP"
  echo "$NOVO" > artspectro/ops/hbb_common.upstream
  echo "hbb_common: $ATUAL → $NOVO"
fi
git rm -q --cached .gitmodules 2>/dev/null || true; rm -f .gitmodules
git rm -q --cached libs/hbb_common 2>/dev/null || true

python3 -I artspectro/marca/aplicar-marca.py
python3 -I artspectro/ops/ajustar-workflows.py
git add -A
echo "✔ pronto para revisar e commitar (git diff --cached --stat)"
