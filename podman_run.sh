#!/usr/bin/env bash
# Run a command in the system-model-en container with the repo mounted at /work.
# Builds the image first when it is missing. Safe to run repeatedly.
set -euo pipefail

readonly IMAGE_NAME="system-model-en"
readonly IMAGE_TAG="${IMAGE_TAG:-dev}"
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if ! podman image exists "${IMAGE_NAME}:${IMAGE_TAG}"; then
  "${repo_root}/podman_build.sh"
fi

podman run \
  --rm \
  --userns=keep-id \
  --volume "${repo_root}:/work:Z" \
  --workdir /work \
  "${IMAGE_NAME}:${IMAGE_TAG}" \
  "$@"
