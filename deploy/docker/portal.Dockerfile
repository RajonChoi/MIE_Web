FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements/portal.txt /app/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r /app/requirements.txt

COPY services/portal_service /app/services/portal_service

EXPOSE 8101

CMD ["uvicorn", "services.portal_service.main:app", "--host", "0.0.0.0", "--port", "8101"]
