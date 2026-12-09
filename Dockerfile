FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 TASK_DATABASE=/data/tasks.sqlite3
WORKDIR /app

COPY requirements.txt .
RUN apt-get update \
    && apt-get upgrade -y \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir -r requirements.txt \
    && useradd --uid 10001 --user-group --no-create-home securetask \
    && install -d -o securetask -g securetask /data

COPY app.py .
COPY templates/ templates/
COPY static/ static/

USER securetask
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--threads", "2", "--no-control-socket", "app:create_app()"]
