from functools import wraps
from sys import exception

from flask import Flask, jsonify, request, flash
from sqlalchemy import select, func, or_, and_
from sqlalchemy.exc import SQLAlchemyError

from models import SessionLocalExemplo, Usuario, Denuncia_anonima, Animal, Ong, Login, \
    Login_ong, Voluntario
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required, JWTManager
from datetime import datetime, timedelta

from models import Usuario

app = Flask(__name__)

# Definir a SENHA, em produção colocar em lugar SEGURO
app.config['SECRET_KEY'] = 'Segund@_ch@nc&'
app.config['JWT_SECRET_KEY'] = 'Segund@_ch@nc&'
jwt = JWTManager(app)


def shutdown_session(exception=None):
    db = SessionLocalExemplo()
    db.remove()
    db.close()


def load_user(id_u1):
    db = SessionLocalExemplo()
    user = select(Usuario).where(Usuario.id_usuario == int(id_u1))
    resultado = db.execute(user).scalar_one_or_none()
    db.close()
    return resultado


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        current_user = get_jwt_identity()
        print(f"User: {current_user}")
        db = SessionLocalExemplo()
        try:
            sql = select(Usuario).where(Usuario.email == current_user)
            sql_resultado = db.execute(sql).scalar()
            print('Usuario:', sql_resultado)
            if sql_resultado and sql_resultado.perfil == 'ADMIN':
                return fn(*args, **kwargs)
            dado = {
                "msg": "Acesso negado: Requer privilégio de administrador",
            }
            return jsonify(dado), 403
        except Exception as e:
            print(e)
        finally:
            db.close()

    return wrapper


@app.route("/post_usuario", methods=["POST"])
def cadastrar_usuario():
    """
    **API para cadastro de Usuario**

    ### Endpoint:
    POST/ post_usuario

    ### Parâmetros de Entrada (JSON)
    ```json
    {
    "nome": "String (obrigatorio) - Nome completo do usuario",
    "email": "String (obrigatorio) - Endereço de e-mail do usuario",
    "senha": "Text (obrigatorio) - Senha do usuario para acesso ao sistema",
    "criado_em": "DateTime -   Quando o cadastro foi realizado"
    }
    ```

    ### Respostas (JSON):
    * **200 Created:** usuario registrado com sucesso.
        ```json
        {
            "msg":"Usuario cadastrado"
        }
        ```
    * **400 Bad Request:** Ausencia de campos obrigatorios.
        ```json
        {
            "msg":"Valor não encontrado"
        }
        ```
     * **409 Conflict:** Usuario já cadastrado com e-mail fornecido.
        ```json
        {
            "msg":"Usuario já cadastrado"
        }
        ```
    * **500 Internal Server Error:** Falha operacional no banco de dados.
        ```json
        {
            "msg":"Erro ao registrar usuario: [Descricao do Erro]"
        }
        ```
    """
    dados = request.get_json()
    nome = dados.get("nome")
    email = dados.get("email")
    senha = dados.get("senha")

    db = SessionLocalExemplo()

    print(nome, email, senha)
    if not nome or not email or not senha:
        return jsonify({"msg": "valor não encontrado"}), 400

    user_v = select(Usuario).where(Usuario.email == email)
    result_usuario = db.execute(user_v).first()

    if result_usuario:
        return jsonify({"msg": "Usuario já cadastrado"}), 409
    try:
        user = Usuario(nome=nome, email=email)
        user.set_password(senha)
        db.add(user)
        db.commit()
        return jsonify({"msg": "Usuario cadastrado"}), 201
    except Exception as e:
        db.rollback()
        print(f"ERROR: {e}")
        return jsonify({"msg:" f"Erro ao registrar o Usuario: {str(e)}"}), 500
    finally:
        db.close()


