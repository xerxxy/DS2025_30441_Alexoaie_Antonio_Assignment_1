# DS2025 Assignment 1

## Energy Management System

This project is an implementation of a distributed Energy Management System, as required for the Distributed Systems Assignment 1.

The system is built using a containerized microservice architecture, orchestrated by an API Gateway (Traefik). It allows authenticated `admin` and `client` users to manage, associate, and monitor smart energy metering devices.

## System Architecture

The solution consists of **9 running Docker containers**:

* **API Gateway (`traefik`):** The single point of entry for the system (`http://localhost`). It acts as a reverse proxy, routes all traffic to the correct service, and handles security by validating JWT tokens with a dedicated plugin.
* **Frontend (`frontend-service`):** A React application served by an Nginx container, providing the user interface for Login, Admin Dashboard, and Client Dashboard.
* **Backend Microservices (FastAPI):**
    * **`auth-service`:** The "brain" of the system. It handles user login (`/login`) and the admin-only registration (`/register`), issues JWTs, and orchestrates user creation by calling the `user-service`.
    * **`user-service`:** The CRUD microservice responsible for managing user data (UUID, username, role).
    * **`device-service`:** The CRUD microservice responsible for managing device data (UUID, name, max consumption, and assigned user UUID).
* **Databases (PostgreSQL):**
    * **`db1 (user_db)`:** The database for the `user-service`.
    * **`db2 (device_db)`:** The database for the `device-service`.
    * **`db_auth (credentials_db)`:** The database for the `auth-service` (stores hashed passwords).



### Sequence Diagram
![Sequence Diagram](./images/flow.png)
### Deployment Diagram

![Deployment Diagram](./images/image.png)

---

## Technology Stack

* **Backend:** Python 3.11, FastAPI, SQLAlchemy (with AsyncPG)
* **Frontend:** React, Nginx
* **API Gateway:** Traefik (with the `jwt-validation-middleware` plugin)
* **Database:** PostgreSQL (x3)
* **Containerization:** Docker & Docker Compose

# DS2025 Assignment 2


Group: [Your Group]

1. Project Overview
This project is an Energy Management System designed using a Microservices Architecture. It extends the previous Request-Reply architecture by introducing Event-Driven Communication using RabbitMQ.

The system allows Admins to manage users and devices, while Clients can view their energy consumption in real-time. A key feature of this assignment is the automated orchestration of device simulators: when a device is created, a corresponding simulator container is automatically spawned to generate energy data.

2. Architecture & Deployment Diagram
The system consists of the following containerized services:

Traefik: Reverse Proxy and API Gateway.

Auth Service: Handles authentication and issues JWTs.

User Service: Manages user data (synchronized via RabbitMQ).

Device Service: Manages device data and triggers events.

Monitoring Service: Consumes sensor data, manages Simulator containers (via Docker Socket), and aggregates hourly consumption.

RabbitMQ: Message broker for asynchronous communication.

PostgreSQL: Dedicated databases for each service.

(Note: Ensure the image is located at images/diagram_ass2.png in your repository)

3. Implementation Details
3.1 Technologies Used
Backend: Python (FastAPI) for User/Device/Auth services; Python (FastAPI) for Monitoring Service.

Frontend: React.js with chart.js for data visualization.

Database: PostgreSQL (One per service).

Messaging: RabbitMQ (AMQP protocol).

Infrastructure: Docker & Docker Compose.

Orchestration: Python Docker SDK (inside Monitoring Service) to spawn Simulator containers.

3.2 Asynchronous Communication (RabbitMQ)
The system uses two main queues:

synchronization_queue:

User Sync: When Auth Service registers a user -> Publishes event -> User Service consumes and saves profile.

Device Sync: When Device Service creates a device -> Publishes event -> Monitoring Service consumes and Starts Docker Container.

data_collection_queue:

Sensor Data: Simulators publish JSON readings -> Monitoring Service consumes and stores measurement.

4. Build and Execution
Prerequisites
Docker Desktop installed and running.

Ports 80, 8080, 5672, 15672 must be free.

Steps to Run
Clone the repository.

Navigate to the project root.

Build and Start the System:

Bash

docker-compose up -d --build
Note: The build process might take a few minutes the first time.

Verify Services: Run docker ps to ensure all containers are up (traefik, postgres instances, microservices, rabbitmq).

Access the Application:

Frontend: http://localhost

RabbitMQ Dashboard: http://localhost:15672 (User: guest, Pass: guest)

Traefik Dashboard: http://localhost:8080

Troubleshooting
Database Errors: If a container fails with "Database not ready", wait a moment; the health checks will auto-restart dependencies.

