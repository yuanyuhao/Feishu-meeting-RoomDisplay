from app.devices import DeviceRepository


def test_enrollment_is_room_scoped_and_rotates_token(tmp_path):
    repository = DeviceRepository(f"sqlite:///{tmp_path / 'devices.db'}")
    repository.initialize()
    first = repository.enroll("device-1", "Tablet", "room-a")
    assert repository.verify("room-a", first)
    assert not repository.verify("room-b", first)

    second = repository.enroll("device-1", "Tablet", "room-b")
    assert not repository.verify("room-a", first)
    assert repository.verify("room-b", second)
