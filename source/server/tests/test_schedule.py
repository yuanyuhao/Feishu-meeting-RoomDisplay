from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.models import Meeting, RoomState
from app.schedule import calculate_room_state


def meeting(start: datetime, end: datetime) -> Meeting:
    return Meeting(
        id="meeting",
        room_id="room",
        topic="topic",
        organizer="organizer",
        start_at=start,
        end_at=end,
    )


def test_room_states():
    now = datetime.now(tz=ZoneInfo("Asia/Shanghai"))
    assert calculate_room_state(now, [])[0] == RoomState.AVAILABLE
    assert calculate_room_state(now, [meeting(now + timedelta(minutes=10), now + timedelta(hours=1))])[0] == RoomState.UPCOMING
    assert calculate_room_state(now, [meeting(now - timedelta(minutes=10), now + timedelta(minutes=10))])[0] == RoomState.IN_USE
