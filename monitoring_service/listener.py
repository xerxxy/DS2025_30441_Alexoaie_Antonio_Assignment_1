import pika
import json
import os
import time
from database import SessionLocal
from models import Measurement, MonitoredDevice
from docker_manager import start_simulator, stop_simulator

RABBITMQ_HOST = os.environ.get('RABBITMQ_HOST', 'rabbitmq')

DATA_COLLECTION_QUEUE = os.environ.get('DATA_QUEUE', 'ingest_queue_1')

def send_notification(user_id, message):
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
        channel = connection.channel()
        channel.queue_declare(queue='notification_queue', durable=True)
        
        payload = json.dumps({
            "user_id": user_id,
            "message": message,
            "type": "OVERCONSUMPTION_ALERT"
        })
        
        channel.basic_publish(exchange='', routing_key='notification_queue', body=payload)
        connection.close()
        print(f" [Alert] Notification sent to User {user_id}")
    except Exception as e:
        print(f" [Alert] Error sending notification: {e}")

def process_sync_message(ch, method, properties, body):
    try:
        data = json.loads(body)
        action = data.get("action")
        device_id = data.get("id")
        user_id = data.get("user_id")
        max_consumption = float(data.get("max_consumption", 0.0))

        print(f" [Sync] {action} for {device_id}")
        
        if action == "CREATE":
            db = SessionLocal()
            try:
                exists = db.query(MonitoredDevice).filter_by(id=device_id).first()
                if not exists:
                    new_dev = MonitoredDevice(id=device_id, user_id=user_id, max_consumption=max_consumption)
                    db.add(new_dev)
                else:
                    exists.user_id = user_id
                    exists.max_consumption = max_consumption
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
        print(f" [Sync Error] {e}")

def process_data_message(ch, method, properties, body):
    try:
        data = json.loads(body)
        device_id = data.get('device_id')
        value = data.get('measurement_value')
        
        db = SessionLocal()
        try:
            m = Measurement(timestamp=data['timestamp'], device_id=device_id, measurement_value=value)
            db.add(m)
            
            device = db.query(MonitoredDevice).filter_by(id=device_id).first()
            if device and device.max_consumption > 0 and value > device.max_consumption:
                print(f" [Alert] Device {device_id} overload! ({value} > {device.max_consumption})")
                if device.user_id:
                    msg = f"Device {device_id} exceeded limit! Value: {value} kWh"
                    send_notification(device.user_id, msg)
            
            db.commit()
            print(f" [Data] Saved {value} for {device_id} on {DATA_COLLECTION_QUEUE}")
        finally:
            db.close()

    except Exception as e:
        print(f" [Data Error] {e}")

def start_consuming():
    print(f" [Listener] Connecting to RabbitMQ... (Data Queue: {DATA_COLLECTION_QUEUE})")
    connection = None
    while True:
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
            break
        except pika.exceptions.AMQPConnectionError:
            time.sleep(5)

    channel = connection.channel()

    channel.queue_declare(queue='synchronization_queue', durable=True)
    channel.queue_declare(queue='notification_queue', durable=True)
    
    channel.queue_declare(queue=DATA_COLLECTION_QUEUE, durable=True)

    channel.basic_consume(queue='synchronization_queue', on_message_callback=process_sync_message, auto_ack=True)
    
    channel.basic_consume(queue=DATA_COLLECTION_QUEUE, on_message_callback=process_data_message, auto_ack=True)

    print(" [Listener] Waiting for messages...")
    channel.start_consuming()