import pika
import json
import os
import asyncio
from manager import manager

RABBITMQ_HOST = os.environ.get('RABBITMQ_HOST', 'rabbitmq')

def start_notification_listener(main_loop):

    connection = None
    print(" [Comm Listener] Connecting to RabbitMQ...")
    
    while True:
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
            break
        except Exception as e:
            print(" [Comm Listener] RabbitMQ not ready, retrying in 5s...")
            import time
            time.sleep(5)

    channel = connection.channel()
    channel.queue_declare(queue='notification_queue', durable=True)

    def callback(ch, method, properties, body):
        try:
            data = json.loads(body)
            user_id = data.get("user_id")
            message = data.get("message")
            
            print(f" [Comm Listener] Received alert for {user_id}")

            asyncio.run_coroutine_threadsafe(
                manager.send_to_user(f"⚠️ ALERT: {message}", user_id), 
                main_loop
            )

        except Exception as e:
            print(f" [Comm Listener] Error processing message: {e}")

    channel.basic_consume(queue='notification_queue', on_message_callback=callback, auto_ack=True)
    print(" [Comm Listener] Started listening for notifications...")
    channel.start_consuming()