FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY trace_ai/ ./trace_ai/
COPY incidents/ ./incidents/
COPY ui/ ./ui/
COPY simulator/ ./simulator/

RUN useradd --create-home --shell /bin/bash appuser \
    && mkdir -p /app/outputs \
    && chown -R appuser:appuser /app/outputs

USER appuser

ENTRYPOINT ["python", "-m", "trace_ai.cli"]
CMD ["incidents/case_01", "--out", "outputs"]
