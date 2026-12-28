#!/bin/sh
# Run from a local checkout. Never grant hook trust or register a login item.
set -eu
root=$(CDPATH='' cd -P "$(dirname "$0")" && pwd)
PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"
export PATH
case "${1:-}" in
    --deps-only) exec /bin/sh "$root/plugins/codex-usage-stick/scripts/python.sh" --setup ;;
    "") ;;
    *) echo "Usage: ./install.command [--deps-only]" >&2; exit 2 ;;
esac

cli=$(command -v codex || true)
if [ -z "$cli" ]; then
    for candidate in /Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex \
                     /Applications/Codex.app/Contents/Resources/codex; do
        if [ -x "$candidate" ]; then
            cli="$candidate"
            break
        fi
    done
fi
if [ -z "$cli" ] || ! "$cli" plugin add --help >/dev/null 2>&1; then
    echo "Install a current Codex CLI, or run ./install.command --deps-only and install the marketplace in Codex." >&2
    exit 1
fi

/bin/sh "$root/plugins/codex-usage-stick/scripts/python.sh" --setup
"$cli" plugin marketplace add "$root"
"$cli" plugin add codex-usage-stick@codex-usage-stick-marketplace
echo "Keep this folder in place. Reopen Codex and review the StickS3 hooks."
echo "Turn on the StickS3, start a new conversation and confirm the Bluetooth code on your Mac."
