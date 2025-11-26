FROM python:3.9-slim

WORKDIR /app

COPY device_data_simulator.py .

RUN pip install pika

CMD ["python", "-u", "device_data_simulator.py"]