import pika
import json
import os

RABBITMQ_HOST = os.environ.get('RABBITMQ_HOST', 'rabbitmq')
QUEUE_NAME = 'synchronization_queue'

def send_device_event(device_id, user_id, action, max_consumption=0.0):
    connection = None
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
        channel = connection.channel()
        
        channel.queue_declare(queue=QUEUE_NAME, durable=True)
        
        message = {
            "id": str(device_id),
            "user_id": str(user_id) if user_id else None,
            "max_consumption": float(max_consumption) if max_consumption else 0.0,
            "action": action,
            "type": "DEVICE_SYNC"
        }
        
        channel.basic_publish(
            exchange='',
            routing_key=QUEUE_NAME,
            body=json.dumps(message),
            properties=pika.BasicProperties(
                delivery_mode=2,  
            )
        )
        
        print(f" [x] RabbitMQ: Sent {action} for Device {device_id} (Max: {max_consumption})")

    except Exception as e:
        print(f" [!] RabbitMQ ERROR: Could not send message. Reason: {e}")
    finally:
        if connection and not connection.is_closed:
            connection.close()