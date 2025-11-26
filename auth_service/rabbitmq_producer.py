import pika
import json
import os

RABBITMQ_HOST = os.environ.get('RABBITMQ_HOST', 'rabbitmq')
QUEUE_NAME = 'synchronization_queue'

def send_register_event(uuid, username, role):
    try:
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
        channel = connection.channel()
        channel.queue_declare(queue=QUEUE_NAME, durable=True)
        
        message = {
            "id": str(uuid),
            "username": username,
            "role": role,
            "action": "REGISTER",
            "type": "USER_SYNC"
        }
        
        channel.basic_publish(
            exchange='',
            routing_key=QUEUE_NAME,
            body=json.dumps(message),
            properties=pika.BasicProperties(delivery_mode=2)
        )
        print(f" [x] Sent USER_SYNC (REGISTER) for {username}")
        connection.close()
    except Exception as e:
        print(f"FAILED to send RabbitMQ message: {e}")