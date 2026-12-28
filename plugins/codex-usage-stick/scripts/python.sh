#!/bin/sh
# The GUI may have a different PATH than Terminal. Keep packages out of the
# plugin cache so importing Bleak never changes the trusted plugin contents.
set -eu
venv="$HOME/.codex/codex-usage-stick-venv"
setup=false
if [ "$1" = "--setup" ]; then
    setup=true
fi

modern_python() {
    [ -x "$1" ] && "$1" -I -B -c 'import sys; sys.exit(sys.version_info < (3, 10))' </dev/null 2>/dev/null
}

has_bleak() {
    "$1" -B -c 'from bleak import BleakClient, BleakScanner' </dev/null 2>/dev/null
}

# Always prefer the interpreter selected during setup. Never install from a hook.
if $setup && [ -e "$venv" ] && ! modern_python "$venv/bin/python"; then
    echo "An incompatible environment exists at $venv. Move it aside and rerun setup." >&2
    exit 1
fi

for py in "$venv/bin/python" "$(command -v python3 || true)" \
        /opt/homebrew/bin/python3 /usr/local/bin/python3 \
        /opt/homebrew/opt/python@3.*/bin/python3.[0-9][0-9] \
        /usr/local/opt/python@3.*/bin/python3.[0-9][0-9] \
        /Library/Frameworks/Python.framework/Versions/Current/bin/python3 \
        /usr/bin/python3; do
    modern_python "$py" || continue
    if $setup; then
        if [ ! -e "$venv" ]; then
            "$py" -I -m venv "$venv"
        fi
        py="$venv/bin/python"
        if ! has_bleak "$py"; then
            "$py" -m pip install 'bleak>=1,<4'
        fi
        "$py" -B -c 'from bleak import BleakClient, BleakScanner'
        echo "Bluetooth environment ready at $venv"
        exit 0
    fi
    if has_bleak "$py"; then
        exec "$py" -B "$@"
    fi
done

echo "Codex Usage Stick needs Python 3.10+ and Bleak. Run ./install.command --deps-only from the repository." >&2
exit 1
