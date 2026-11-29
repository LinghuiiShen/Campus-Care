FROM python:3.12-slim@sha256:5e2bdb1b0d542d5039cffb8181c65930093949194a65c365dfb1b0fe13a4fa5b
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY app/ /app/app/
COPY knowledge/ /app/knowledge/
USER 10001:10001
CMD ["python3", "-m", "app.team_gateway", "--members-file", "/run/project/members.json", "--container-model"]
