
from api_client import send_vehicle_event

send_vehicle_event(
    track_id=25,
    vehicle_type="Car",
    color="White",
    direction="Down",
    crossing_line="Line_1",
    camera_id="camera_1"
)
