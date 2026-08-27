from app.display_config import DisplayConfigRepository
from app.models import DisplayConfig


def test_global_and_room_override(tmp_path):
    repository = DisplayConfigRepository(f"sqlite:///{tmp_path / 'config.db'}")
    repository.initialize()

    global_config = repository.save("global", DisplayConfig(theme_color="#112233"))
    assert repository.get("room-1").theme_color == "#112233"
    assert not repository.has_override("room-1")

    room_config = repository.save("room-1", global_config.model_copy(update={"agenda_side": "left"}))
    assert repository.get("room-1").agenda_side == "left"
    assert repository.has_override("room-1")

    repository.remove_override("room-1")
    assert repository.get("room-1").theme_color == "#112233"
    assert room_config.version != global_config.version
