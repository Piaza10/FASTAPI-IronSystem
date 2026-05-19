from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field, field_validator

from models import AlunoStatus, PagamentoStatus, TiposPlanos, TipoUsuario
     
    

# ── Auth ───────────────────────────────────────────────────────────────────

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class AtualizarToken(BaseModel):
    refresh_token: str


# ── Aluno ──────────────────────────────────────────────────────────────────

class CriacaoAluno(BaseModel):
    nome: str
    email: EmailStr
    cpf: str
    telefone: Optional[str] = None
    senha: str
    role: TipoUsuario = TipoUsuario.ALUNO

    @field_validator("cpf")
    @classmethod
    def validar_cpf(cls, v):
        digitos = "".join(filter(str.isdigit, v))

        if len(digitos) != 11:
            raise ValueError("O CPF precisa ter 11 dígitos")

        return v


class AtualizarAluno(BaseModel):
    nome: Optional[str] = None
    telefone: Optional[str] = None
    ativo: Optional[bool] = None


class RespostaAluno(BaseModel):
    id: int
    nome: str
    email: str
    cpf: str
    telefone: Optional[str]
    role: TipoUsuario
    ativo: bool
    criado_em: datetime

    model_config = {"from_attributes": True}


# ── Plano ──────────────────────────────────────────────────────────────────

class CriacaoPlano(BaseModel):
    nome: str
    descricao: Optional[str] = None
    preco: float
    intervalo: TiposPlanos


class RespostaPlano(BaseModel):
    id: int
    nome: str
    descricao: Optional[str]
    preco: float
    intervalo: TiposPlanos
    ativo: bool

    model_config = {"from_attributes": True}


# ── Assinatura ─────────────────────────────────────────────────────────────

class CriacaoAssinatura(BaseModel):
    aluno_id: int
    plano_id: int
    data_inicio: date


class RespostaAssinatura(BaseModel):
    id: int
    aluno_id: int
    plano_id: int
    status: AlunoStatus
    data_inicio: date
    data_fim: date

    model_config = {"from_attributes": True}


# ── Pagamento ──────────────────────────────────────────────────────────────

class RespostaPagamento(BaseModel):
    id: int
    assinatura_id: int
    valor: float
    status: PagamentoStatus
    vencimento: date
    pago_em: Optional[datetime]

    model_config = {"from_attributes": True}


# ── Exercício ──────────────────────────────────────────────────────────────

class CriacaoExercicio(BaseModel):
    nome: str
    grupo_muscular: Optional[str] = None
    descricao: Optional[str] = None
    video_url: Optional[str] = None


class RespostaExercicio(BaseModel):
    id: int
    nome: str
    grupo_muscular: Optional[str]
    descricao: Optional[str]

    model_config = {"from_attributes": True}


# ── Treino ─────────────────────────────────────────────────────────────────

class CriacaoTreinoExercicio(BaseModel):
    exercicio_id: int
    series: int
    repeticoes: int
    peso_kg: Optional[float] = None
    descanso_segundos: int = 60
    ordem: int = 0


class CriacaoTreino(BaseModel):
    aluno_id: int
    nome: str
    observacoes: Optional[str] = None

    exercicios: List[CriacaoTreinoExercicio] = Field(
        default_factory=list
    )


class RespostaTreinoExercicio(BaseModel):
    id: int
    exercicio_id: int
    series: int
    repeticoes: int
    peso_kg: Optional[float]
    descanso_segundos: int
    ordem: int

    model_config = {"from_attributes": True}


class RespostaTreino(BaseModel):
    id: int
    aluno_id: int
    nome: str
    observacoes: Optional[str]

    exercicios: List[RespostaTreinoExercicio]

    criado_em: datetime

    model_config = {"from_attributes": True}


# ── Aula ───────────────────────────────────────────────────────────────────

class CriacaoAula(BaseModel):
    nome: str
    instrutor_id: int
    capacidade_maxima: int
    agendada_para: datetime
    duracao_minutos: int = 60


class RespostaAula(BaseModel):
    id: int
    nome: str
    instrutor_id: int
    capacidade_maxima: int
    agendada_para: datetime
    duracao_minutos: int

    vagas_disponiveis: Optional[int] = None

    model_config = {"from_attributes": True}


# ── Check-in ───────────────────────────────────────────────────────────────

class RespostaCheckIn(BaseModel):
    id: int
    aluno_id: int
    entrada_em: datetime
    saida_em: Optional[datetime]

    model_config = {"from_attributes": True}