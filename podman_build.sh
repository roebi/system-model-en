#!/usr/bin/env bash
# Build the system-model-en container image. Safe to run repeatedly.
set -euo pipefail

readonly IMAGE_NAME="system-model-en"
readonly IMAGE_TAG="${IMAGE_TAG:-dev}"
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

podman build \
  --pull=newer \
  --tag "${IMAGE_NAME}:${IMAGE_TAG}" \
  --file "${repo_root}/Dockerfile" \
  "${repo_root}"
