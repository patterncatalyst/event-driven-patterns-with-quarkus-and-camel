#!/usr/bin/env bash
# Regenerate every figure: diagrams/specs/<name>.py -> diagrams/<name>.svg + diagrams/<name>.excalidraw.
# Never hand-edit the outputs; edit the spec and run this.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
mkdir -p diagrams
shopt -s nullglob
specs=(diagrams/specs/*.py)
if [[ ${#specs[@]} -eq 0 ]]; then
    echo "build-diagrams: no specs yet"
    exit 0
fi
export PYTHONPATH="$PWD/scripts${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONDONTWRITEBYTECODE=1
# emit() returns C4 layout warnings (text overflow, off-canvas boxes, labels on
# a box or on another label). A spec that emits any of them fails the build.
for spec in "${specs[@]}"; do
    python3 -c "
import runpy, sys, generate_diagram
generate_diagram.OUT = 'diagrams'
warns = []
real_emit = generate_diagram.emit
def checked_emit(*a, **kw):
    w = real_emit(*a, **kw) or []
    warns.extend(w)
    return w
generate_diagram.emit = checked_emit
runpy.run_path(sys.argv[1], run_name='__main__')
if warns:
    sys.exit(f'build-diagrams: {sys.argv[1]}: {len(warns)} layout warning(s)')
" "$spec"
done
echo "build-diagrams: ${#specs[@]} spec(s) built"
