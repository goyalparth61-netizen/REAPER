# Build separately from the API image. No project code or secrets are copied.
FROM python:3.12-slim
RUN python -m pip install --no-cache-dir 'pytest>=8.3,<10' \
    && useradd --create-home --uid 1000 verifier
USER 1000:1000
WORKDIR /workspace
