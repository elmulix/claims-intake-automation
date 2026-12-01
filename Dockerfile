FROM python:3.12-slim

WORKDIR /app

# Run as a non-root user; it owns /app so it can write output/
RUN useradd --create-home appuser && chown appuser:appuser /app
COPY --chown=appuser:appuser src/ src/
COPY --chown=appuser:appuser samples/ samples/
COPY --chown=appuser:appuser main.py .
USER appuser

CMD ["python", "main.py"]
