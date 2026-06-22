FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements/graph_agents.txt /app/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r /app/requirements.txt

COPY services/graph_agents_service /app/services/graph_agents_service

EXPOSE 8040

CMD ["uvicorn", "services.graph_agents_service.main:app", "--host", "0.0.0.0", "--port", "8040"]
