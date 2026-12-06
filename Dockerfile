FROM python:3.12-slim

# Apply Debian security fixes that are newer than the base image.
RUN apt-get update \
    && apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv \
    && useradd --create-home --uid 1000 app

COPY entrypoint.sh /usr/local/bin/entrypoint.sh

USER app
WORKDIR /work

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["python3", "--version"]
