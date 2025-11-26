import pika
import json
import os
import time
from database import SessionLocal
from models import Measurement, MonitoredDevice
from docker_manager import start_simulator, stop_simulator

RABBITMQ_HOST = os.environ.get('RABBITMQ_HOST', 'rabbitmq')

def process_sync_message(ch, method, properties, body):
    try:
        data = json.loads(body)
        action = data.get("action")
        device_id = data.get("id")
        user_id = data.get("user_id")

        print(f" [Sync Listener] Received {action} for {device_id}")

        if action == "CREATE":
            db = SessionLocal()
            try:
                exists = db.query(MonitoredDevice).filter_by(id=device_id).first()
                if not exists:
                    new_dev = MonitoredDevice(id=device_id, user_id=user_id)
                    db.add(new_dev)
                    db.commit()
            finally:
                db.close()
            
            start_simulator(device_id)

        elif action == "DELETE":
            db = SessionLocal()
            try:
                db.query(MonitoredDevice).filter_by(id=device_id).delete()
                db.commit()
            finally:
                db.close()

            stop_simulator(device_id)

    except Exception as e:
        print(f" [Sync Listener] Error: {e}")

def process_data_message(ch, method, properties, body):
    try:
        data = json.loads(body)
        
        db = SessionLocal()
        try:
            m = Measurement(
                timestamp=data['timestamp'],
                device_id=data['device_id'],
                measurement_value=data['measurement_value']
            )
            db.add(m)
            db.commit()
            print(f" [Data Listener] Saved value {m.measurement_value} for {m.device_id}")
        finally:
            db.close()

    except Exception as e:
        print(f" [Data Listener] Error: {e}")

def start_consuming():
    print(" [Listener] Connecting to RabbitMQ...")
    connection = None
    while True:
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
            break
        except pika.exceptions.AMQPConnectionError:
            print(" [Listener] RabbitMQ not ready, retrying in 5s...")
            time.sleep(5)

    channel = connection.channel()

    channel.queue_declare(queue='synchronization_queue', durable=True)
    channel.queue_declare(queue='data_collection_queue', durable=True)

    channel.basic_consume(queue='synchronization_queue', on_message_callback=process_sync_message, auto_ack=True)
    channel.basic_consume(queue='data_collection_queue', on_message_callback=process_data_message, auto_ack=True)

    print(" [Listener] Waiting for messages...")
    channel.start_consuming()