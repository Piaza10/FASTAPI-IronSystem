from enum import Enum as PyEnum

from sqlalchemy import (Boolean, Column, Date, DateTime, Enum, Float, ForeignKey, Integer, String, Text)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from database import Base


# ── Enums ──────────────────────────────────────────────────────────────────

class TipoUsuario(str, PyEnum):
    ALUNO = "aluno"
    INSTRUTOR = "instrutor"
    ADMINISTRADOR = "administrador"


class AlunoStatus(str, PyEnum):
    ATIVO = "ativo"
    SUSPENSO = "suspenso"
    CANCELADO = "cancelado"


class TiposPlanos(str, PyEnum):
    MENSAL = "mensal"
    TRIMESTRAL = "trimestral"
    ANUAL = "anual"


class PagamentoStatus(str, PyEnum):
    PENDENTE = "pendente"
    PAGO = "pago"
    ATRASADO = "atrasado"


# ── Models ─────────────────────────────────────────────────────────────────

class Aluno(Base):
    __tablename__ = "alunos"

    id = Column("id", Integer, primary_key=True, autoincrement=True, index=True)
    nome = Column("nome", String(120), nullable=False)
    cpf = Column("cpf", String(14), unique=True, index=True, nullable=False)
    email = Column("email", String(100), nullable=False, index=True, unique=True)
    celular = Column("celular", String(20), nullable=False)
    senha_criptografada = Column("senha_criptografada", String, nullable=False)
    ativo = Column("ativo", Boolean, default=True)
    criado_em = Column("criado_em", DateTime(timezone=True), server_default=func.now())
    atualizado_em = Column("atualizado_em", DateTime(timezone=True), onupdate=func.now())

    
    assinatura = relationship("Assinatura", back_populates="aluno", uselist=False)
    treinos = relationship("Treino", back_populates="aluno", foreign_keys="Treino.id_aluno")
    checkins = relationship("CheckIn", back_populates="aluno")
    reservas = relationship("Reserva", back_populates="aluno")  


class Assinatura(Base):
    __tablename__ = "assinaturas"

    id = Column("id", Integer, primary_key=True, index=True)
    id_aluno = Column("id_aluno", Integer, ForeignKey("alunos.id"), nullable=False)
    id_plano = Column("id_plano", Integer, ForeignKey("planos.id"), nullable=False)
    status = Column("status", Enum(AlunoStatus), default=AlunoStatus.ATIVO)
    data_inicio = Column("data_inicio", Date, nullable=False)           
    data_fim = Column("data_fim", Date, nullable=False)                
    criado_em = Column("criado_em", DateTime(timezone=True), server_default=func.now())  

    aluno = relationship("Aluno", back_populates="assinatura")          
    plano = relationship("Plano", back_populates="assinaturas")         
    pagamentos = relationship("Pagamento", back_populates="assinatura") 


class CheckIn(Base):
    __tablename__ = "checkins"

    id = Column("id", Integer, primary_key=True, index=True)
    aluno_id = Column("aluno_id", Integer, ForeignKey("alunos.id"), nullable=False)
    checkin_em = Column("checkin_em", DateTime(timezone=True), server_default=func.now())
    checkout = Column("checkout", DateTime(timezone=True), nullable=True)

    aluno = relationship("Aluno", back_populates="checkins")


class Exercicio(Base):
    __tablename__ = "exercicios"

    id = Column("id", Integer, primary_key=True, index=True)
    nome_do_exercicio = Column("nome_do_exercicio", String, nullable=False)
    grupo_muscular = Column("grupo_muscular", String)
    descricao = Column("descricao", Text)
    video_url = Column("video_url", String, nullable=True)

    treinos_exercicio = relationship("TreinosExercicio", back_populates="exercicio") 