@app.route("/login_usuario", methods=["POST"])
def login_usuarios():
    """
        **API para Autenticação de Usuario**

        ### Endpoint:
        POST/ login

        ### Parãmetros de Entrada (JSON):
        ```json
        {
            "email": "VARCHAR (obrigatorio) - Endereco de e-mail do usuario",
            "senha": "VARCHAR (obrigatorio) - Senha De acesso do usuario"
        }
        ```

        ### Respostas (JSON):
        * **200 OK:** Usuario autenticado com sucesso.
            ```json
            {
                "msg": "Usuario logado com sucesso"
            }
            ```
        * **401 Unauthorized:** credenciais invalidas ou incorretas.
        ```json
        {
            "msg": "Credenciais"
        }
        ```
        * **404 Bad Request:** Falha operacional ao processar a solicitacao.
        ```json
        {
            "msg": "[Descricao do Erro]"
        }
        ```
    """
    dados = request.get_json()
    email = dados.get("email")
    senha = dados.get("senha")
    if not email or not senha:
        return jsonify({"msg": "valor não encontrado"}), 404
    db = SessionLocalExemplo()
    try:
        sql_user = select(Usuario).where(Usuario.email == email)
        usuario_existente = db.execute(sql_user).scalar_one_or_none()

        if usuario_existente and usuario_existente.check_password(senha):
            access_token = create_access_token(

                identity=str(usuario_existente.id),
                additional_claims={
                    "id": usuario_existente.id,
                    "papel": "usuario",
                    "nome": usuario_existente.nome,
                    "email": usuario_existente.email,
                    "criado_em": str(datetime.now())
                },
                expires_delta=timedelta(minutes=30)
            )
            dados = {
                "access_token": access_token
            }


            return jsonify(dados), 200

        dados = {
            "msg": "Credenciais invalidas",
        }

        return jsonify(dados), 401
    except Exception as e:
        return jsonify({"msg": str(e)}), 400
    finally:
        db.close()


@app.route("/post_ong", methods=["POST"])
def cadastrar_ong():
    """
    **API para cadastro de ONG**

    ### Endpoint:
    POST/ post_ong

    ### Parâmetros de Entrada (JSON)
    ```json
    {
    "nome": "String (obrigatorio) - Nome completo da ONG",
    "cnpj": "String (obrigatorio) - CNPJ da ONG",
    "estado": "String (obrigatorio) - Estado da ONG",
    "senha": "Text (obrigatorio) - Senha da ONG para acesso ao sistema",
    "criado_em": "DateTime -   Quando o cadastro foi realizado"
    }
    ```

    ### Respostas (JSON):
    * **200 Created:** ONG registrado com sucesso.
        ```json
        {
            "msg":"ONG cadastrado"
        }
        ```
    * **400 Bad Request:** Ausencia de campos obrigatorios.
        ```json
        {
            "msg":"Valor não encontrado"
        }
        ```
     * **409 Conflict:** ONG já cadastrado com cnpj fornecido.
        ```json
        {
            "msg":"ONG já cadastrado"
        }
        ```
    * **500 Internal Server Error:** Falha operacional no banco de dados.
        ```json
        {
            "msg":"Erro ao registrar ONG: [Descricao do Erro]"
        }
        ```
    """

    dados = request.get_json()
    nome = dados.get("nome")
    nome_fantasia = dados.get("nome_fantasia") if dados.get("nome_fantasia") else dados.get("nome")
    cnpj = dados.get("cnpj")
    estado = dados.get("estado")
    cidade = dados.get("cidade")
    senha = dados.get("senha")

    db = SessionLocalExemplo()

    print(nome, cnpj, estado, senha)
    if not nome or not cnpj or not estado or not senha:
        return jsonify({"msg": "valor não encontrado"}), 400

    ong_v = select(Ong).where(Ong.cnpj == cnpj)
    result_ong = db.execute(ong_v).first()

    if result_ong:
        return jsonify({"msg": "ONG já cadastrada"}), 409
    try:
        ong = Ong(nome=nome, nome_fantasia=nome_fantasia, cnpj=cnpj, estado=estado, cidade=cidade)
        ong.set_password(senha)
        db.add(ong)
        db.commit()
        return jsonify({"msg": "ONG cadastrada"}), 201
    except Exception as e:
        db.rollback()
        print(f"ERROR: {e}")
        return jsonify({"msg:" f"Erro ao registrar ONG: {str(e)}"}), 500
    finally:
        db.close()


