FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py agent.py core.py ./
COPY workspace/skills ./workspace/skills
ENV PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8080", "--server.headless=true"]
