from typing import Dict, List, Optional, Any
from enum import Enum

class UserRole(str, Enum):
    ADMIN = "Administrator"
    CLIENT = "Client"

MOCK_USERS_DB: Dict[int, Dict[str, Any]] = {
    1: {"id": 1, "username": "admin_user", "role": UserRole.ADMIN},
    2: {"id": 2, "username": "client_user", "role": UserRole.CLIENT},
}
USER_ID_COUNTER = 3

MOCK_DEVICES_DB: Dict[int, Dict[str, Any]] = {
    101: {"id": 101, "name": "SmartMeter_A", "max_consumption": 1000.0, "user_id": 1},
    102: {"id": 102, "name": "SmartMeter_B", "max_consumption": 500.0, "user_id": 2},
    103: {"id": 103, "name": "SmartMeter_C", "max_consumption": 750.0, "user_id": None},
}
DEVICE_ID_COUNTER = 104

def get_users() -> List[Dict[str, Any]]:
    return list(MOCK_USERS_DB.values())

def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    return MOCK_USERS_DB.get(user_id)

def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
    for user in MOCK_USERS_DB.values():
        if user["username"] == username:
            return user
    return None

def create_user(user_data: Dict[str, Any]) -> Dict[str, Any]:
    global USER_ID_COUNTER
    new_user = user_data.copy()
    new_user["id"] = USER_ID_COUNTER
    MOCK_USERS_DB[USER_ID_COUNTER] = new_user
    USER_ID_COUNTER += 1
    return new_user

def update_user(user_id: int, update_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    user = MOCK_USERS_DB.get(user_id)
    if user:
        user.update(update_data)
        return user
    return None

def delete_user(user_id: int) -> bool:
    if user_id in MOCK_USERS_DB:
        del MOCK_USERS_DB[user_id]
        return True
    return False

def get_devices() -> List[Dict[str, Any]]:
    return list(MOCK_DEVICES_DB.values())

def get_device_by_id(device_id: int) -> Optional[Dict[str, Any]]:
    return MOCK_DEVICES_DB.get(device_id)

def create_device(device_data: Dict[str, Any]) -> Dict[str, Any]:
    global DEVICE_ID_COUNTER
    new_device = device_data.copy()
    new_device["id"] = DEVICE_ID_COUNTER
    MOCK_DEVICES_DB[DEVICE_ID_COUNTER] = new_device
    DEVICE_ID_COUNTER += 1
    return new_device

def update_device(device_id: int, update_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    device = MOCK_DEVICES_DB.get(device_id)
    if device:
        device.update(update_data)
        return device
    return None

def delete_device(device_id: int) -> bool:
    if device_id in MOCK_DEVICES_DB:
        del MOCK_DEVICES_DB[device_id]
        return True
    return False

def get_devices_by_user(user_id: int) -> List[Dict[str, Any]]:
    return [
        device for device in MOCK_DEVICES_DB.values()
        if device.get('user_id') == user_id
    ]