@app.route("/login_da_ong", methods=["POST"])
def login_ong():
    """
        **API para Autenticação da ONG**

        ### Endpoint:
        POST/ login

        ### Parãmetros de Entrada (JSON):
        ```json
        {
            "cnpj": "VARCHAR (obrigatório) -  CNPJ da ONG",
            "senha": "VARCHAR (obrigatório) - Senha De acesso da ONG"
        }
        ```

        ### Respostas (JSON):
        * **200 OK:** ONG autenticado com sucesso.
            ```json
            {
                "msg": "ONG logado com sucesso"
            }
            ```
        * **401 Unauthorized:** credênciais inválidas ou incorretas.
        ```json
        {
            "msg": "Credênciais"
        }
        ```
        * **404 Bad Request:** Falha operacional ao processar a solicitação.
        ```json
        {
            "msg": "[Descricao do Erro]"
        }
        ```
    """
    dados = request.get_json()
    cnpj = dados.get("cnpj")
    senha = dados.get("senha")
    if not cnpj or not senha:
        return jsonify({"msg": "valor não encontrado"}), 404
    db = SessionLocalExemplo()
    try:
        sql_user = select(Ong).where(Ong.cnpj == cnpj)
        ong_existente = db.execute(sql_user).scalar_one_or_none()

        if ong_existente and ong_existente.check_password(senha):
            access_token = create_access_token(

                identity=str(ong_existente.id),
                additional_claims={
                    "id": ong_existente.id,
                    "papel": "ong",
                    "nome": ong_existente.nome,
                    "nome_fantasia": ong_existente.nome_fantasia,
                    "criado_em": str(datetime.now())
                },
                expires_delta=timedelta(minutes=30)
            )
            dados = {
                "access_token": access_token
            }


            return jsonify(dados), 200

        dados = {
            "msg": "Credênciais"
        }
        return jsonify(dados), 401
    except Exception as e:
        return jsonify({"msg": str(e)}), 400
    finally:
        db.close()


@app.route("/ongs", methods=["GET"])
def listar_ong():
    """
           **API para adoção de animais**

           ### Endpoint:
           GET/ animal

           ### Parãmetros de Entrada (JSON):
           ```json
           {
               "cnpj": "VARCHAR (obrigatório) -  CNPJ da ONG",
               "senha": "VARCHAR (obrigatório) - Senha De acesso da ONG"
           }
           ```

           ### Respostas (JSON):
           * **200 OK:** ONG autenticado com sucesso.
               ```json
               {
                   "msg": "ONG logado com sucesso"
               }
               ```
           * **401 Unauthorized:** credênciais inválidas ou incorretas.
           ```json
           {
               "msg": "Credênciais"
           }
           ```
           * **404 Bad Request:** Falha operacional ao processar a solicitação.
           ```json
           {
               "msg": "[Descricao do Erro]"
           }
           ```
       """
    db = SessionLocalExemplo()
    try:
        sql_ong = select(Ong)
        result_ong = db.execute(sql_ong).scalars().all()
        list_ong = []
        for animal in result_ong:
            list_ong.append(animal.serialize())
        return jsonify(list_ong), 200
    except Exception as e:
        db.rollback()
        print(e)
    finally:
        db.close()

    return jsonify({"erro": "Ocorreu um erro"}), 401


@app.route("/animal_post", methods=["POST"])
def cadastro_animal():
    """
           **API para adoção de animais**

           ### Endpoint:
           POST/ animal

           ### Parãmetros de Entrada (JSON):
           ```json
           {
               "cnpj": "VARCHAR (obrigatório) -  CNPJ da ONG",
               "senha": "VARCHAR (obrigatório) - Senha De acesso da ONG"
           }
           ```

           ### Respostas (JSON):
           * **200 OK:** ONG autenticado com sucesso.
               ```json
               {
                   "msg": "ONG logado com sucesso"
               }
               ```
           * **401 Unauthorized:** credênciais inválidas ou incorretas.
           ```json
           {
               "msg": "Credênciais"
           }
           ```
           * **404 Bad Request:** Falha operacional ao processar a solicitação.
           ```json
           {
               "msg": "[Descricao do Erro]"
           }
           ```
       """
    dados = request.get_json()
    nome = dados.get("nome")
    porte = dados.get("porte")
    sexo = dados.get("sexo")
    raca = dados.get("raca")
    idade = dados.get("idade")
    categoria = dados.get("categoria")
    id_ong = dados.get("id_ong")
    print(nome, porte, sexo, raca, idade, categoria, id_ong)

    banco = SessionLocalExemplo()

    if not nome or not porte or not sexo or not raca or not idade or not categoria or not id_ong:
        return jsonify({"msg": "valor não encontrado"}), 400

    try:
        novo_animal = Animal(nome=nome, porte=porte, sexo=sexo, raca=raca, idade=idade, categoria=categoria,
                             fk_id_ong1=id_ong)
        banco.add(novo_animal)
        banco.commit()

        return jsonify({
            "msg": "Animal cadastrado com sucesso",
            "novo_animal": novo_animal.id
        }), 201
    except SQLAlchemyError as e:
        banco.rollback()
        return jsonify({"Erro": str(e)}), 500


