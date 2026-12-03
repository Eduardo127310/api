from flask import Blueprint, jsonify, request
from mysql.connector import IntegrityError
from werkzeug.security import generate_password_hash
from models import usuario_model, receita_model
from utils.limitador import limitar
from utils.validacao import validar_texto, validar_email, validar_senha, validar_busca

usuarios = Blueprint("usuarios", __name__)

# Rotas de usuários (padrão REST: o substantivo no plural e o verbo HTTP dizem a ação):
#   POST /api/usuarios                  -> cadastra um usuário
#   GET  /api/usuarios?nome=ana         -> busca usuários por nome
#   GET  /api/usuarios/1                -> dados de um usuário
#   GET  /api/usuarios/1/receitas       -> receitas desse usuário


# POST /api/usuarios: cadastro
@usuarios.route("/api/usuarios", methods=["POST"])
@limitar(10, 3600)  # no máximo 10 cadastros por hora por IP (evita criar contas em massa)
def cadastrar():
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify(erro="Envie nome, e-mail e senha em JSON."), 400

    # Validação dos campos
    nome, erro_nome = validar_texto(dados.get("nome"), "nome", 2, 100)
    email, erro_email = validar_email(dados.get("email"))
    senha = dados.get("senha")
    erro_senha = validar_senha(senha, nova=True)

    erros = [erro for erro in (erro_nome, erro_email, erro_senha) if erro]

    if erros:
        return jsonify(erro=" ".join(erros)), 400

    # 409 Conflict: já existe um usuário com esse e-mail
    if usuario_model.buscar_por_email(email):
        return jsonify(erro="Já existe um usuário com este e-mail."), 409

    # Só o hash é salvo no banco, a senha em si nunca
    try:
        novo_id = usuario_model.inserir(nome, email, generate_password_hash(senha))
    except IntegrityError:
        # Dois cadastros iguais ao mesmo tempo: o UNIQUE do banco barra o segundo
        return jsonify(erro="Já existe um usuário com este e-mail."), 409

    # 201 Created, com o endereço do novo usuário no cabeçalho Location
    return (
        jsonify(mensagem="Usuário cadastrado com sucesso.", id=novo_id),
        201,
        {"Location": f"/api/usuarios/{novo_id}"}
    )


# GET /api/usuarios?nome=ana
@usuarios.route("/api/usuarios")
def listar():
    nome, erro = validar_busca(request.args.get("nome"), "nome")

    if erro:
        return jsonify(erro=erro), 400

    return jsonify(usuario_model.listar(nome))


# GET /api/usuarios/1
@usuarios.route("/api/usuarios/<int:usuario_id>")
def buscar(usuario_id):
    usuario = usuario_model.buscar(usuario_id)

    if not usuario:
        return jsonify(erro="Usuário não encontrado."), 404

    return jsonify(usuario[0])


# GET /api/usuarios/1/receitas: as receitas são um recurso "dentro" do usuário
@usuarios.route("/api/usuarios/<int:usuario_id>/receitas")
def listar_receitas(usuario_id):
    if not usuario_model.buscar(usuario_id):
        return jsonify(erro="Usuário não encontrado."), 404

    return jsonify(receita_model.listar_por_usuario(usuario_id))
