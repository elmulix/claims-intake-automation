FROM python:3.12-slim

WORKDIR /app

# Run as a non-root user
RUN useradd --create-home appuser
COPY --chown=appuser:appuser src/ src/
COPY --chown=appuser:appuser samples/ samples/
COPY --chown=appuser:appuser main.py .
USER appuser

CMD ["python", "main.py"]
