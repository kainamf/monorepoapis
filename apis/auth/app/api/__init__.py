from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db import SessionLocal
from app import models, schemas
from passlib.context import CryptContext
from jose import jwt, JWTError
from datetime import datetime, timedelta, UTC
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from app.core.security import require_admin
import uuid

SECRET_KEY = "supersecretkey"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.now(UTC) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def authenticate_user(db: Session, email: str, password: str):
    user = get_user_by_email(db, email)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user

@router.post("/register", response_model=schemas.UserRead)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    if get_user_by_email(db, user.email):
        raise HTTPException(status_code=400, detail="E-mail já cadastrado. Por favor, utilize outro.")
    hashed_password = get_password_hash(user.password)
    db_user = models.User(name=user.name, email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = authenticate_user(db, form_data.username, form_data.password)
    success = True if user else False
    db.add(models.LoginAttempt(email=form_data.username, success=success))
    db.commit()
    if not user:
        raise HTTPException(status_code=401, detail="Credenciais inválidas. Verifique seu e-mail e senha.")
    access_token = create_access_token({"sub": str(user.id), "email": user.email, "role": user.role})
    return {"access_token": access_token, "token_type": "bearer", "mensagem": "Login realizado com sucesso! Bem-vindo(a), {}.".format(user.name)}

@router.get("/me", response_model=schemas.UserRead)
def read_me(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload.get("sub"))
    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido. Faça login novamente.")
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    return user

@router.post("/change-password")
def change_password(data: schemas.PasswordChange, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload.get("sub"))
    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido. Faça login novamente.")
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    if not verify_password(data.old_password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Senha atual incorreta.")
    user.hashed_password = get_password_hash(data.new_password)
    db.commit()
    return {"mensagem": "Senha alterada com sucesso!"}

@router.get("/admin", response_model=schemas.UserRead)
def admin_only(user=Depends(require_admin)):
    return user

@router.post("/password-reset-request")
def password_reset_request(data: schemas.PasswordResetRequest, db: Session = Depends(get_db)):
    user = get_user_by_email(db, data.email)
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado para o e-mail informado.")
    token = str(uuid.uuid4())
    expires_at = datetime.now(UTC) + timedelta(hours=1)
    reset_token = models.PasswordResetToken(user_id=user.id, token=token, expires_at=expires_at)
    db.add(reset_token)
    db.commit()
    return {"reset_token": token, "expires_at": expires_at.isoformat(), "mensagem": "Solicitação de redefinição enviada! Verifique seu e-mail para o link de redefinição."}

@router.post("/password-reset-confirm")
def password_reset_confirm(data: schemas.PasswordResetConfirm, db: Session = Depends(get_db)):
    reset_token = db.query(models.PasswordResetToken).filter(models.PasswordResetToken.token == data.token).first()
    expires_at = reset_token.expires_at
    # Se o expires_at for naive, torna aware em UTC
    if expires_at.tzinfo is None or expires_at.tzinfo.utcoffset(expires_at) is None:
        from datetime import timezone
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if not reset_token or expires_at < datetime.now(UTC):
        raise HTTPException(status_code=400, detail="Token inválido ou expirado. Solicite uma nova redefinição.")
    user = db.query(models.User).filter(models.User.id == reset_token.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    user.hashed_password = get_password_hash(data.new_password)
    db.delete(reset_token)
    db.commit()
    return {"mensagem": "Senha redefinida com sucesso! Você já pode fazer login com a nova senha."}

@router.get("/login-attempts", response_model=list[schemas.LoginAttemptRead])
def get_login_attempts(email: str, db: Session = Depends(get_db)):
    attempts = db.query(models.LoginAttempt).filter(models.LoginAttempt.email == email).all()
    return attempts