@app.route("/animal/adotar/<id_animal>", methods=["POST"])
def adotar_animal(id_animal):
    """
           **API para adoção de animais**

           ### Endpoint:
           GET/ animal

           ### Parãmetros de Entrada (JSON):
           ```json
           {
               "cnpj": "VARCHAR (obrigatório) -  CNPJ da ONG",
               "senha": "VARCHAR (obrigatório) - Senha De acesso da ONG"
           }
           ```

           ### Respostas (JSON):
           * **200 OK:** ONG autenticado com sucesso.
               ```json
               {
                   "msg": "ONG logado com sucesso"
               }
               ```
           * **401 Unauthorized:** credênciais inválidas ou incorretas.
           ```json
           {
               "msg": "Credênciais"
           }
           ```
           * **404 Bad Request:** Falha operacional ao processar a solicitação.
           ```json
           {
               "msg": "[Descricao do Erro]"
           }
           ```
       """
    db = SessionLocalExemplo()
    animal_adotar = db.get(Animal, id_animal)
    if not animal_adotar:
        flash('Animal não encontrado!')
        return jsonify({"erro": "Animal não encontrado"}), 401
    id_usuario = request.get_json('id_usuario')

    try:
        if id_usuario:
            animal_adotar.fk_id_usuarios1 = id_usuario
        else:
            return jsonify({"erro": "Usuário não existe"}), 401

        db.commit()
        return jsonify({"Animal adotado com sucesso"}), 201
    except Exception as e:
        print(str(e))
        return jsonify({"msg": "Ocorreu um erro"}), 500


@app.route("/animais/ong/<id_ong>", methods=["GET"])
def listar_animal_ong(id_ong):
    """
           **API para adoção de animais**

           ### Endpoint:
           GET/ animal

           ### Parãmetros de Entrada (JSON):
           ```json
           {
               "cnpj": "VARCHAR (obrigatório) -  CNPJ da ONG",
               "senha": "VARCHAR (obrigatório) - Senha De acesso da ONG"
           }
           ```

           ### Respostas (JSON):
           * **200 OK:** ONG autenticado com sucesso.
               ```json
               {
                   "msg": "ONG logado com sucesso"
               }
               ```
           * **401 Unauthorized:** credênciais inválidas ou incorretas.
           ```json
           {
               "msg": "Credênciais"
           }
           ```
           * **404 Bad Request:** Falha operacional ao processar a solicitação.
           ```json
           {
               "msg": "[Descricao do Erro]"
           }
           ```
       """
    db = SessionLocalExemplo()
    try:
        sql_animal = select(Animal).where(Animal.fk_id_ong1 == id_ong)
        result_animal = db.execute(sql_animal).scalars().all()
        list_animal = []
        for animal in result_animal:
            list_animal.append(animal.serialize())
        return jsonify(list_animal), 200
    except Exception as e:
        db.rollback()
        print(e)
    finally:
        db.close()

    return jsonify({"erro": "Ocorreu um erro"}), 401


