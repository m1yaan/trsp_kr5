Петров М. В. контрольная работа №5

## Запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
pytest
docker compose up --build
```

Заголовки: `X-User-Id`, `X-User-Role` (для админа — `admin`).
