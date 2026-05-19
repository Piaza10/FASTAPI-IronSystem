from datetime import datetime, timedelta
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from settings import settings 


bcrypt = CryptContext(schemes=['bcrypt'], deprecated='auto')

def senha_criptografada(senha: str) -> str:
    return bcrypt.hash(senha)

def verificar_senha(plain: str, hashed: str) -> bool:
    return bcrypt.verify(plain, hashed)

def criar_acesso_token(subject: str, role: str) -> str:
    expira = datetime.now(datetime.UTC) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": subject, "role": role, "exp": expira, "type": "access"}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
 
 
def criar_refresh_token(subject: str) -> str:
    expire = datetime.now(datetime.UTC) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    payload = {"sub": subject, "exp": expire, "type": "refresh"}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
 
 
def decodificar_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        return None
