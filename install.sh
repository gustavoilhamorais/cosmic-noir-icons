#!/bin/sh
# COSMIC Noir — install, apply or revert the icon theme for the current user.
#
#   ./install.sh            copy the theme to ~/.local/share/icons/CosmicNoir
#   ./install.sh --apply    copy it and make it the active icon theme
#   ./install.sh --revert   go back to the stock "Cosmic" icon theme
#
# Nothing outside your home folder is touched.
set -eu

NAME=CosmicNoir
SRC=$(cd "$(dirname "$0")" && pwd)
DEST="${XDG_DATA_HOME:-$HOME/.local/share}/icons/$NAME"
CFG="${XDG_CONFIG_HOME:-$HOME/.config}/cosmic"
MODES="$CFG/com.system76.CosmicTheme.Light/v2/icon_theme $CFG/com.system76.CosmicTheme.Dark/v2/icon_theme"
TK="$CFG/com.system76.CosmicTk/v1/icon_theme"

restart_panel() {
    # cosmic-session starts the panel again by itself
    pkill -x cosmic-panel 2>/dev/null || true
}

install_theme() {
    if [ "$SRC" != "$DEST" ]; then
        mkdir -p "$DEST"
        cp -r "$SRC/index.theme" "$SRC"/[0-9]*x[0-9]* "$SRC/scalable" "$DEST/"
    fi
    echo "Installed to $DEST"
}

set_theme() {
    for f in $MODES $TK; do
        mkdir -p "$(dirname "$f")"
        printf '"%s"' "$1" > "$f"
    done
    command -v gsettings >/dev/null && gsettings set org.gnome.desktop.interface icon-theme "$1" || true
}

case "${1:-}" in
    "")       install_theme ;;
    --apply)  install_theme; set_theme "$NAME"; restart_panel; echo "Applied $NAME" ;;
    --revert)
        rm -f $MODES
        printf '"Cosmic"' > "$TK"
        command -v gsettings >/dev/null && gsettings set org.gnome.desktop.interface icon-theme Cosmic || true
        restart_panel
        echo "Back to Cosmic. Remove $DEST to uninstall." ;;
    *) echo "usage: $0 [--apply | --revert]" >&2; exit 2 ;;
esac
