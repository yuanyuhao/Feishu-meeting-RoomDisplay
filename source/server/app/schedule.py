from datetime import datetime, timedelta

from .models import Meeting, RoomState


def calculate_room_state(now: datetime, meetings: list[Meeting]) -> tuple[RoomState, Meeting | None, Meeting | None]:
    current = next((item for item in meetings if item.start_at <= now < item.end_at), None)
    next_meeting = next((item for item in meetings if item.start_at > now), None)
    if current:
        state = RoomState.IN_USE
    elif next_meeting and next_meeting.start_at <= now + timedelta(minutes=15):
        state = RoomState.UPCOMING
    else:
        state = RoomState.AVAILABLE
    return state, current, next_meeting