@app.route("/animal_get", methods=["GET"])
def listar_animal():
    """
           **API para adoção de animais**

           ### Endpoint:
           GET/ animal

           ### Parãmetros de Entrada (JSON):
           ```json
           {
               "cnpj": "VARCHAR (obrigatório) -  CNPJ da ONG",
               "senha": "VARCHAR (obrigatório) - Senha De acesso da ONG"
           }
           ```

           ### Respostas (JSON):
           * **200 OK:** ONG autenticado com sucesso.
               ```json
               {
                   "msg": "ONG logado com sucesso"
               }
               ```
           * **401 Unauthorized:** credênciais inválidas ou incorretas.
           ```json
           {
               "msg": "Credênciais"
           }
           ```
           * **404 Bad Request:** Falha operacional ao processar a solicitação.
           ```json
           {
               "msg": "[Descricao do Erro]"
           }
           ```
       """
    db = SessionLocalExemplo()
    try:
        sql_animal = select(Animal, Ong).join(Ong, Animal.fk_id_ong1 == Ong.id).where(Animal.fk_id_usuarios1 == None)
        animais = db.execute(sql_animal).fetchall()

        print(animais)
        list_animal = []
        for animal, ong in animais:
            animal_dict = {
                "animal": animal.serialize(),
                "ong": ong.serialize()
            }
            list_animal.append(animal_dict)
        return jsonify(list_animal), 200
    except Exception as e:
        db.rollback()
        print(e)
    finally:
        db.close()

    return jsonify({"erro": "Ocorreu um erro"}), 401


@app.route("/animais/adotados/<id_ong>", methods=["GET"])
def listar_animais_adotados(id_ong):
    """
           **API para adoção de animais**

           ### Endpoint:
           GET/ animal

           ### Parãmetros de Entrada (JSON):
           ```json
           {
               "cnpj": "VARCHAR (obrigatório) -  CNPJ da ONG",
               "senha": "VARCHAR (obrigatório) - Senha De acesso da ONG"
           }
           ```

           ### Respostas (JSON):
           * **200 OK:** ONG autenticado com sucesso.
               ```json
               {
                   "msg": "ONG logado com sucesso"
               }
               ```
           * **401 Unauthorized:** credênciais inválidas ou incorretas.
           ```json
           {
               "msg": "Credênciais"
           }
           ```
           * **404 Bad Request:** Falha operacional ao processar a solicitação.
           ```json
           {
               "msg": "[Descricao do Erro]"
           }
           ```
       """
    db = SessionLocalExemplo()
    try:
        sql_animal = select(Animal).where(and_(Animal.fk_id_usuarios1 != None, Animal.fk_id_ong1 == id_ong))
        result_animal = db.execute(sql_animal).scalars().all()
        list_animal = []
        for animal in result_animal:
            list_animal.append(animal.serialize())
        return jsonify(list_animal), 200
    except Exception as e:
        db.rollback()
        print(e)
    finally:
        db.close()

    return jsonify({"erro": "Ocorreu um erro"}), 401


@app.route("/animais/disponiveis/<id_ong>", methods=["GET"])
def listar_animais_disponiveis(id_ong):
    """
           **API para adoção de animais**

           ### Endpoint:
           GET/ animal

           ### Parãmetros de Entrada (JSON):
           ```json
           {
               "cnpj": "VARCHAR (obrigatório) -  CNPJ da ONG",
               "senha": "VARCHAR (obrigatório) - Senha De acesso da ONG"
           }
           ```

           ### Respostas (JSON):
           * **200 OK:** ONG autenticado com sucesso.
               ```json
               {
                   "msg": "ONG logado com sucesso"
               }
               ```
           * **401 Unauthorized:** credênciais inválidas ou incorretas.
           ```json
           {
               "msg": "Credênciais"
           }
           ```
           * **404 Bad Request:** Falha operacional ao processar a solicitação.
           ```json
           {
               "msg": "[Descricao do Erro]"
           }
           ```
       """
    db = SessionLocalExemplo()
    try:
        sql_animal = select(Animal).where(and_(Animal.fk_id_usuarios1 == None, Animal.fk_id_ong1 == int(id_ong)))
        result_animal = db.execute(sql_animal).scalars().all()
        list_animal = []
        for animal in result_animal:
            list_animal.append(animal.serialize())
        return jsonify(list_animal), 200
    except Exception as e:
        db.rollback()
        print(e)
    finally:
        db.close()

    return jsonify({"erro": "Ocorreu um erro"}), 401


