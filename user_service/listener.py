import pika
import json
import os
import time
from database_sync import get_sync_db
from db.models import UserModel

RABBITMQ_HOST = os.environ.get('RABBITMQ_HOST', 'rabbitmq')

def process_message(ch, method, properties, body):
    print(f" [DEBUG] RAW PACKET: {body}", flush=True)
    
    try:
        data = json.loads(body)
        print(f" [DEBUG] Parsed Data: {data}", flush=True)

        if data.get("type") == "USER_SYNC" and data.get("action") == "REGISTER":
            
            user_uuid = data.get("id")
            username = data.get("username")
            role = data.get("role")
            
            print(f" [Listener] Processing Registration for: {username}", flush=True)
            
            db = get_sync_db()
            try:
                exists = db.query(UserModel).filter(UserModel.uuid == user_uuid).first()
                if not exists:
                    new_user = UserModel(
                        uuid=user_uuid, 
                        username=username, 
                        role=role
                    )
                    db.add(new_user)
                    db.commit()
                    print(f" [Listener] SUCCESS: User {username} created in DB.", flush=True)
                else:
                    print(f" [Listener] User {username} already exists.", flush=True)
            except Exception as e:
                print(f" [Listener] DB Error: {e}", flush=True)
                db.rollback()
            finally:
                db.close()
        else:
             print(f" [DEBUG] Ignoring message type: {data.get('type')}", flush=True)

    except Exception as e:
        print(f" [Listener] CRITICAL ERROR: {e}", flush=True)

def start_consuming():
    connection = None
    while True:
        try:
            print(" [User Listener] Connecting to RabbitMQ...", flush=True)
            connection = pika.BlockingConnection(pika.ConnectionParameters(host=RABBITMQ_HOST))
            break
        except pika.exceptions.AMQPConnectionError:
            print(" [User Listener] RabbitMQ not ready, retrying...", flush=True)
            time.sleep(5)

    channel = connection.channel()
    channel.queue_declare(queue='synchronization_queue', durable=True)
    
    channel.basic_consume(queue='synchronization_queue', on_message_callback=process_message, auto_ack=True)
    
    print(" [User Listener] CONNECTED and waiting for messages...", flush=True)
    channel.start_consuming()