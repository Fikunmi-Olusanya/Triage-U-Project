# TriageU Production & Lab 8 Container Image
FROM python:3.11-slim

LABEL maintainer="TriageU Team (SEG 4105 - uOttawa)"
LABEL description="TriageU: AI-Assisted Bilingual Ticket Triage for a University IT Help Desk"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY src/ /app/src/
COPY tests/ /app/tests/
COPY sql/ /app/sql/
COPY app.py demo_cli.py run_code_analysis.py /app/

EXPOSE 5000

CMD ["flask", "--app", "app", "run", "--host", "0.0.0.0", "--port", "5000"]
