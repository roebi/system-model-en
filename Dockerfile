FROM python:3.12-slim

# Apply Debian security fixes that are newer than the base image.
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

# uv comes as a static binary from the official image, so pip is not needed.
# The pip bundled with the base image has known vulnerabilities (Trivy High),
# so it is removed. uv runs everything (uv run --with ...).
COPY --from=ghcr.io/astral-sh/uv:0.13.13 /uv /uvx /usr/local/bin/

RUN python3 -m pip uninstall --yes pip \
    && useradd --create-home --uid 1000 app

COPY entrypoint.sh /usr/local/bin/entrypoint.sh

USER app
WORKDIR /work

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["python3", "--version"]
