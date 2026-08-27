# Contributing

Contributions are welcome after the repository license and security contact are finalized.

## Development checks

Backend:

```powershell
cd server
python -m pip install -e ".[test]"
python -m pytest
```

Android:

```powershell
gradle -p android assembleDebug
```

Never include a real `.env`, database, App Secret, administrator PIN, device token, internal meeting title, or company network address in commits, screenshots, logs, tests, or issues.