@app.route("/animal/<id_animal>", methods=["GET"])
def animal_detalhes(id_animal):
    db = SessionLocalExemplo()

    detalhes_sql = select(Animal, Ong).join(Ong, Animal.fk_id_ong1 == Ong.id).where(Animal.id == id_animal)
    animal, ong = db.execute(detalhes_sql).fetchone()

    return jsonify({
        "animal": animal.serialize(),
        "ong": ong.serialize(),
    }), 200

@app.route("/ong/<id_ong>", methods=["GET"])
def ong_detalhes(id_ong):
    db = SessionLocalExemplo()

    detalhes_sql = select( Ong).where(Ong.id == id_ong)
    ong = db.execute(detalhes_sql).scalar_one_or_none()

    return jsonify({
        "ong": ong.serialize()
    }), 200


@app.route("/denuncia_post", methods=["POST"])
def criar_denuncia_anonima():
    """
               **API para adoção de animais**

               ### Endpoint:
               POST/ denuncia_anonima

                ### Parâmetros de Entrada (JSON)
                    ```json
                    {
                    "urgencia": "String (obrigatorio) - Urgencia da denuncia",
                    "descricao":"String (obrigatorio) - Descricao da denuncia",
                    "criado_em": "DateTime -   Quando a denuncia foi realizado"
                    }
                    ```

               ### Respostas (JSON):
               * **200 OK:** Denuncia autenticado com sucesso.
                   ```json
                   {
                       "msg": "Denuncia enviada com sucesso"
                   }
                   ```
               * **401 Unauthorized:** credênciais inválidas ou incorretas.
               ```json
               {
                   "msg": "Credênciais"
               }
               ```
               * **404 Bad Request:** Falha operacional ao processar a solicitação.
               ```json
               {
                   "msg": "[Descricao do Erro]"
               }
               ```
           """
    dados = request.get_json()
    descricao = dados.get("descricao")
    urgencia = dados.get("urgencia")
    estado = dados.get("estado")
    cidade = dados.get("cidade")

    banco = SessionLocalExemplo()

    print(descricao, urgencia, estado, cidade)
    if not descricao or not urgencia or not estado or not cidade:
        return jsonify({"msg": "valor não encontrado"}), 400
    try:
        nova_denuncia = Denuncia_anonima(descricao=descricao, urgencia=urgencia, estado=estado, cidade=cidade)
        banco.add(nova_denuncia)
        banco.commit()

        return jsonify({
            "msg": "Denuncia enviada com sucesso",
            "nova_denuncia": nova_denuncia.id
        }), 201
    except SQLAlchemyError as e:
        banco.rollback()
        return jsonify({"Erro": str(e)}), 500


@app.route("/denuncias/<estado>/<cidade>", methods=["GET"])
@app.route("/denuncias/<estado>", methods=["GET"])
@app.route("/denuncias", methods=["GET"])
def listar_denuncia_anonima(estado=None, cidade=None):
    """
               **API para adoção de animais**

               ### Endpoint:
               GET/ denuncia_anonima

                ### Parâmetros de Entrada (JSON)
                    ```json
                    {
                    "urgencia": "String (obrigatorio) - Urgencia da denuncia",
                    "descricao":"String (obrigatorio) - Descricao da denuncia",
                    "criado_em": "DateTime -   Quando a denuncia foi realizado"
                    }
                    ```

               ### Respostas (JSON):
               * **200 OK:** Denuncia autenticado com sucesso.
                   ```json
                   {
                       "msg": "Denuncia enviada com sucesso"
                   }
                   ```
               * **401 Unauthorized:** credênciais inválidas ou incorretas.
               ```json
               {
                   "msg": "Credênciais"
               }
               ```
               * **404 Bad Request:** Falha operacional ao processar a solicitação.
               ```json
               {
                   "msg": "[Descricao do Erro]"
               }
               ```
           """
    db = SessionLocalExemplo()
    try:
        if cidade != None and estado != None:
            sql_denuncia = select(Denuncia_anonima).where(
                and_(Denuncia_anonima.estado == estado, Denuncia_anonima.cidade == cidade)
            )
        elif estado != None:
            sql_denuncia = select(Denuncia_anonima).where(Denuncia_anonima.estado == estado)
        else:
            sql_denuncia = select(Denuncia_anonima)
        result_denuncia = db.execute(sql_denuncia).scalars().all()
        list_denuncia = []
        for denuncia in result_denuncia:
            list_denuncia.append(denuncia.serialize())
        return jsonify(list_denuncia), 200
    except Exception as e:
        db.rollback()
    finally:
        db.close()


