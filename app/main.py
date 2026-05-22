from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from app.database import engine, Base
from app.routers import auth, transacoes, resumos, metas
import os

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Finanças API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(transacoes.router)
app.include_router(resumos.router)
app.include_router(metas.router)

@app.get("/dashboard")
def dashboard():
    path = os.path.join(os.path.dirname(__file__), "..", "dashboard.html")
    return FileResponse(os.path.abspath(path))

@app.get("/")
def inicio():
    return {"mensagem": "API de Finanças funcionando!"}