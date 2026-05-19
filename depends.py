
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
 

from security import decodificar_token as decode_token
from database import get_db
from repository import AlunoRepository
 
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")
 
 
async def pegar_usuario_atual(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
):
    creedenciais = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token Inválido ou expirado",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        raise creedenciais
 
    user_id: str = payload.get("sub")
    if not user_id:
        raise creedenciais
 
    repo = AlunoRepository(db)
    aluno = await repo.get_by_id(int(user_id))
    if not aluno or not aluno.is_active:
        raise creedenciais
    return aluno
 
 
def permissao(*roles: str):
    async def checker(current_user=Depends(pegar_usuario_atual)):
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permissão negada!",
            )
        return current_user
    return checker
 
 
requisicao_admin = permissao("admin")
requisicao_instrutor = permissao("admin", "instrutor")