#!/usr/bin/env bash
#
# deploy.sh - build the widget and put it on the TV in one step.
#
# Wraps tools/package.sh and the Apps2Samsung CLI (`install <file> --tv <ip>`).
# The CLI signs the package with the certificate it already keeps for this TV,
# so this works without Tizen Studio, `zip`, `sdb` or an author-signature.xml.
#
# The TV address comes from $SUBTIZEN_TV, else tools/tv.local (gitignored, one
# line with the IP). Find it with: apps2samsung-cli scan
#
# Usage:
#   ./tools/deploy.sh                 build, install, stay quiet
#   ./tools/deploy.sh --launch        build, install, open the app on the TV
#   ./tools/deploy.sh --scan          find the TV on the network and stop
#   ./tools/deploy.sh <install args>  anything else is passed to the CLI's install
#
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="$ROOT/dist/SubTizen.wgt"
TV_FILE="$ROOT/tools/tv.local"

# The CLI is a stand-alone Windows binary; `apps2samsung-cli` is on PATH only
# when it was installed that way, so check the usual download locations too.
find_cli() {
    if [ -n "${APPS2SAMSUNG_CLI:-}" ]; then
        printf '%s\n' "$APPS2SAMSUNG_CLI"
        return 0
    fi
    if command -v apps2samsung-cli >/dev/null 2>&1; then
        command -v apps2samsung-cli
        return 0
    fi
    ls "$HOME/Desktop/apps2samsung-cli.exe" \
       "$HOME/Downloads"/Apps2Samsung.Cli*/apps2samsung-cli.exe 2>/dev/null | head -n1
}

CLI="$(find_cli || true)"
if [ -z "$CLI" ]; then
    echo "!! apps2samsung-cli not found." >&2
    echo "!! Set APPS2SAMSUNG_CLI=/path/to/apps2samsung-cli(.exe) and run again." >&2
    exit 1
fi

if [ "${1:-}" = "--scan" ]; then
    "$CLI" scan --plain
    exit 0
fi

TV="${SUBTIZEN_TV:-}"
if [ -z "$TV" ] && [ -f "$TV_FILE" ]; then
    TV="$(head -n1 "$TV_FILE" | tr -d '[:space:]')"
fi
if [ -z "$TV" ]; then
    echo "!! No TV address. Run './tools/deploy.sh --scan', then:" >&2
    echo "!!   echo <ip> > tools/tv.local     (or export SUBTIZEN_TV=<ip>)" >&2
    exit 1
fi

LAUNCH=()
if [ "${1:-}" = "--launch" ]; then
    LAUNCH=(--launch)
    shift
fi

"$ROOT/tools/package.sh"
echo "==> Installing on $TV with $CLI"

# A TV frequently closes the first SDB connection of a session (cold pairing,
# or the CLI's TV-Store fallback taking the screen), so retry before giving up
# rather than sending the user to the Developer Mode settings page.
attempt=1
while true; do
    if "$CLI" install "$OUT" --tv "$TV" --plain -y "${LAUNCH[@]}" "$@"; then
        exit 0
    fi
    if [ "$attempt" -ge 3 ]; then
        echo "!! Install failed $attempt times." >&2
        echo "!! Check, on the TV: Developer Mode on, Host PC IP = this machine, then" >&2
        echo "!! power the TV off at the wall for 30 s." >&2
        exit 1
    fi
    attempt=$((attempt + 1))
    echo "!! SDB dropped the connection; retrying ($attempt/3)..." >&2
    sleep 3
done
