import os
import getpass
import json
import socket
import sys
import webbrowser
from pathlib import Path
from threading import Timer
from zoneinfo import ZoneInfo

import uvicorn


def application_dir() -> Path:
    return Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent


def network_addresses(port: int) -> list[str]:
    addresses = {item[4][0] for item in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET)}
    addresses.discard("127.0.0.1")
    return [f"http://{ip}:{port}" for ip in sorted(addresses)]


def quoted(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def prompt_value(label: str, default: str) -> str:
    value = input(f"{label} [{default}]：").strip()
    return value or default


def first_run_setup(root: Path) -> None:
    env_path = root / ".env"
    if env_path.exists():
        return
    print("\n首次启动配置向导")
    print("配置只保存在当前服务器的 .env 文件中，不会发送到门牌设备。\n")
    mode = prompt_value("数据模式（live=飞书，mock=演示）", "live").lower()
    app_id = ""
    app_secret = ""
    if mode == "live":
        while not app_id:
            app_id = input("飞书自建应用 App ID：").strip()
        while not app_secret:
            app_secret = getpass.getpass("飞书自建应用 App Secret（输入时不显示）：").strip()
    admin_pin = ""
    while len(admin_pin) < 6:
        admin_pin = getpass.getpass("设置管理员 PIN，至少 6 位（输入时不显示）：")
        if len(admin_pin) < 6:
            print("管理员 PIN 至少需要 6 位。")
    while True:
        port = prompt_value("服务器端口", "8080")
        if port.isdigit() and 1 <= int(port) <= 65535:
            break
        print("端口必须是 1-65535 之间的数字。")
    while True:
        timezone_name = prompt_value("IANA 时区", "Asia/Shanghai")
        try:
            ZoneInfo(timezone_name)
            break
        except Exception:
            print("时区无效，例如中国使用 Asia/Shanghai。")
    remote_address = prompt_value("Windows 防火墙允许来源", "LocalSubnet")
    values = {
        "APP_ENV": "production",
        "APP_BASE_URL": f"http://localhost:{port}",
        "APP_TIMEZONE": timezone_name,
        "DATABASE_URL": "sqlite:///./data/meeting-room.db",
        "ADMIN_PIN": admin_pin,
        "FEISHU_MODE": mode,
        "FEISHU_APP_ID": app_id,
        "FEISHU_APP_SECRET": app_secret,
        "FEISHU_BASE_URL": "https://open.feishu.cn",
        "SERVER_HOST": "0.0.0.0",
        "SERVER_PORT": port,
        "UPLOAD_DIR": "./data/uploads",
        "FIREWALL_REMOTE_ADDRESS": remote_address,
    }
    env_path.write_text("\n".join(f"{key}={quoted(value)}" for key, value in values.items()) + "\n", encoding="utf-8")
    print("\n配置已保存。请勿把 .env 上传到 GitHub 或发送给他人。")
    print("如需让其他设备访问，请以管理员身份运行“允许局域网访问.ps1”。\n")


if __name__ == "__main__":
    root = application_dir()
    os.chdir(root)
    sys.path.insert(0, str(root))
    if getattr(sys, "frozen", False):
        first_run_setup(root)
    from app.config import get_settings

    settings = get_settings()
    print("\n会议室门牌服务器已启动")
    print("管理后台：", f"http://127.0.0.1:{settings.server_port}/admin")
    print("小面板可填写以下地址：")
    for address in network_addresses(settings.server_port):
        print("  ", address)
    print("\n请保持本窗口运行。关闭窗口将停止服务。\n")
    Timer(1.2, lambda: webbrowser.open(f"http://127.0.0.1:{settings.server_port}/admin")).start()
    uvicorn.run("app.main:app", host=settings.server_host, port=settings.server_port, log_level="info")
