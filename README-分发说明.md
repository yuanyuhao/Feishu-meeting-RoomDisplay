# 飞书会议室门牌系统：分发包

这个文件夹是独立的公开分发版本，不包含原项目的真实飞书密钥、管理员密码、会议室绑定、数据库或上传文件。

## 文件夹说明

- `packages/server-windows/`：Windows 后端程序。双击 `MeetingRoomServer.exe`，首次启动会引导配置飞书应用、管理员密码、端口和时区。
- `packages/android/MeetingRoomDisplay-v0.5.6.apk`：安装到会议室平板或安卓手机的应用。服务器离线时可在页面上直接重新配置连接地址。
- `source/`：适合上传到 GitHub 的完整通用源码和开发文档。

## 快速使用

1. 将 `packages/server-windows` 整个文件夹复制到后端服务器。
2. 双击其中的 `MeetingRoomServer.exe`，按首次启动向导完成配置。
3. 记下程序显示的局域网地址，例如 `http://192.168.1.10:8080`。
4. 在安卓设备上安装 APK。
5. 首次打开 APK，填写后端地址和管理员密码，然后选择需要绑定的会议室。

后端电脑与安卓面板需要能够通过局域网互相访问。请勿只填写 `127.0.0.1` 或 `localhost`，因为它们在安卓设备上代表安卓设备自身。

## GitHub 发布

将 `source` 文件夹作为 GitHub 仓库内容。发布前请先选择并添加 MIT 或 Apache-2.0 开源许可证。Windows 后端和 APK 建议作为 GitHub Release 附件发布，不要直接提交进源码仓库。
