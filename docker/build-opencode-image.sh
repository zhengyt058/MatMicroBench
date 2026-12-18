#!/usr/bin/env bash
# Build wildclawbench-ubuntu:v1.3-rg-noclaw-eval-opencode
# with nvm + Node 22 + opencode-ai preinstalled under /root/.nvm.
#
# Usage:
#   ./docker/build-opencode-image.sh
#   OPENCODE_VERSION=1.2.3 ./docker/build-opencode-image.sh
#
# After a successful build, point the eval tag at the new image so existing
# task.toml files pick it up (optional; keeps a backup tag):
#   docker tag wildclawbench-ubuntu:v1.3-rg-noclaw-eval \
#              wildclawbench-ubuntu:v1.3-rg-noclaw-eval-pre-opencode
#   docker tag wildclawbench-ubuntu:v1.3-rg-noclaw-eval-opencode \
#              wildclawbench-ubuntu:v1.3-rg-noclaw-eval
#
# Verify:
#   docker run --rm wildclawbench-ubuntu:v1.3-rg-noclaw-eval-opencode \
#     bash -lc '. ~/.nvm/nvm.sh && opencode --version && node -v'

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BASE_IMAGE="${BASE_IMAGE:-wildclawbench-ubuntu:v1.3-rg-noclaw-eval}"
TAG="${TAG:-wildclawbench-ubuntu:v1.3-rg-noclaw-eval-opencode}"
OPENCODE_VERSION="${OPENCODE_VERSION:-latest}"
NVM_VERSION="${NVM_VERSION:-v0.40.2}"
NODE_MAJOR="${NODE_MAJOR:-22}"

if ! docker image inspect "$BASE_IMAGE" >/dev/null 2>&1; then
  echo "missing base image: $BASE_IMAGE" >&2
  exit 1
fi

echo "base:     $BASE_IMAGE"
echo "tag:      $TAG"
echo "opencode: $OPENCODE_VERSION"
echo "nvm:      $NVM_VERSION"
echo "node:     $NODE_MAJOR"

docker build \
  -t "$TAG" \
  -f "$ROOT/docker/Dockerfile.opencode" \
  --build-arg "OPENCODE_VERSION=$OPENCODE_VERSION" \
  --build-arg "NVM_VERSION=$NVM_VERSION" \
  --build-arg "NODE_MAJOR=$NODE_MAJOR" \
  "$ROOT/docker"

echo
echo "built $TAG"
echo "opencode version inside image:"
docker run --rm "$TAG" bash -lc '. ~/.nvm/nvm.sh && opencode --version && node -v'
