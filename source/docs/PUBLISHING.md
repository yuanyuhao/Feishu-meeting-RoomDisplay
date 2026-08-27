# GitHub 发布检查清单

## 1. 许可证

公开前必须明确选择许可证并添加根目录 `LICENSE`：

- MIT：简短宽松，允许商用和二次分发。
- Apache-2.0：同样宽松，并包含明确的专利授权与贡献条款。
- 不添加许可证：他人只能阅读代码，不能合法复制、修改或分发，不适合作为真正的开源项目。

许可证属于法律选择，应由项目所有者确认，不能根据代码自动决定。

## 2. 敏感数据

- 确认 `.env` 未被 Git 跟踪。
- 确认 `server/data/`、`server/dist/`、`server/build/`、`android/releases/` 均未被跟踪。
- 搜索 App ID、App Secret、管理员 PIN、设备令牌、内部 IP、会议标题和人员姓名。
- 不要上传从真实部署目录打出的 ZIP。

## 3. 发布物

- Git 仓库只保存源码、示例配置和文档。
- APK 与 Windows 后端包通过 GitHub Releases 发布。
- 公共 Windows 后端包必须使用默认构建命令，不能带 `-IncludeLocalConfig`。
- 对每个发布物提供版本号、SHA-256 和变更说明。

## 4. GitHub 设置

- 启用 Private Vulnerability Reporting 或填写私密安全邮箱。
- 启用 Dependabot 和 secret scanning。
- 保护默认分支，要求 CI 通过后才能合并。
- 在仓库描述中说明“非飞书官方产品”。
