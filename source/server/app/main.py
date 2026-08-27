from contextlib import asynccontextmanager
from datetime import datetime
import hmac
import socket
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from .config import Settings, get_settings
from .devices import DeviceRepository
from .display_config import DisplayConfigRepository, GLOBAL_SCOPE
from .models import DisplayConfig, EnrollmentRequest, EnrollmentResult, RoomInfo, RoomSchedule
from .provider import ScheduleProvider, create_provider
from .schedule import calculate_room_state


settings = get_settings()
app_timezone = ZoneInfo(settings.app_timezone)
provider: ScheduleProvider = create_provider(settings)
devices = DeviceRepository(settings.database_url)
display_configs = DisplayConfigRepository(settings.database_url)
upload_dir = Path(settings.upload_dir).resolve()
upload_dir.mkdir(parents=True, exist_ok=True)


@asynccontextmanager
async def lifespan(_: FastAPI):
    devices.initialize()
    display_configs.initialize()
    yield


app = FastAPI(title="Meeting Room Display API", version="0.5.0", lifespan=lifespan)
app.mount("/uploads", StaticFiles(directory=upload_dir), name="uploads")


def resource_path(name: str) -> Path:
    root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return root / "app" / "static" / name if (root / "app").exists() else root / "static" / name


def local_addresses() -> list[str]:
    addresses: set[str] = {"127.0.0.1"}
    try:
        for item in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            addresses.add(item[4][0])
    except OSError:
        pass
    return sorted(addresses, key=lambda value: value.startswith("127."))


def authenticated_room(
    room_id: str,
    x_device_token: str = Header(default=""),
) -> str:
    if not devices.verify(room_id, x_device_token):
        raise HTTPException(status_code=401, detail="Invalid device credentials")
    return room_id


def verify_admin_pin(x_admin_pin: str = Header(default="")) -> None:
    if not hmac.compare_digest(settings.admin_pin, x_admin_pin):
        raise HTTPException(status_code=401, detail="Invalid administrator PIN")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "mode": settings.feishu_mode}


@app.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    return RedirectResponse("/admin")


@app.get("/admin", include_in_schema=False)
async def admin_page() -> FileResponse:
    return FileResponse(resource_path("admin.html"))


@app.get("/api/v1/server-info")
async def server_info() -> dict:
    return {
        "host": settings.server_host,
        "port": settings.server_port,
        "addresses": [f"http://{ip}:{settings.server_port}" for ip in local_addresses()],
        "admin_url": f"http://127.0.0.1:{settings.server_port}/admin",
        "timezone": settings.app_timezone,
    }


@app.get("/api/v1/admin/rooms", response_model=list[RoomInfo], dependencies=[Depends(verify_admin_pin)])
async def list_rooms() -> list[RoomInfo]:
    return await provider.rooms()


@app.get("/api/v1/admin/display-config/{scope}", dependencies=[Depends(verify_admin_pin)])
async def read_display_config(scope: str) -> dict:
    return {"config": display_configs.get(scope), "has_override": display_configs.has_override(scope)}


@app.put("/api/v1/admin/display-config/{scope}", response_model=DisplayConfig, dependencies=[Depends(verify_admin_pin)])
async def save_display_config(scope: str, config: DisplayConfig) -> DisplayConfig:
    return display_configs.save(scope, config)


@app.delete("/api/v1/admin/display-config/{scope}", dependencies=[Depends(verify_admin_pin)])
async def delete_display_config(scope: str) -> dict[str, bool]:
    try:
        display_configs.remove_override(scope)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    return {"ok": True}


@app.post("/api/v1/admin/display-config/{scope}/background", dependencies=[Depends(verify_admin_pin)])
async def upload_background(scope: str, image: UploadFile = File(...)) -> DisplayConfig:
    allowed = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
    suffix = allowed.get(image.content_type or "")
    if suffix is None:
        raise HTTPException(status_code=400, detail="Only JPG, PNG and WebP images are supported")
    content = await image.read(10 * 1024 * 1024 + 1)
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Image must be smaller than 10 MB")
    filename = f"{uuid_safe(scope)}-{datetime.now().strftime('%Y%m%d%H%M%S')}{suffix}"
    (upload_dir / filename).write_bytes(content)
    current = display_configs.get(scope)
    return display_configs.save(scope, current.model_copy(update={"background_image_url": f"/uploads/{filename}"}))


def uuid_safe(value: str) -> str:
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in value)[:80] or GLOBAL_SCOPE


@app.post("/api/v1/admin/devices/enroll", response_model=EnrollmentResult, dependencies=[Depends(verify_admin_pin)])
async def enroll_device(request: EnrollmentRequest) -> EnrollmentResult:
    rooms = await provider.rooms()
    room = next((item for item in rooms if item.room_id == request.room_id), None)
    if room is None:
        raise HTTPException(status_code=404, detail="Meeting room not found")
    token = devices.enroll(request.device_id, request.device_name, request.room_id)
    return EnrollmentResult(device_token=token, room=room)


@app.get("/api/v1/rooms/{room_id}/schedule", response_model=RoomSchedule)
async def schedule(room_id: str = Depends(authenticated_room)) -> RoomSchedule:
    now = datetime.now(tz=app_timezone)
    meetings = sorted(await provider.meetings(room_id, now), key=lambda item: item.start_at)
    state, current, next_meeting = calculate_room_state(now, meetings)
    room_name, room_capacity = await provider.room_info(room_id)
    return RoomSchedule(
        room_id=room_id,
        room_name=room_name,
        room_capacity=room_capacity,
        state=state,
        now=now,
        current=current,
        next=next_meeting,
        meetings=meetings,
        display_config=display_configs.get(room_id),
    )
