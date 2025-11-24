import os
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from passlib.context import CryptContext
from jose import jwt, JWTError
from pathlib import Path # 경로 처리를 위한 모듈 추가

# ------------------- 설정 및 초기화 -------------------
SECRET_KEY = "secret_for_demo_only"
ALGORITHM = "HS256"

app = FastAPI()

# BASE_DIR을 현재 파일 위치로 정확하게 설정
BASE_DIR = Path(__file__).resolve().parent

# 정적 파일 및 템플릿 경로 설정 (pathlib 사용)
templates_dir = BASE_DIR / "templates"
static_dir = BASE_DIR / "static"

# static 폴더 마운트 (HTML에서 /static/css/style.css 접근 가능)
# **참고:** static 폴더 안에 js와 css 폴더가 있어야 합니다.
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# ------------------- DB 설정 -------------------
# DB 파일 경로도 pathlib로 정확하게 지정
SQLALCHEMY_DATABASE_URL = f"sqlite:///{BASE_DIR / 'database.db'}"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ------------------- DB 모델 및 Pydantic 모델 -------------------
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    password = Column(String)

class GuestBook(Base):
    __tablename__ = "guestbook"
    id = Column(Integer, primary_key=True, index=True)
    author = Column(String)
    content = Column(Text)

Base.metadata.create_all(bind=engine)

# ------------------- 유틸 -------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def create_token(data: dict):
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)

class UserCreate(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

class GuestBookCreate(BaseModel):
    author: str
    content: str

# ------------------- API 라우트 -------------------

@app.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="이미 존재하는 아이디입니다")
    new_user = User(username=user.username, password=hash_password(user.password))
    db.add(new_user)
    db.commit()
    return {"message": "회원가입 완료"}

@app.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    if not db_user or not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=400, detail="아이디 또는 비밀번호가 틀립니다")
    
    token = create_token({"sub": db_user.username})
    return {"access_token": token, "token_type": "bearer", "username": db_user.username}

@app.post("/guestbook")
def write_guestbook(entry: GuestBookCreate, db: Session = Depends(get_db)):
    new_entry = GuestBook(author=entry.author, content=entry.content)
    db.add(new_entry)
    db.commit()
    return {"message": "글 작성 완료"}

# 🟢 핵심 수정: API 경로를 /api/guestbook으로 분리
@app.get("/api/guestbook")
def list_guestbook(db: Session = Depends(get_db)):
    entries = db.query(GuestBook).all()
    entries.reverse() # 최근 글이 위로 오도록 역순으로 정렬
    return [{"id": e.id, "author": e.author, "content": e.content} for e in entries]

# ------------------- HTML 페이지 서빙 -------------------

# 템플릿 파일 읽기 함수 (경로 오류 방지)
def get_template_response(filename: str):
    try:
        return HTMLResponse((templates_dir / filename).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return HTMLResponse(f"<h1>Error 404: Template file '{filename}' not found.</h1>", status_code=404)

@app.get("/", response_class=HTMLResponse)
def serve_home(request: Request):
    return get_template_response("index.html")

@app.get("/register", response_class=HTMLResponse)
def serve_register(request: Request):
    return get_template_response("register.html")

@app.get("/login", response_class=HTMLResponse)
def serve_login(request: Request):
    return get_template_response("login.html")

# 🟢 /guestbook은 HTML 페이지 서빙에만 사용
@app.get("/guestbook", response_class=HTMLResponse)
def serve_guestbook(request: Request):
    return get_template_response("guestbook.html")