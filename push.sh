#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${GH_TOKEN:?set GH_TOKEN to a PAT with Contents: Read and write + Workflows: Read and write}"
git -c credential.helper= push "https://x-access-token:${GH_TOKEN}@github.com/Syntax-Larp/Syntax-Larp.git" main
