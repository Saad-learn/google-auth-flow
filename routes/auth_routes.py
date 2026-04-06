from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import SessionLocal
from ..models import auth_models
from ..schemas import auth_schemas
from ..crud import auth_crud

router = APIRouter(prefix="/auth", tags=["auth"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(user: auth_schemas.UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(auth_models.User).filter(auth_models.User.username == user.username).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already registered")

    hashed_password = auth_crud.hash_password(user.password)
    db_user = auth_models.User(username=user.username, password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return {"id": db_user.id, "username": db_user.username}

@router.post("/login")
def login(user: auth_schemas.UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(auth_models.User).filter(auth_models.User.username == user.username).first()
    if not db_user or not auth_crud.verify_password(user.password, db_user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = auth_crud.create_access_token(data={"sub": db_user.username})
    return {"access_token": access_token, "token_type": "bearer"}
