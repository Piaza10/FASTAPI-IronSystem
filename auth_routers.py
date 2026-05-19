from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from database import get_db

from models import Aluno

from schemas import (
    Token,
    AtualizarToken,
    CriacaoAluno,
    RespostaAluno,
)

from security import (
    criar_acesso_token,
    criar_refresh_token,
    decodificar_token,
    senha_criptografada,
    verificar_senha,
)

from depends import pegar_usuario_atual

router = APIRouter(
    prefix="/auth",
    tags=["Autenticação"]
)


# ── Registro ───────────────────────────────────────────────────────────────

@router.post(
    "/registro",
    response_model=RespostaAluno,
    status_code=status.HTTP_201_CREATED
)
def registrar_aluno(
    payload: CriacaoAluno,
    db: Session = Depends(get_db)
):

    email_aluno = (
        db.query(Aluno)
        .filter(Aluno.email == payload.email)
        .first()
    )

    if email_aluno:
        raise HTTPException(
            status_code=400,
            detail="Email já cadastrado"
        )

    aluno_cpf = (
        db.query(Aluno)
        .filter(Aluno.cpf == payload.cpf)
        .first()
    )

    if aluno_cpf:
        raise HTTPException(
            status_code=400,
            detail="CPF já cadastrado"
        )

    novo_aluno = Aluno(
        nome=payload.nome,
        email=payload.email,
        cpf=payload.cpf,
        celular=payload.celular,
        role=payload.role,
        senha_criptografada=senha_criptografada(payload.senha),
    )

    db.add(novo_aluno)
    db.commit()
    db.refresh(novo_aluno)

    return novo_aluno


# ── Login ──────────────────────────────────────────────────────────────────

@router.post(
    "/login",
    response_model=Token
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):

    aluno = (
        db.query(Aluno)
        .filter(Aluno.email == form_data.username)
        .first()
    )

    if not aluno:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha inválidos"
        )

    senha_valida = verificar_senha(
        form_data.password,
        aluno.senha_criptografada
    )

    if not senha_valida:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha inválidos"
        )

    if not aluno.ativo:
        raise HTTPException(
            status_code=400,
            detail="Aluno inativo"
        )

    access_token = criar_acesso_token(
        id_aluno=str(aluno.id),
        role=aluno.role
    )

    refresh_token = criar_refresh_token(
        id_aluno=str(aluno.id)
    )

    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
    )


# ── Refresh Token ──────────────────────────────────────────────────────────

@router.post(
    "/refresh",
    response_model=Token
)
def atualizar_token(
    payload: AtualizarToken,
    db: Session = Depends(get_db),
):

    data = decodificar_token(payload.refresh_token)

    if not data:
        raise HTTPException(
            status_code=401,
            detail="Refresh token inválido"
        )

    if data.get("type") != "refresh":
        raise HTTPException(
            status_code=401,
            detail="Token inválido"
        )

    aluno = (
        db.query(Aluno)
        .filter(Aluno.id == int(data["sub"]))
        .first()
    )

    if not aluno:
        raise HTTPException(
            status_code=401,
            detail="Aluno não encontrado"
        )

    novo_access_token = criar_acesso_token(
        id_aluno=str(aluno.id),
        role=aluno.role
    )

    novo_refresh_token = criar_refresh_token(
        id_aluno=str(aluno.id)
    )

    return Token(
        access_token=novo_access_token,
        refresh_token=novo_refresh_token,
    )


# ── Usuário Atual ──────────────────────────────────────────────────────────

@router.get(
    "/me",
    response_model=RespostaAluno
)
def me(
    usuario_atual=Depends(pegar_usuario_atual)
):
    return usuario_atual