class GymAulas(Base):
    __tablename__ = "gym_aulas"

    id = Column("id", Integer, primary_key=True, index=True)
    nome_da_aula = Column("nome_da_aula", String(120), nullable=False)
    id_instrutor = Column("id_instrutor", Integer, ForeignKey("alunos.id"), nullable=False)
    capacidade_maxima = Column("capacidade_maxima", Integer, nullable=False)
    agendado = Column("agendado", DateTime(timezone=True), nullable=False)
    duracao_da_aula = Column("duracao_da_aula", Integer, default=60)
    ativo = Column("ativo", Boolean, default=True)

    reservas = relationship("Reserva", back_populates="gym_aulas")  


class Pagamento(Base):
    __tablename__ = "pagamentos"

    id = Column("id", Integer, primary_key=True, index=True)
    id_assinatura = Column("id_assinatura", Integer, ForeignKey("assinaturas.id"), nullable=False)
    valor = Column("valor", Float, nullable=False)
    status = Column("status", Enum(PagamentoStatus), default=PagamentoStatus.PENDENTE) 
    data_vencimento = Column("data_vencimento", Date, nullable=False)       
    pago_em = Column("pago_em", DateTime(timezone=True), nullable=True)    
    criado_em = Column("criado_em", DateTime(timezone=True), server_default=func.now())

    assinatura = relationship("Assinatura", back_populates="pagamentos")    


class Plano(Base):
    __tablename__ = "planos"

    id = Column("id", Integer, primary_key=True, autoincrement=True, index=True)
    nome_do_plano = Column("nome_do_plano", String(80), nullable=False)
    descricao = Column("descricao", String(200), nullable=True)
    preco = Column("preco", Float, nullable=False)
    tipo_do_plano = Column("tipo_do_plano", String(20), nullable=False)
    ativo = Column("ativo", Boolean, default=True)
    criado_em = Column("criado_em", DateTime(timezone=True), server_default=func.now())

    assinaturas = relationship("Assinatura", back_populates="plano")       


class Reserva(Base):
    __tablename__ = "reservas"

    id = Column("id", Integer, primary_key=True, index=True)
    aluno_id = Column("aluno_id", Integer, ForeignKey("alunos.id"), nullable=False)
    id_gym_aulas = Column("id_gym_aulas", Integer, ForeignKey("gym_aulas.id"), nullable=False)
    reservado_em = Column("reservado_em", DateTime(timezone=True), server_default=func.now())
    cancelado = Column("cancelado", Boolean, default=False)

    aluno = relationship("Aluno", back_populates="reservas")
    gym_aulas = relationship("GymAulas", back_populates="reservas")


class TreinosExercicio(Base):
    __tablename__ = "treinos_exercicios"

    id = Column("id", Integer, primary_key=True, index=True)               
    id_treino = Column("id_treinos", Integer, ForeignKey("treinos.id"), nullable=False)
    id_exercicios = Column("id_exercicios", Integer, ForeignKey("exercicios.id"), nullable=False)
    series = Column("series", Integer, nullable=False)
    repeticoes = Column("repeticoes", Integer, nullable=False)
    peso = Column("peso", Float, nullable=True)
    descanso = Column("descanso", Integer, default=60)                      
    ordem = Column("ordem", Integer, default=0)

    treino = relationship("Treino", back_populates="exercicios")
    exercicio = relationship("Exercicio", back_populates="treinos_exercicio")  


class Treino(Base):
    __tablename__ = "treinos"

    id = Column("id", Integer, primary_key=True, index=True)
    id_aluno = Column("id_aluno", Integer, ForeignKey("alunos.id"), nullable=False)
    id_instrutor = Column("id_instrutor", Integer, ForeignKey("alunos.id"), nullable=False)
    nome_ou_letra_do_treino = Column("nome_ou_letra_do_treino", String, nullable=False)
    anotacao = Column("anotacao", Text, nullable=True)
    criado_em = Column("criado_em", DateTime(timezone=True), server_default=func.now())

    
    aluno = relationship("Aluno", back_populates="treinos", foreign_keys=[id_aluno])
    exercicios = relationship("TreinosExercicio", back_populates="treino")