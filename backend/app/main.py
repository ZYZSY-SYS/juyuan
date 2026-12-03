from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api import accounts, auth, breakdown, business, chat, client, companies, contract_center, customers, insight, matching, posts, profile, publish, quotes, security, workspace
from .core.config import settings

import pathlib

_STATIC_DIR = pathlib.Path(__file__).resolve().parents[1] / "static"

app = FastAPI(title="客户赋能平台", version="0.1.0",
              description="项目一 · FastAPI 后端（最小可跑版）")

app.add_middleware(CORSMiddleware, allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

app.include_router(auth.router)
app.include_router(customers.router)
app.include_router(matching.router)
app.include_router(companies.router)
app.include_router(business.router)
app.include_router(insight.router)
app.include_router(breakdown.router)
app.include_router(posts.router)
app.include_router(accounts.router)
app.include_router(profile.router)
app.include_router(quotes.router)
app.include_router(chat.router)
app.include_router(publish.router)
app.include_router(security.router)
app.include_router(workspace.router)
app.include_router(contract_center.router)
app.include_router(client.router)


@app.get("/api/health", tags=["system"])
def health():
    return {"status": "ok", "app": settings.APP_NAME}
from pathlib import Path
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

_STATIC = Path(__file__).resolve().parents[1] / "static"


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(_STATIC / "portal.html", headers={"Cache-Control": "no-store, must-revalidate"})
@app.get("/matching", include_in_schema=False)
def matching_page():
    return FileResponse(_STATIC / "matching.html", headers={"Cache-Control": "no-store"})
@app.get("/app", include_in_schema=False)
def workspace():
    return FileResponse(_STATIC / "app.html", headers={"Cache-Control": "no-store, must-revalidate"})
@app.get("/wall", include_in_schema=False)
def demand_wall():
    return FileResponse(_STATIC / "wall.html", headers={"Cache-Control": "no-store, must-revalidate"})
@app.get("/client", include_in_schema=False)
def client_portal():
    return FileResponse(_STATIC / "client.html", headers={"Cache-Control": "no-store, must-revalidate"})

# 静态资源（图标等）
app.mount("/assets", StaticFiles(directory=str(_STATIC_DIR)), name="assets")


@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return FileResponse(_STATIC_DIR / "favicon-32.png", media_type="image/png")