# DS2025_Group_LastName_FirstName_Assignment_1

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
