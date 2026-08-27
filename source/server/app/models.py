from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field, field_validator


class RoomState(StrEnum):
    AVAILABLE = "available"
    UPCOMING = "upcoming"
    IN_USE = "in_use"


class Meeting(BaseModel):
    id: str
    room_id: str
    topic: str
    organizer: str
    start_at: datetime
    end_at: datetime


class RoomInfo(BaseModel):
    room_id: str
    name: str
    capacity: int | None = None


class DisplayConfig(BaseModel):
    background_color: str = "#0D1117"
    panel_color: str = "#161B22"
    text_color: str = "#FFFFFF"
    secondary_text_color: str = "#9BA7B4"
    theme_color: str = "#4C8DFF"
    available_status_color: str = "#27AE60"
    in_use_status_color: str = "#E74C3C"
    upcoming_status_color: str = "#F2C94C"
    background_image_url: str | None = None
    background_overlay: float = Field(default=0.35, ge=0, le=0.9)
    agenda_side: str = "right"
    agenda_width_percent: int = Field(default=38, ge=25, le=50)
    main_vertical_alignment: str = "space_between"
    content_padding: int = Field(default=28, ge=12, le=64)
    version: str = "default"

    @field_validator(
        "background_color", "panel_color", "text_color", "secondary_text_color", "theme_color",
        "available_status_color", "in_use_status_color", "upcoming_status_color",
    )
    @classmethod
    def validate_color(cls, value: str) -> str:
        value = value.upper()
        if len(value) != 7 or not value.startswith("#") or any(c not in "0123456789ABCDEF" for c in value[1:]):
            raise ValueError("Color must use #RRGGBB format")
        return value

    @field_validator("agenda_side")
    @classmethod
    def validate_agenda_side(cls, value: str) -> str:
        if value not in {"left", "right"}:
            raise ValueError("agenda_side must be left or right")
        return value

    @field_validator("main_vertical_alignment")
    @classmethod
    def validate_main_alignment(cls, value: str) -> str:
        if value not in {"top", "center", "space_between"}:
            raise ValueError("Unsupported main_vertical_alignment")
        return value


class RoomSchedule(BaseModel):
    room_id: str
    room_name: str
    room_capacity: int | None = None
    state: RoomState
    now: datetime
    current: Meeting | None
    next: Meeting | None
    meetings: list[Meeting]
    display_config: DisplayConfig = DisplayConfig()


class EnrollmentRequest(BaseModel):
    device_id: str
    device_name: str
    room_id: str


class EnrollmentResult(BaseModel):
    device_token: str
    room: RoomInfo