@app.route("/denuncia/resolver/<id_denuncia>", methods=["POST"])
def resolver_denuncia_anonima(id_denuncia):
    """
               **API para adoção de animais**

               ### Endpoint:
               POST/ denuncia_anonima

                ### Parâmetros de Entrada (JSON)
                    ```json
                    {
                    "urgencia": "String (obrigatorio) - Urgencia da denuncia",
                    "descricao":"String (obrigatorio) - Descricao da denuncia",
                    "criado_em": "DateTime -   Quando a denuncia foi realizado"
                    }
                    ```

               ### Respostas (JSON):
               * **200 OK:** Denuncia autenticado com sucesso.
                   ```json
                   {
                       "msg": "Denuncia enviada com sucesso"
                   }
                   ```
               * **401 Unauthorized:** credênciais inválidas ou incorretas.
               ```json
               {
                   "msg": "Credênciais"
               }
               ```
               * **404 Bad Request:** Falha operacional ao processar a solicitação.
               ```json
               {
                   "msg": "[Descricao do Erro]"
               }
               ```
           """
    dados = request.get_json()
    id_ong = dados.get("id_ong")
    descricao_acao = dados.get("descricao_acao")

    banco = SessionLocalExemplo()

    if not id_ong:
        return jsonify({"msg": "valor não encontrado"}), 400
    try:
        nova_denuncia = banco.execute(
            select(Denuncia_anonima).where(Denuncia_anonima.id == id_denuncia)).scalar_one_or_none()

        if nova_denuncia.fk_id_ong:
            return jsonify({"msg": "Denúncia já foi resolvida, procure outra denúncia"}), 400
        nova_denuncia.fk_id_ong = id_ong
        nova_denuncia.descricao_acao = descricao_acao
        banco.commit()

        return jsonify({
            "msg": "Denuncia resolvida com sucesso",
        }), 200
    except SQLAlchemyError as e:
        banco.rollback()
        print(f"erro: {e}")
        return jsonify({"msg": "Ocorreu um erro, tente novamente"}), 500
    except Exception as e:
        print(f"erro: {e}")
        return jsonify({"msg": "Ocorreu um erro, tente novamente"}), 500


@app.route("/voluntarios/ong/<id_ong>", methods=["GET"])
def listar_voluntarios_ong(id_ong):
    """
           **API para adoção de animais**

           ### Endpoint:
           GET/ animal

           ### Parãmetros de Entrada (JSON):
           ```json
           {
               "cnpj": "VARCHAR (obrigatório) -  CNPJ da ONG",
               "senha": "VARCHAR (obrigatório) - Senha De acesso da ONG"
           }
           ```

           ### Respostas (JSON):
           * **200 OK:** ONG autenticado com sucesso.
               ```json
               {
                   "msg": "ONG logado com sucesso"
               }
               ```
           * **401 Unauthorized:** credênciais inválidas ou incorretas.
           ```json
           {
               "msg": "Credênciais"
           }
           ```
           * **404 Bad Request:** Falha operacional ao processar a solicitação.
           ```json
           {
               "msg": "[Descricao do Erro]"
           }
           ```
       """
    db = SessionLocalExemplo()
    try:
        sql_voluntario = select(Voluntario, Usuario).join(Usuario, Voluntario.id_usuario == Usuario.id).where(Voluntario.id_ong == id_ong)
        result_voluntario = db.execute(sql_voluntario).fetchall()
        list_voluntario = []
        for voluntario, usuario in result_voluntario:
            list_voluntario.append(voluntario.serialize(usuario.serialize()))
        return jsonify(list_voluntario), 200
    except Exception as e:
        db.rollback()
        print(e)
    finally:
        db.close()

    return jsonify({"erro": "Ocorreu um erro"}), 401

