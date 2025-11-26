import docker
import os

# Configuration
IMAGE_NAME = "device-simulator:latest"
NETWORK_NAME = os.environ.get("DOCKER_NETWORK_NAME", "distributed_systems_network")
RABBITMQ_HOST = os.environ.get("RABBITMQ_HOST", "rabbitmq")

def start_simulator(device_id):
    try:
        client = docker.from_env()
        container_name = f"ds_simulator_{device_id}"
        
        print(f"[Orchestrator] Attempting to start {container_name}...")
        
        # Check if already running
        try:
            old = client.containers.get(container_name)
            if old.status == 'running':
                print(f"[Orchestrator] Simulator {container_name} is already running.")
                return
            else:
                old.remove() # Remove if stopped/exited
        except docker.errors.NotFound:
            pass # Good, it doesn't exist

        # Run new container
        client.containers.run(
            image=IMAGE_NAME,
            name=container_name,
            detach=True,
            network=NETWORK_NAME,
            environment={
                "DEVICE_ID": device_id,
                "RABBITMQ_HOST": RABBITMQ_HOST
            }
        )
        print(f"[Orchestrator] SUCCESS: Started {container_name}")

    except Exception as e:
        print(f"[Orchestrator] ERROR starting simulator: {e}")

def stop_simulator(device_id):
    try:
        client = docker.from_env()
        container_name = f"ds_simulator_{device_id}"
        
        print(f"[Orchestrator] Stopping {container_name}...")
        container = client.containers.get(container_name)
        container.stop()
        container.remove()
        print(f"[Orchestrator] SUCCESS: Stopped {container_name}")
        
    except docker.errors.NotFound:
        print(f"[Orchestrator] Simulator {container_name} not found.")
    except Exception as e:
        print(f"[Orchestrator] ERROR stopping simulator: {e}")