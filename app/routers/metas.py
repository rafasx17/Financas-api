from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, date
from typing import List

from app.database import get_db
from app import models
from app.schemas import MetaCreate, MetaResponse
from app.auth import get_usuario_atual

router = APIRouter(prefix="/metas", tags=["Metas"])


@router.get("", response_model=List[MetaResponse])
def listar_metas(
    db: Session = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    return db.query(models.Meta).filter(models.Meta.usuario_id == usuario.id).all()


@router.post("", response_model=MetaResponse, status_code=201)
def criar_meta(
    meta: MetaCreate,
    db: Session = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    if db.query(models.Meta).filter(
        models.Meta.usuario_id == usuario.id,
        models.Meta.categoria == meta.categoria,
    ).first():
        raise HTTPException(status_code=400, detail="Já existe uma meta para esta categoria")
    nova = models.Meta(**meta.model_dump(), usuario_id=usuario.id)
    db.add(nova)
    db.commit()
    db.refresh(nova)
    return nova


@router.put("/{id}", response_model=MetaResponse)
def atualizar_meta(
    id: int,
    meta: MetaCreate,
    db: Session = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    m = db.query(models.Meta).filter(
        models.Meta.id == id, models.Meta.usuario_id == usuario.id
    ).first()
    if not m:
        raise HTTPException(status_code=404, detail="Meta não encontrada")
    if db.query(models.Meta).filter(
        models.Meta.usuario_id == usuario.id,
        models.Meta.categoria == meta.categoria,
        models.Meta.id != id,
    ).first():
        raise HTTPException(status_code=400, detail="Já existe uma meta para esta categoria")
    for k, v in meta.model_dump().items():
        setattr(m, k, v)
    db.commit()
    db.refresh(m)
    return m


@router.delete("/{id}", status_code=204)
def deletar_meta(
    id: int,
    db: Session = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    m = db.query(models.Meta).filter(
        models.Meta.id == id, models.Meta.usuario_id == usuario.id
    ).first()
    if not m:
        raise HTTPException(status_code=404, detail="Meta não encontrada")
    db.delete(m)
    db.commit()


@router.get("/progresso")
def progresso_metas(
    db: Session = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    hoje = date.today()
    inicio_mes = datetime(hoje.year, hoje.month, 1)
    fim_mes = datetime(hoje.year + 1, 1, 1) if hoje.month == 12 else datetime(hoje.year, hoje.month + 1, 1)

    metas = db.query(models.Meta).filter(models.Meta.usuario_id == usuario.id).all()

    gastos: dict = {}
    for t in db.query(models.Transacao).filter(
        models.Transacao.usuario_id == usuario.id,
        models.Transacao.tipo == "despesa",
        models.Transacao.criado_em >= inicio_mes,
        models.Transacao.criado_em < fim_mes,
    ).all():
        chave = t.categoria or "Sem categoria"
        gastos[chave] = gastos.get(chave, 0) + t.valor

    resultado = []
    for meta in metas:
        gasto = gastos.get(meta.categoria, 0.0)
        percentual = round(gasto / meta.valor_limite * 100, 1) if meta.valor_limite > 0 else 0
        resultado.append({
            "id": meta.id,
            "categoria": meta.categoria,
            "valor_limite": meta.valor_limite,
            "gasto_mes": round(gasto, 2),
            "percentual": percentual,
            "restante": round(meta.valor_limite - gasto, 2),
        })

    return sorted(resultado, key=lambda x: x["percentual"], reverse=True)
