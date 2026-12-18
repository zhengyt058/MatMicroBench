#!/usr/bin/env bash
# Build wildclawbench-ubuntu:v1.3-agents-gemini057
# with @google/gemini-cli@0.57.0 preinstalled (system Node 22 on base).
#
# Usage:
#   ./docker/build-gemini-image.sh
#   GEMINI_CLI_VERSION=0.57.0 ./docker/build-gemini-image.sh
#
# Verify:
#   docker run --rm wildclawbench-ubuntu:v1.3-agents-gemini057 \
#     bash -lc 'gemini --version && node -v'

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BASE_IMAGE="${BASE_IMAGE:-wildclawbench-ubuntu:v1.3-rg-noclaw-eval-agents}"
TAG="${TAG:-wildclawbench-ubuntu:v1.3-agents-gemini057}"
GEMINI_CLI_VERSION="${GEMINI_CLI_VERSION:-0.57.0}"

if ! docker image inspect "$BASE_IMAGE" >/dev/null 2>&1; then
  echo "missing base image: $BASE_IMAGE" >&2
  exit 1
fi

echo "base:       $BASE_IMAGE"
echo "tag:        $TAG"
echo "gemini-cli: $GEMINI_CLI_VERSION"

docker build \
  -t "$TAG" \
  -f "$ROOT/docker/Dockerfile.gemini" \
  --build-arg "BASE_IMAGE=$BASE_IMAGE" \
  --build-arg "GEMINI_CLI_VERSION=$GEMINI_CLI_VERSION" \
  "$ROOT/docker"

echo
echo "built $TAG"
echo "gemini-cli version inside image:"
docker run --rm "$TAG" bash -lc 'gemini --version && node -v'
