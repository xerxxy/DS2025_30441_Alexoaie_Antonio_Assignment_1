import pika
import json
import os
import time
import sys

RABBITMQ_HOST = os.environ.get('RABBITMQ_HOST', 'rabbitmq')
INPUT_QUEUE = 'data_collection_queue'
NUM_REPLICAS = 3
LAST_USED = 0

def get_replica_queue():
    
    global LAST_USED
    LAST_USED += 1 
    
    return (LAST_USED - 1) % 3 + 1

def process_message(ch, method, properties, body):
    try:
        data = json.loads(body)
        device_id = data.get("device_id")
        
        target_queue = get_replica_queue()
        
        ch.basic_publish(
            exchange='',
            routing_key=f"ingest_queue_{target_queue}",
            body=body,
            properties=pika.BasicProperties(
                delivery_mode=2,
            )
        )
        print(f" [LB] Routed Device {device_id} -> {target_queue}")
        
    except Exception as e:
        print(f" [LB] Error processing message: {e}")
    
    ch.basic_ack(delivery_tag=method.delivery_tag)

def start_load_balancer():
    print(" [LB] Connecting to RabbitMQ...")
    connection = None
    while True:
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
            break
        except pika.exceptions.AMQPConnectionError:
            print(" [LB] Retrying connection in 5s...")
            time.sleep(5)

    channel = connection.channel()

    channel.queue_declare(queue=INPUT_QUEUE, durable=True)

    for i in range(1, NUM_REPLICAS + 1):
        q_name = f"ingest_queue_{i}"
        channel.queue_declare(queue=q_name, durable=True)
        print(f" [LB] Declared output queue: {q_name}")

    channel.basic_consume(queue=INPUT_QUEUE, on_message_callback=process_message)
    
    print(" [LB] Load Balancer Running. Waiting for data...")
    channel.start_consuming()

if __name__ == "__main__":
    try:
        start_load_balancer()
    except KeyboardInterrupt:
        print('Interrupted')
        try:
            sys.exit(0)
        except SystemExit:
            os._exit(0)