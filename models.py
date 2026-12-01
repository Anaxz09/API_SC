from sqlalchemy import create_engine, Column, DateTime, Integer, String, Float, func, Enum, Text, TIMESTAMP, ForeignKey, \
    Date, VARCHAR
from sqlalchemy.orm import sessionmaker, declarative_base, scoped_session
from werkzeug.security import generate_password_hash, check_password_hash

Base = declarative_base()
engine = create_engine('mysql+pymysql://root:senaisp@localhost:3306/frada')
SessionLocalExemplo = scoped_session(sessionmaker(bind=engine))
Base.metadata.create_all(engine)

class Usuario(Base):
    __tablename__ = 'usuarios'
    id = Column(Integer, primary_key=True)
    nome = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    senha = Column(Text, nullable=False)
    criado_em = Column(DateTime, default=func.now())

    def set_password(self, password):
        self.senha = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.senha, password)

    def serialize(self):
        dados =  {
            "id": self.id,
            "nome": self.nome,
            "email": self.email,
            "criado_em": self.criado_em
        }
        return dados

class Denuncia_anonima(Base):
    __tablename__ = 'denuncias_anonimas'
    id = Column(Integer, primary_key=True)
    fk_id_ong = Column(Integer, nullable=False)
    descricao_acao = Column(String, nullable=False)
    descricao = Column(String(120), nullable=False)
    urgencia = Column(String(70), nullable=False)
    estado = Column(String(50), nullable=False)
    cidade = Column(String(100), nullable=False)
    criado_em = Column(DateTime, default=func.now())

    def serialize(self):
        dados = {
            "id": self.id,
            "fk_id_ong": self.fk_id_ong,
            "descricao_acao": self.descricao_acao,
            "descricao": self.descricao,
            "urgencia": self.urgencia,
            "estado": self.estado,
            "cidade": self.cidade,
        }
        return dados

class Animal(Base):
    __tablename__ = 'animal'
    id = Column(Integer, primary_key=True)
    fk_id_usuarios1 = Column(Integer, nullable=False)
    fk_id_ong1 = Column(Integer, nullable=False)
    nome = Column(String(70), nullable=False)
    porte = Column(String(70), nullable=False)
    sexo = Column(String(50), nullable=False)
    raca = Column(String(50), nullable=False)
    idade = Column(String(50), nullable=False)
    categoria = Column(String(50), nullable=False)


    criado_em = Column(DateTime, default=func.now())

    def serialize(self):
        dados = {
            "id": self.id,
            "fk_id_usuarios1": self.fk_id_usuarios1,
            "fk_id_ong1": self.fk_id_ong1,
            "nome": self.nome,
            "porte": self.porte,
            "sexo": self.sexo,
            "raca": self.raca,
            "idade": self.idade,
            "categoria": self.categoria,
            "criado_em": self.criado_em
        }
        return dados

class Ong (Base):
    __tablename__ = 'ong'
    id = Column(Integer, primary_key=True)
    nome = Column(String(70), nullable=False)
    cnpj = Column(String(50), nullable=False)
    estado = Column(String(50), nullable=False)
    senha = Column(String(50), nullable=False, unique=True)
    nome_fantasia = Column(String(100), nullable=False)
    cidade = Column(String(100), nullable=False)
    criado_em = Column(DateTime, default=func.now())

    def set_password(self, password):
        self.senha = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.senha, password)

    def serialize(self):
        dados = {
            "id": self.id,
            "nome": self.nome,
            "nome_fantasia": self.nome_fantasia,
            "cnpj": self.cnpj,
            "estado": self.estado,
            "cidade": self.cidade,
            "criado_em": self.criado_em
        }
        return dados


class Voluntario(Base):
    __tablename__ = 'voluntarios'
    id = Column(Integer, primary_key=True)
    id_usuario = Column(Integer, nullable=False)
    id_ong = Column(Integer, nullable=False)
    data_inicio = Column(DateTime, default=func.now())
    data_fim = Column(DateTime, nullable=False)

    def serialize(self, usuario):
        dados = {
            "id": self.id,
            "usuario": usuario,
            "id_ong": self.id_ong,
            "data_inicio": self.data_inicio,
            "data_fim": self.data_fim,
        }
        return dados


class Login (Base):
    __tablename__ = 'login'
    id = Column(Integer, primary_key=True)
    email = Column(String(120), nullable=False)
    senha = Column(String(225), nullable=False, unique=True)
    criado_em = Column(DateTime, default=func.now())

    def serialize(self):
        dados = {
            "id": self.id,
            "email": self.email,
            "senha": self.senha,
            "criado_em": self.criado_em
        }
        return dados

class Login_ong (Base):
    __tablename__ = 'login_ong'
    id = Column(Integer, primary_key=True)
    cnpj = Column(String(120), nullable=False, unique=True)
    senha = Column(String(225), nullable=False, unique=True)
    criado_em = Column(DateTime, default=func.now())

    def serialize(self):
        dados = {
            "id": self.id,
            "cnpj": self.cnpj,
            "senha": self.senha,
            "criado_em": self.criado_em
        }

        return dados