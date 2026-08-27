from unittest.mock import patch

from launcher import first_run_setup


def test_first_run_setup_creates_mock_config(tmp_path):
    with patch("builtins.input", side_effect=["mock", "9090", "UTC", "LocalSubnet"]), patch(
        "getpass.getpass", return_value="letters!123"
    ):
        first_run_setup(tmp_path)

    content = (tmp_path / ".env").read_text(encoding="utf-8")
    assert 'FEISHU_MODE="mock"' in content
    assert 'ADMIN_PIN="letters!123"' in content
    assert 'SERVER_PORT="9090"' in content
    assert 'APP_TIMEZONE="UTC"' in content


def test_first_run_setup_does_not_overwrite_existing_config(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("KEEP=this\n", encoding="utf-8")
    first_run_setup(tmp_path)
    assert env_file.read_text(encoding="utf-8") == "KEEP=this\n"