@app.route("/voluntario/ong/<id_ong>", methods=["POST"])
def voluntariar_ong(id_ong):
    """
           **API para adoção de animais**

           ### Endpoint:
           GET/ animal

           ### Parãmetros de Entrada (JSON):
           ```json
           {
               "cnpj": "VARCHAR (obrigatório) -  CNPJ da ONG",
               "senha": "VARCHAR (obrigatório) - Senha De acesso da ONG"
           }
           ```

           ### Respostas (JSON):
           * **200 OK:** ONG autenticado com sucesso.
               ```json
               {
                   "msg": "ONG logado com sucesso"
               }
               ```
           * **401 Unauthorized:** credênciais inválidas ou incorretas.
           ```json
           {
               "msg": "Credênciais"
           }
           ```
           * **404 Bad Request:** Falha operacional ao processar a solicitação.
           ```json
           {
               "msg": "[Descricao do Erro]"
           }
           ```
       """
    dados = request.get_json()
    id_usuario = dados.get('id_usuario')

    db = SessionLocalExemplo()
    try:
        if id_usuario:
            voluntario = Voluntario(id_usuario=id_usuario, id_ong=int(id_ong))
            db.add(voluntario)
            db.commit()
            return jsonify({"msg": "Parabéns você se voluntariou "}), 201
        else:
            return jsonify({"erro": "Usuário não existe"}), 401
    except Exception as e:
        print(str(e))
        return jsonify({"msg": "Ocorreu um erro"}), 500

@app.route("/verificar_email", methods=["POST"])
def verificar_email():
    """
           **API para adoção de animais**

           ### Endpoint:
           GET/ verificar email

           ### Parãmetros de Entrada (JSON):
           ```json
           {
               "email": "String (obrigatório) -  email do usuario",

           ```

           ### Respostas (JSON):
           * **200 OK:** email autenticado com sucesso.
               ```json
               {
                   "msg": "email cadastrado com sucesso"
               }
               ```
           * **401 Unauthorized:** credênciais inválidas ou incorretas.
           ```json
           {
               "msg": "Credênciais"
           }
           ```
           * **404 Bad Request:** Falha operacional ao processar a solicitação.
           ```json
           {
               "msg": "[Descricao do Erro]"
           }
           ```
       """
    db = SessionLocalExemplo()
    dados = request.get_json()
    email = dados.get("email")
    verificar_email = select(Usuario).where(Usuario.email == email)
    exists_email = db.execute(verificar_email).scalar_one_or_none()
    if exists_email:
        flash(f'Email {email} já cadastrado! ', 'danger')
        return jsonify({

            "msg": "Email já existente!",
            "email_existente": True
        })
    else:
        flash(f'Email {email} cadastrado! ', 'sucess')
        return jsonify({
            "msg": "Email cadastrado com sucesso!",
            "email_existente": False
        }), 200


@app.route("/verificar_cnpj", methods=["POST"])
def verificar_cnpj():
    """
           **API para adoção de animais**

           ### Endpoint:
           GET/ verificar cnpj

           ### Parãmetros de Entrada (JSON):
           ```json
           {
               "cnpj": "String (obrigatório) -  cnpj da ong",

           ```

           ### Respostas (JSON):
           * **200 OK:** nome autenticado com sucesso.
               ```json
               {
                   "msg": "cnpj cadastrado com sucesso"
               }
               ```
           * **401 Unauthorized:** credênciais inválidas ou incorretas.
           ```json
           {
               "msg": "Credênciais"
           }
           ```
           * **404 Bad Request:** Falha operacional ao processar a solicitação.
           ```json
           {
               "msg": "[Descricao do Erro]"
           }
           ```
       """
    db = SessionLocalExemplo()
    dados = request.get_json()
    cnpj = dados.get("cnpj")
    cnpj_sql = select(Ong).where(Ong.cnpj == cnpj)
    exists_cnpj = db.execute(cnpj_sql).scalar_one_or_none()
    if exists_cnpj:
        flash(f'CNPJ {cnpj} já cadastrado! ', 'danger')
        return jsonify({

            "msg": "CNPJ já existente!",
            "cnpj_existente": True
        })
    else:
        flash(f'CNPJ {cnpj} cadastrado! ', 'sucess')
        return jsonify({
            "msg": "CNPJ cadastrado com sucesso!",
            "cnpj_existente": False
        })


if __name__ == '__main__':
    app.run(debug=True, port=5002, host='0.0.0.0')
