#!/usr/bin/env bash
# Build panel-opacity.plasmoid from the package/ folder.
set -euo pipefail
cd "$(dirname "$0")/package"
rm -f ../panel-opacity.plasmoid
zip -r ../panel-opacity.plasmoid metadata.json contents >/dev/null
echo "Built panel-opacity.plasmoid"
