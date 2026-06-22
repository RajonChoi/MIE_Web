FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements/cmdb.txt /app/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r /app/requirements.txt

COPY services/cmdb_service /app/services/cmdb_service

EXPOSE 8102

CMD ["uvicorn", "services.cmdb_service.main:app", "--host", "0.0.0.0", "--port", "8102"]
