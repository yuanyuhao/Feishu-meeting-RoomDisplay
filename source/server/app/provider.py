from abc import ABC, abstractmethod
from datetime import datetime, timedelta
import hashlib
import re
from zoneinfo import ZoneInfo

import httpx

from .config import Settings
from .models import Meeting, RoomInfo


class ScheduleProvider(ABC):
    @abstractmethod
    async def rooms(self) -> list[RoomInfo]: ...

    @abstractmethod
    async def room_info(self, room_id: str) -> tuple[str, int | None]: ...

    @abstractmethod
    async def meetings(self, room_id: str, day: datetime) -> list[Meeting]: ...


class MockProvider(ScheduleProvider):
    def __init__(self, timezone_name: str = "Asia/Shanghai"):
        self.timezone = ZoneInfo(timezone_name)

    async def rooms(self) -> list[RoomInfo]:
        return [
            RoomInfo(room_id="room-demo-01", name="上海 · 海棠会议室", capacity=12),
            RoomInfo(room_id="room-demo-02", name="上海 · 玉兰会议室", capacity=8),
        ]

    async def room_info(self, room_id: str) -> tuple[str, int | None]:
        return ("上海 · 海棠会议室", 12) if room_id == "room-demo-01" else (room_id, None)

    async def meetings(self, room_id: str, day: datetime) -> list[Meeting]:
        tz = self.timezone
        now = day.astimezone(tz)
        base = now.replace(minute=0, second=0, microsecond=0)
        return [
            Meeting(
                id=f"{room_id}-current",
                room_id=room_id,
                topic="产品季度规划评审",
                organizer="陈晨",
                start_at=base - timedelta(minutes=15),
                end_at=base + timedelta(minutes=45),
            ),
            Meeting(
                id=f"{room_id}-next",
                room_id=room_id,
                topic="研发周会",
                organizer="林晓",
                start_at=base + timedelta(hours=1),
                end_at=base + timedelta(hours=2),
            ),
        ]


class FeishuProvider(ScheduleProvider):
    """Live provider boundary.

    The exact calendar/resource endpoints and field permissions must be validated
    against the tenant's approved Feishu application before enabling live mode.
    """

    def __init__(self, settings: Settings):
        if not settings.feishu_app_id or not settings.feishu_app_secret:
            raise ValueError("FEISHU_APP_ID and FEISHU_APP_SECRET are required in live mode")
        self.settings = settings
        self.client = httpx.AsyncClient(base_url=settings.feishu_base_url, timeout=10)
        self._token: str | None = None
        self._token_expires_at: datetime | None = None
        self.timezone = ZoneInfo(settings.app_timezone)

    async def _tenant_token(self) -> str:
        now = datetime.now(tz=ZoneInfo("UTC"))
        if self._token and self._token_expires_at and now < self._token_expires_at:
            return self._token
        response = await self.client.post(
            "/open-apis/auth/v3/tenant_access_token/internal",
            json={"app_id": self.settings.feishu_app_id, "app_secret": self.settings.feishu_app_secret},
        )
        response.raise_for_status()
        payload = response.json()
        if payload.get("code") != 0:
            raise RuntimeError(f"Feishu authentication failed: {payload.get('msg', 'unknown error')}")
        self._token = payload["tenant_access_token"]
        self._token_expires_at = now + timedelta(seconds=max(payload.get("expire", 7200) - 300, 60))
        return self._token

    async def room_info(self, room_id: str) -> tuple[str, int | None]:
        room = await self._room(room_id)
        capacity = room.get("capacity")
        return room["name"], int(capacity) if capacity is not None else None

    async def rooms(self) -> list[RoomInfo]:
        token = await self._tenant_token()
        result: list[RoomInfo] = []
        page_token: str | None = None
        while True:
            params: dict[str, str | int] = {"page_size": 100}
            if page_token:
                params["page_token"] = page_token
            response = await self.client.get(
                "/open-apis/vc/v1/rooms",
                headers={"Authorization": f"Bearer {token}"},
                params=params,
            )
            response.raise_for_status()
            payload = response.json()
            if payload.get("code") != 0:
                raise RuntimeError(payload.get("msg", "Unable to list rooms"))
            data = payload.get("data", {})
            for room in data.get("rooms", []):
                capacity = room.get("capacity")
                result.append(
                    RoomInfo(
                        room_id=room["room_id"],
                        name=room["name"],
                        capacity=int(capacity) if capacity is not None else None,
                    )
                )
            if not data.get("has_more"):
                break
            page_token = data.get("page_token")
            if not page_token:
                break
        return sorted(result, key=lambda item: item.name)

    async def _room(self, room_id: str) -> dict:
        token = await self._tenant_token()
        response = await self.client.get(
            f"/open-apis/vc/v1/rooms/{room_id}", headers={"Authorization": f"Bearer {token}"}
        )
        response.raise_for_status()
        payload = response.json()
        if payload.get("code") != 0:
            raise RuntimeError(payload.get("msg", "Unable to read room"))
        return payload["data"]["room"]

    async def meetings(self, room_id: str, day: datetime) -> list[Meeting]:
        token = await self._tenant_token()
        room = await self._room(room_id)
        local_day = day.astimezone(self.timezone)
        start = local_day.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=1) - timedelta(seconds=1)
        response = await self.client.get(
            "/open-apis/vc/v1/resource_reservation_list",
            headers={"Authorization": f"Bearer {token}"},
            params={
                "room_ids": room_id,
                "room_level_id": room.get("room_level_id", ""),
                "start_time": int(start.timestamp()),
                "end_time": int(end.timestamp()),
                "page_size": 100,
                "need_topic": "true",
            },
        )
        response.raise_for_status()
        payload = response.json()
        if payload.get("code") != 0:
            raise RuntimeError(payload.get("msg", "Unable to read room reservations"))

        meetings: list[Meeting] = []
        for item in payload.get("data", {}).get("room_reservation_list", []):
            if item.get("reservation_status") not in (None, "", "预定成功"):
                continue
            start_at = self._parse_reservation_time(item["event_start_time"])
            end_at = self._parse_reservation_time(item["event_end_time"])
            stable_key = f"{room_id}|{start_at.isoformat()}|{end_at.isoformat()}|{item.get('reserver_user_id', '')}"
            meetings.append(
                Meeting(
                    id=hashlib.sha256(stable_key.encode()).hexdigest()[:24],
                    room_id=room_id,
                    topic=item.get("event_title") or "未命名会议",
                    organizer=item.get("reserver") or "",
                    start_at=start_at,
                    end_at=end_at,
                )
            )
        return meetings

    @staticmethod
    def _parse_reservation_time(value: str) -> datetime:
        match = re.fullmatch(r"(\d{4}\.\d{2}\.\d{2} \d{2}:\d{2}:\d{2}) \(GMT([+-]\d{2}:\d{2})\)", value)
        if not match:
            raise ValueError(f"Unsupported Feishu reservation time: {value}")
        return datetime.fromisoformat(f"{match.group(1).replace('.', '-').replace(' ', 'T')}{match.group(2)}")


def create_provider(settings: Settings) -> ScheduleProvider:
    return FeishuProvider(settings) if settings.feishu_mode.lower() == "live" else MockProvider(settings.app_timezone)
