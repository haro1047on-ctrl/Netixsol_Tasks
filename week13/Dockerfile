FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app/week13

ENV PYTHONPATH=/app
EXPOSE 8000 8501

CMD ["uvicorn", "week13.src.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
