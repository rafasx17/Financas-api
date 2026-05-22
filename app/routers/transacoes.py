from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, datetime, time

from app.database import get_db
from app import models
from app.schemas import TipoTransacao, TransacaoCreate, TransacaoResponse
from app.auth import get_usuario_atual

router = APIRouter(prefix="/transacoes", tags=["Transações"])


@router.post("", response_model=TransacaoResponse, status_code=201)
def criar_transacao(
    transacao: TransacaoCreate,
    db: Session = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    nova = models.Transacao(**transacao.model_dump(), usuario_id=usuario.id)
    db.add(nova)
    db.commit()
    db.refresh(nova)
    return nova


@router.post("/bulk", status_code=201)
def importar_transacoes(
    transacoes: List[TransacaoCreate],
    db: Session = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    if not transacoes:
        raise HTTPException(status_code=400, detail="Lista vazia")
    if len(transacoes) > 500:
        raise HTTPException(status_code=400, detail="Máximo de 500 transações por importação")
    db.add_all([models.Transacao(**t.model_dump(), usuario_id=usuario.id) for t in transacoes])
    db.commit()
    return {"importadas": len(transacoes)}


@router.get("", response_model=List[TransacaoResponse])
def listar_transacoes(
    skip: int = 0,
    limit: int = 10,
    tipo: Optional[TipoTransacao] = None,
    db: Session = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    q = db.query(models.Transacao).filter(models.Transacao.usuario_id == usuario.id)
    if tipo:
        q = q.filter(models.Transacao.tipo == tipo)
    return q.order_by(models.Transacao.criado_em.desc()).offset(skip).limit(limit).all()


@router.get("/count")
def contar_transacoes(
    tipo: Optional[TipoTransacao] = None,
    db: Session = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    q = db.query(func.count(models.Transacao.id)).filter(models.Transacao.usuario_id == usuario.id)
    if tipo:
        q = q.filter(models.Transacao.tipo == tipo)
    return {"total": q.scalar()}


@router.get("/periodo", response_model=List[TransacaoResponse])
def filtrar_por_periodo(
    inicio: date,
    fim: date,
    db: Session = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    data_inicio = datetime.combine(inicio, time.min)
    data_fim = datetime.combine(fim, time.max)
    return (
        db.query(models.Transacao)
        .filter(
            models.Transacao.usuario_id == usuario.id,
            models.Transacao.criado_em >= data_inicio,
            models.Transacao.criado_em <= data_fim,
        )
        .order_by(models.Transacao.criado_em.desc())
        .all()
    )


@router.get("/{id}", response_model=TransacaoResponse)
def buscar_transacao(
    id: int,
    db: Session = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    tx = db.query(models.Transacao).filter(
        models.Transacao.id == id,
        models.Transacao.usuario_id == usuario.id,
    ).first()
    if not tx:
        raise HTTPException(status_code=404, detail="Transação não encontrada")
    return tx


@router.put("/{id}", response_model=TransacaoResponse)
def atualizar_transacao(
    id: int,
    transacao: TransacaoCreate,
    db: Session = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    tx = db.query(models.Transacao).filter(
        models.Transacao.id == id,
        models.Transacao.usuario_id == usuario.id,
    ).first()
    if not tx:
        raise HTTPException(status_code=404, detail="Transação não encontrada")
    for key, value in transacao.model_dump().items():
        setattr(tx, key, value)
    db.commit()
    db.refresh(tx)
    return tx


@router.delete("/{id}", status_code=204)
def deletar_transacao(
    id: int,
    db: Session = Depends(get_db),
    usuario: models.Usuario = Depends(get_usuario_atual),
):
    tx = db.query(models.Transacao).filter(
        models.Transacao.id == id,
        models.Transacao.usuario_id == usuario.id,
    ).first()
    if not tx:
        raise HTTPException(status_code=404, detail="Transação não encontrada")
    db.delete(tx)
    db.commit()
