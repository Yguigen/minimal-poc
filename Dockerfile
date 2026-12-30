FROM python:3.12-slim-bookworm
WORKDIR /app
COPY server.py attack.html go.html ./
ENV PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["python", "server.py"]