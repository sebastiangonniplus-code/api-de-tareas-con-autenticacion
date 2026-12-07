from datetime import datetime, timedelta, timezone
import jwt
from config import ACCESS_TOKEN_EXPIRE_MINUTES, ALGORITHM, SECRET_KEY


def crear_access_token(datos: dict) -> str:
    # Da acceso tras loguear.
    payload = datos.copy()
    expiracion = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload["exp"] = expiracion
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)