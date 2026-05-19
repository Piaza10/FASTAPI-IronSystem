from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from models import Aluno


class AlunoRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def pegar_por_id(self, id_aluno: int) -> Optional[Aluno]:
        resultado = await self.db.execute(select(Aluno).where(Aluno.id == id_aluno))
        return resultado.scalar_one_or_none()

    async def pegar_por_email(self, email: str) -> Optional[Aluno]:
        resultado = await self.db.execute(select(Aluno).where(Aluno.email == email))
        return resultado.scalar_one_or_none()

    async def pegar_por_cpf(self, cpf: str) -> Optional[Aluno]:
        resultado = await self.db.execute(select(Aluno).where(Aluno.cpf == cpf))
        return resultado.scalar_one_or_none()

    async def listar_todos(self, pular: int = 0, limite: int = 20) -> list[Aluno]:
        resultado = await self.db.execute(select(Aluno).offset(pular).limit(limite))
        return resultado.scalars().all()

    async def criar(self, aluno: Aluno) -> Aluno:
        self.db.add(aluno)
        await self.db.flush()
        await self.db.refresh(aluno)
        return aluno

    async def atualizar(self, aluno: Aluno) -> Aluno:
        await self.db.flush()
        await self.db.refresh(aluno)
        return aluno

    async def deletar(self, aluno: Aluno) -> None:
        await self.db.delete(aluno)
        await self.db.flush()