from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import datetime
import threading

from database import get_db, Base, engine
from models import Measurement, MonitoredDevice, User
from listener import start_consuming

Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.on_event("startup")
def startup_event():
    t = threading.Thread(target=start_consuming, daemon=True)
    t.start()
    print(" [Main] Background listener thread started.")

@app.get("/")
def health_check():
    return {"status": "Monitoring Service is running"}


@app.get("/consumption/{device_id}/{date}")
def get_hourly_consumption(device_id: str, date: str, db: Session = Depends(get_db)):
    print(f"Received request for {device_id} on {date}") # Debug log

    try:
        target_date = datetime.datetime.strptime(date, "%Y-%m-%d").date()
        
        start_dt = datetime.datetime.combine(target_date, datetime.time.min)
        start_ts = int(start_dt.timestamp())
        end_dt = datetime.datetime.combine(target_date, datetime.time.max)
        end_ts = int(end_dt.timestamp())
        
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    measurements = db.query(Measurement).filter(
        Measurement.device_id == device_id,
        Measurement.timestamp >= start_ts,
        Measurement.timestamp <= end_ts
    ).all()

    hourly_consumption = {hour: 0.0 for hour in range(24)}

    for m in measurements:
        dt_object = datetime.datetime.fromtimestamp(m.timestamp)
        hour = dt_object.hour
        
        hourly_consumption[hour] += m.measurement_value

    result = []
    for hour in range(24):
        result.append({
            "hour": hour,
            "total_consumption": round(hourly_consumption[hour], 3)
        })

    return result