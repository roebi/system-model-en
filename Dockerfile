FROM python:3.12-slim

RUN pip install --no-cache-dir uv \
    && useradd --create-home --uid 1000 app

COPY entrypoint.sh /usr/local/bin/entrypoint.sh

USER app
WORKDIR /work

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["python3", "--version"]
