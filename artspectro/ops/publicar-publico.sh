#!/usr/bin/env bash
# Envia ao repositório PÚBLICO (luizsantosws/artspectro-remote) o código do cliente SEM o que
# é só da operação (servidor, documentação de infraestrutura). O repo privado continua a fonte.
#   bash artspectro/ops/publicar-publico.sh            (na raiz do repo, depois do commit)
# Monta um commit novo com a árvore do master menos os caminhos PRIVADOS, sobre o último commit
# publicado (ou sobre o commit do upstream, na primeira vez). Nenhum commit do master vai junto.
set -euo pipefail
cd "$(dirname "$0")/../.."
PRIVADOS=(artspectro/servidor artspectro/docs/OPERACAO.md)
# Material do projeto original que não serve ao público da Artspectro (guias de contribuição,
# READMEs traduzidos, metadados de loja, doações, modelos de issue/PR do upstream)
FORA_DO_PUBLICO=(docs AGENTS.md GEMINI.md fastlane .github/FUNDING.yml .github/ISSUE_TEMPLATE
                 .github/pull_request_template.md)
REMOTO=publico
RAMO=master

[[ -z "$(git status --porcelain)" ]] || { echo "✖ árvore suja: faça commit antes" >&2; exit 1; }
git remote get-url "$REMOTO" >/dev/null 2>&1 || { echo "✖ remote '$REMOTO' não existe" >&2; exit 1; }
git fetch -q "$REMOTO" 2>/dev/null || true

IDX=$(mktemp); trap 'rm -f "$IDX"' EXIT
export GIT_INDEX_FILE="$IDX"
git read-tree master
git rm -r -q --cached --ignore-unmatch "${PRIVADOS[@]}" "${FORA_DO_PUBLICO[@]}"
# README da raiz = o da Artspectro (caminhos ajustados para a raiz)
LEIA=$(git show master:artspectro/README.md | sed -e 's#src="docs/logo.png"#src="artspectro/docs/logo.png"#' \
       -e 's#(\.\./LICENCE)#(LICENCE)#' | git hash-object -w --stdin)
git update-index --cacheinfo 100644,"$LEIA",README.md
ARVORE=$(git write-tree)
unset GIT_INDEX_FILE

# Conferência: nada de infraestrutura na árvore pública
if git grep -q -E '192\.168\.|191\.37\.|MikroTik|/docker/rustdesk/artspectro/servidor' "$ARVORE" -- artspectro README.md ':!artspectro/ops/publicar-publico.sh'; then
  git grep -n -E '192\.168\.|191\.37\.|MikroTik' "$ARVORE" -- artspectro README.md ':!artspectro/ops/publicar-publico.sh' >&2
  echo "✖ a árvore pública tem dado de infraestrutura" >&2; exit 1
fi

PAI=$(git rev-parse -q --verify "$REMOTO/$RAMO" || true)
[[ -n "$PAI" ]] || PAI=$(git merge-base master upstream/master)
if [[ "$(git rev-parse "$PAI^{tree}")" == "$ARVORE" ]]; then echo "nada novo para publicar"; exit 0; fi
MSG="Artspectro Remote: $(git log -1 --format=%s master)"
COMMIT=$(git commit-tree "$ARVORE" -p "$PAI" -m "$MSG")
git push "$REMOTO" "$COMMIT:refs/heads/$RAMO"
echo "✔ publicado $COMMIT em $REMOTO/$RAMO"
