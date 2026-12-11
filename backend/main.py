import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
from typing import Optional
import psycopg2

app = FastAPI(title="Vehicle Analytics API")


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://traffic-vision-ai-gpum.vercel.app",
        "https://trafficvision-ai-tawny.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



# Database connection
def get_connection():
    database_url = os.getenv("DATABASE_URL")

    if database_url:
        return psycopg2.connect(database_url)

    return psycopg2.connect(
        host="localhost",
        database="vehicle_analytics",
        user="vehicle_user",
        password="vehicle_pass",
        port=5432
    )


# Incoming vehicle event format
class VehicleEvent(BaseModel):
    vehicle_id: int
    vehicle_type: str
    color: Optional[str] = None
    direction: Optional[str] = None
    crossing_line: Optional[str] = None
    event_timestamp: datetime
    camera_id: str = "camera_1"


# Home endpoint
@app.get("/")
def home():
    return {"message": "Vehicle Analytics API is running!"}


# Save vehicle event
@app.post("/events")
def add_event(event: VehicleEvent):

    connection = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO vehicle_events (
                track_id,
                vehicle_id,
                vehicle_type,
                vehicle_color,
                color,
                direction,
                crossing_line,
                crossed_at,
                event_timestamp,
                camera_id
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id;
            """,
            (
                event.vehicle_id,
                event.vehicle_id,
                event.vehicle_type,
                event.color,
                event.color,
                event.direction,
                event.crossing_line,
                event.event_timestamp,
                event.event_timestamp,
                event.camera_id
            )
        )

        event_id = cursor.fetchone()[0]
        connection.commit()
        cursor.close()

        return {
            "message": "Vehicle event saved successfully",
            "event_id": event_id
        }

    except Exception as error:
        if connection:
            connection.rollback()
        raise HTTPException(status_code=500, detail=str(error))

    finally:
        if connection:
            connection.close()


# Retrieve recent vehicle events
@app.get("/events/recent")
def recent_events():

    connection = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                id,
                vehicle_id,
                vehicle_type,
                color,
                direction,
                crossing_line,
                event_timestamp,
                camera_id
            FROM vehicle_events
            ORDER BY COALESCE(event_timestamp, crossed_at) DESC
            LIMIT 100;
            """
        )

        rows = cursor.fetchall()
        cursor.close()

        return [
            {
                "id": row[0],
                "vehicle_id": row[1],
                "vehicle_type": row[2],
                "color": row[3],
                "direction": row[4],
                "crossing_line": row[5],
                "event_timestamp": row[6].isoformat() if row[6] else None,
                "camera_id": row[7]
            }
            for row in rows
        ]

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))

    finally:
        if connection:
            connection.close()


# Vehicle analytics metrics
@app.get("/metrics")
def get_metrics():

    connection = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                COUNT(*),
                COUNT(*) FILTER (WHERE vehicle_type = 'Car'),
                COUNT(*) FILTER (WHERE vehicle_type = 'Motorcycle'),
                COUNT(*) FILTER (WHERE vehicle_type = 'Bus'),
                COUNT(*) FILTER (WHERE vehicle_type = 'Truck')
            FROM vehicle_events;
            """
        )

        row = cursor.fetchone()
        cursor.close()

        return {
            "total_vehicles": row[0],
            "cars": row[1],
            "motorcycles": row[2],
            "buses": row[3],
            "trucks": row[4]
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))

    finally:
        if connection:
            connection.close()
