import time
import datetime
import random
import json
import os
import pika
import sys

DEVICE_ID = os.environ.get('DEVICE_ID')
RABBITMQ_HOST = os.environ.get('RABBITMQ_HOST', 'rabbitmq')
DATA_QUEUE_NAME = 'data_collection_queue' 

if not DEVICE_ID: sys.exit(1)

current_sim_time = datetime.datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

def run():
    global current_sim_time
    print(f"Starting TIME TRAVEL SIMULATOR for {DEVICE_ID}...")
    print(f"Virtual Start Time: {current_sim_time}")
    
    while True:
        if random.random() < 0.2:
            value = random.uniform(15.0, 20.0) 
            print(" [Sim] ⚡ SPIKE GENERATED!")
        else:
            value = random.uniform(1.0, 3.0) 

        measurement = {
            "timestamp": int(current_sim_time.timestamp()), 
            "device_id": DEVICE_ID,
            "measurement_value": round(value, 3)
        }
        
        try:
            connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
            channel = connection.channel()
            channel.queue_declare(queue=DATA_QUEUE_NAME, durable=True)
            channel.basic_publish(
                exchange='',
                routing_key=DATA_QUEUE_NAME,
                body=json.dumps(measurement)
            )
            
            nice_time = current_sim_time.strftime("%H:%M")
            print(f" [Sim] Time: {nice_time} | Sent: {measurement['measurement_value']} kWh")
            
            connection.close()
        except Exception as e:
            print(f"Error: {e}")

        current_sim_time += datetime.timedelta(minutes=10)

        time.sleep(2) 

if __name__ == "__main__":
    run()