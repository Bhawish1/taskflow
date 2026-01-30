from sqlalchemy.orm import Session

from app.db.session import get_db
from app.core.security import decode_token
from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends,HTTPException
from typing import Annotated
from starlette import status

from app.models.user import Users

db_dependency = Annotated[Session,Depends(get_db)]
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(db:db_dependency,
                     token:Annotated[str,Depends(oauth2_scheme)]):
    try :
        user_id = decode_token(token)
    except ValueError :
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid or expired token")

    user = db.query(Users).filter(Users.id == user_id).first()
    if user is None :
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="User not found")
    return user


user_dependency = Annotated[Users,Depends(get_current_user)]
