# 飞书会议室门牌 / Feishu Meeting Room Display

一套可自托管的会议室电子门牌系统：后端从飞书读取会议室预约，Android 平板负责全屏展示。一个后端可连接多台平板，每台平板在首次启动时选择自己对应的会议室。

## 功能

- 展示会议室名称、容量、当前会议、下一场会议和今日日程
- 空闲中、即将开始、会议中状态自动切换
- 浏览器管理后台，可统一配置或按会议室覆盖背景、颜色和布局
- 一套 APK 支持全部会议室，管理员 PIN 在线绑定或重新绑定
- Windows 后端首次启动向导，自动显示可供平板填写的服务器地址
- 飞书 App Secret 只保存在后端，不会写入 APK

## 架构

```text
飞书开放平台  <──HTTPS──  自托管后端  <──局域网 HTTP/HTTPS──  Android 门牌
                              │
                              └── 浏览器管理后台
```

## 最快上手：Windows 后端包

1. 从 GitHub Releases 下载并解压 `MeetingRoomServer` 完整文件夹。
2. 双击 `MeetingRoomServer.exe`，根据首次启动向导填写飞书 App ID、App Secret、管理员 PIN、端口与时区。密码均为隐藏输入。
3. 以管理员身份运行包内的 `允许局域网访问.ps1`。
4. 服务器窗口会列出管理后台和局域网地址，例如 `http://192.168.1.20:8080`。
5. 在浏览器打开 `/admin`，输入管理员 PIN，确认可以读取会议室。
6. 在 Android 平板安装 APK，填写同一个服务器地址和管理员 PIN，选择会议室完成绑定。

> Windows 包中的 `.env`、`data/` 和上传图片属于部署数据。升级或迁移时应整体备份，绝不能上传到公开仓库。

## 从源码启动后端

需要 Python 3.11+。

```powershell
Copy-Item .env.example .env
cd server
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8080
```

先编辑 `.env`：演示可保持 `FEISHU_MODE=mock`；连接飞书时设置 `FEISHU_MODE=live` 并填写自己的应用凭据。完整配置见 [配置说明](docs/CONFIGURATION.md)。

也可以使用 Docker：

```powershell
Copy-Item .env.example .env
docker compose up --build -d
```

启动后：

- 管理后台：`http://127.0.0.1:8080/admin`
- 健康检查：`http://127.0.0.1:8080/health`
- API 文档：`http://127.0.0.1:8080/docs`

## 构建 Android APK

需要 JDK 17+、Android SDK 35 和 Gradle 8.9。

```powershell
Copy-Item android\local.properties.example android\local.properties
gradle -p android assembleDebug
```

在 `android/local.properties` 中可设置：

```properties
serverUrl=http://10.0.2.2:8080
applicationId=com.example.meetingroomdisplay
```

`serverUrl` 只是首次启动默认值，实体平板可直接在设备管理页修改，不需要为不同服务器重新编译 APK。`10.0.2.2` 仅用于 Android 模拟器访问宿主机。

## 设备绑定与重新绑定

首次启动会自动进入设备管理页。填写服务器地址与管理员 PIN，读取会议室后点击目标会议室即可绑定。

已绑定设备可连续点击顶部时间 7 次，或长按会议室名称，重新进入设备管理。管理员 PIN 采用密文显示且不会保存到 APK；APK 仅保存后端签发的单设备令牌。

## 飞书准备

在飞书开放平台创建企业自建应用，并授权会议室基础信息和会议室预约列表相关权限。具体步骤见 [飞书接入清单](docs/FEISHU_SETUP.md)。

## 安全

- 不要提交 `.env`、数据库、上传图片、APK、EXE 或打包 ZIP。
- 不要把飞书 App Secret 放入 Android 配置或源码。
- 公网部署必须使用 HTTPS、反向代理和访问控制；默认 HTTP 方案只适合受信任局域网。
- 公开前请阅读 [安全说明](SECURITY.md) 与 [发布检查清单](docs/PUBLISHING.md)。

## 项目结构

```text
android/        Android 横屏门牌应用
server/         FastAPI 后端、Windows 启动器与打包脚本
docs/           配置、飞书接入和发布说明
compose.yaml    Docker Compose 部署
.env.example    无敏感信息的配置模板
```

## 开源状态

项目尚未选择最终开源许可证。正式创建公开 GitHub 仓库前，请先在 [发布检查清单](docs/PUBLISHING.md) 中选择并加入许可证文件。
