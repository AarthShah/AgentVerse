FROM python:3.10-slim

LABEL maintainer="AgentVerse Team"
LABEL version="1.0.0"

WORKDIR /app

COPY requirements.txt .env.example ./
RUN pip install --no-cache-dir -r requirements.txt flake8 pytest

COPY . .

EXPOSE 8080

ENTRYPOINT ["python", "main.py"]
