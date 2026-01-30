from jose import jwt,JWTError
from passlib.context import CryptContext
from datetime import timedelta,datetime,timezone
from .config import JWT_SECRET
import logging
logging.basicConfig(level=logging.DEBUG)



bcrypt_context = CryptContext(schemes=["bcrypt_sha256"],deprecated="auto")

Secret_Key = JWT_SECRET
Algorithm = "HS256"



def hash_password(password: str) -> str:
    return bcrypt_context.hash(password)



def password_verification(password:str,hashed:str)-> bool:
     if not bcrypt_context.verify(password,hashed):
         return False
     return True
def create_token(user_id:int,expires_delta:timedelta):

    expires = datetime.now(timezone.utc) + expires_delta
    iat = datetime.now(timezone.utc)
    encode = {"sub": str(user_id),
              "exp":int(expires.timestamp()),
              "iat":int(iat.timestamp())}
    return jwt.encode(encode,Secret_Key,algorithm=Algorithm)

def decode_token(token:str)->int:
    try :
        payload = jwt.decode(token,Secret_Key,algorithms=[Algorithm])
        user_id  = payload.get("sub")
        if user_id is None :
            raise ValueError("Token missing subject")
        return int(user_id)
    except JWTError:
        raise ValueError("Invalid Token")