Volume Conflicts: If you encounter database initialization errors, clear the volumes:

Bash

docker-compose down -v
docker-compose up -d --build
5. Usage Scenarios
Scenario A: Automated Simulator Spawning
Login as Admin (create an account if needed, role: admin).

Go to the Dashboard and create a New Device.

Observe: Immediately check your terminal (docker ps). You will see a new container named ds_simulator_[uuid] running. This container sends simulated energy data to RabbitMQ.

Scenario B: Viewing Energy Charts
Login as Client (role: client).

Ensure the device created in Scenario A is assigned to this client.

On the Client Dashboard, click "Vezi Grafic" (View Chart) on the device card.

Select Today's Date.

You will see a bar chart populating with energy data.

Note: The simulator uses Time Acceleration (10 minutes of simulated time every 2 real seconds).


# DS2025 Assignment 2

## Group
[Your Group]

## Table of Contents
- [Project Overview](#project-overview)
- [Architecture](#architecture)
- [Services](#services)
- [Tech Stack](#tech-stack)
- [Diagram](#diagram)
- [Prerequisites](#prerequisites)
- [Setup & Run](#setup--run)
- [Verify](#verify)
- [Troubleshooting](#troubleshooting)
- [Usage Scenarios](#usage-scenarios)
- [Simulator Behavior](#simulator-behavior)

## Project Overview
This project implements an Energy Management System using a microservices architecture with event-driven communication (RabbitMQ). Admins manage users and devices; Clients view real-time and historical energy consumption. When a device is created, a simulator container is automatically spawned to generate sensor data.
![Deployment Diagram](./images/ass2_diagram.png)
## Architecture
Key components:
- Traefik — Reverse proxy / API gateway
- RabbitMQ — Message broker (AMQP)
- PostgreSQL — One DB per service
- Auth Service — Authentication / JWTs
- User Service — User profiles (sync via RabbitMQ)
- Device Service — Device CRUD and events
- Monitoring Service — Consumes sensor data, controls simulator containers (via Docker SDK), aggregates hourly consumption
- Simulator containers — Generate and publish sensor readings


## Services
- authentication (Auth)
- user management (User)
- device management (Device)
- monitoring / aggregations (Monitoring)
- message broker (RabbitMQ)
- persistence (Postgres instances)
- reverse proxy (Traefik)

## Tech Stack
- Backend: Python (FastAPI)
- Frontend: React.js, Chart.js
- Messaging: RabbitMQ
- DB: PostgreSQL
- Containerization: Docker, Docker Compose
- Orchestration: Python Docker SDK (Monitoring Service)

## Prerequisites
- Docker Desktop running
- Ports available: 80, 8080, 5672, 15672
- Git

## Setup & Run
1. Clone the repo:
```bash
git clone <repo-url>
cd <repo-root>
```
2. Build and start:
```bash
docker-compose up -d --build
```
Note: first build may take several minutes.

## Verify
- List containers:
```bash
docker ps
```
Expected containers: traefik, rabbitmq, postgres instances, auth/user/device/monitoring services, simulator containers when devices exist.

Dashboards:
- Frontend: http://localhost
- Traefik: http://localhost:8080
- RabbitMQ Management: http://localhost:15672 (guest/guest)

## Troubleshooting
- Database not ready: wait — containers will retry based on health checks.
- Volume / DB init errors:
```bash
docker-compose down -v
docker-compose up -d --build
```
- Port conflicts: ensure required ports are free.

## Usage Scenarios
Scenario A — Automated Simulator Spawning
1. Create/login as Admin (role: admin).
2. Create a new device from Dashboard.
3. Check `docker ps` — a container `ds_simulator_<uuid>` should appear and publish readings to RabbitMQ.

Scenario B — Viewing Energy Charts
1. Login as Client (role: client).
2. Ensure device from Scenario A is assigned to the client.
3. On the Client Dashboard click "Vezi Grafic" and select Today's Date to view a bar chart of energy data.

## Simulator Behavior
- Simulators publish JSON sensor readings to `data_collection_queue`.
- Time acceleration: 10 minutes of simulated time every 2 real seconds.

## Messaging Overview
- synchronization_queue: user/device sync events (e.g., when Auth registers a user or Device Service creates a device)
- data_collection_queue: sensor readings from simulators consumed by Monitoring Service

### Deployment Diagram




# DS2025 Assignment 3
## Communication, Monitoring & Simulation

This update introduces a real-time WebSocket communication layer, enhanced device monitoring with alert triggers, and a "time-travel" simulator for generating testing data.

![Deployment Diagram](./images/uml_diag.png)