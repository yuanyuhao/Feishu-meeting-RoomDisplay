# 配置说明

后端只从部署目录的 `.env` 读取环境配置。复制 `.env.example` 后填写自己的值，不要提交 `.env`。

| 配置项 | 默认值 | 说明 |
| --- | --- | --- |
| `APP_ENV` | `production` | 运行环境标识 |
| `APP_BASE_URL` | `http://localhost:8080` | 对外基础地址，预留给反向代理部署 |
| `APP_TIMEZONE` | `Asia/Shanghai` | IANA 时区，例如 `Europe/London` |
| `DATABASE_URL` | `sqlite:///./data/meeting-room.db` | SQLite 数据库位置 |
| `ADMIN_PIN` | 无安全默认值 | 设备绑定和管理后台使用，建议使用强密码 |
| `FEISHU_MODE` | `mock` | `mock` 为演示数据，`live` 为真实飞书数据 |
| `FEISHU_APP_ID` | 空 | 飞书企业自建应用 App ID |
| `FEISHU_APP_SECRET` | 空 | 飞书企业自建应用 App Secret，仅放在后端 |
| `FEISHU_BASE_URL` | `https://open.feishu.cn` | 飞书开放平台地址 |
| `SERVER_HOST` | `0.0.0.0` | 监听地址；局域网使用保持默认 |
| `SERVER_PORT` | `8080` | 后端监听端口，也是平板地址中的端口 |
| `UPLOAD_DIR` | `./data/uploads` | 背景图片保存目录 |
| `FIREWALL_REMOTE_ADDRESS` | `LocalSubnet` | Windows 防火墙允许来源；也可使用 CIDR 网段 |

## APK 配置

APK 不包含飞书凭据。首次启动时只需要填写后端地址，例如 `http://192.168.1.20:8080`。服务器和平板必须网络互通。服务器地址发生变化时，可连续点击时间 7 次进入设备管理重新填写。

构建时的 `android/local.properties` 支持：

| 配置项 | 说明 |
| --- | --- |
| `sdk.dir` | 本机 Android SDK 路径 |
| `serverUrl` | APK 首次启动默认服务器地址 |
| `applicationId` | 自定义 Android 应用 ID；已部署后不要随意修改 |
