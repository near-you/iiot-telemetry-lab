FROM python:3.14-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
RUN pip install --no-cache-dir paho-mqtt==2.1.0
COPY simulator.py .
CMD ["python", "simulator.py"]
