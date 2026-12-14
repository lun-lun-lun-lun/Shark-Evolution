#!/usr/bin/env bash
# Every check that runs without Studio: types (new and old solver), style, lint, the Lune specs, and the quick
# offline checks (the server and the looks in ree, the HUD in rur).
# Run from the repository root:  bash tools/check.sh
set -euo pipefail

BIN="${ROKIT_BIN:-$HOME/.rokit/bin}"
DEFS=".cache/globalTypes.None.d.luau"

if [ ! -f "$DEFS" ]; then
	mkdir -p .cache
	curl -sfL -o "$DEFS" "https://raw.githubusercontent.com/JohnnyMorganz/luau-lsp/main/scripts/globalTypes.None.d.luau"
fi

"$BIN/rojo" sourcemap default.project.json -o sourcemap.json >/dev/null

status=0
for solver in true false; do
	out=$("$BIN/luau-lsp" analyze --platform=roblox --sourcemap=sourcemap.json "--definitions=@roblox=$DEFS" \
		"--flag:LuauSolverV2=$solver" src 2>&1 | grep -v '^\[INFO\]\|didChangeWatchedFiles' || true)
	if [ -n "$out" ]; then
		echo "luau-lsp (new solver: $solver):"
		echo "$out"
		status=1
	fi
done
[ $status -eq 0 ] && echo "types: clean"

python tools/blink.py check || status=1
"$BIN/stylua" --check src tests && echo "style: clean" || status=1
"$BIN/selene" src | tail -3 || status=1
"$BIN/lune" run tests/run.luau | tail -1 || status=1

# The offline tools (wiki/systems/offline-tools.md), each skipped where it isn't installed: the server whole in ree
# (1 s), the looks check in our build of ree (2 s), and the HUD on every screen in rur (12 s).
OURS="../roblox-engine-emulator/target/release/ree.exe"
if [ -n "${SE_REE:-}" ] || [ -x "$OURS" ] || [ -x "$BIN/ree.exe" ] || [ -x "$BIN/ree" ]; then
	python tools/ree_check.py | tail -2 || status=1
else
	echo "ree: not installed, skipped (rokit install)"
fi
if [ -n "${SE_REE:-}" ] || [ -x "$OURS" ]; then
	python tools/studio_check.py | tail -1 || status=1
else
	echo "our build of ree: not built, the looks check skipped (tools/ree_path.py)"
fi
if [ -n "${SE_RUR:-}" ] || [ -x "$BIN/rur-native.exe" ] || [ -x "$BIN/rur-native" ]; then
	python tools/hud_check.py | tail -1 || status=1
else
	echo "rur: not installed, the HUD check skipped (rokit install)"
fi
exit $status
