from flask import Blueprint, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash
from models import usuario_model
from utils.limitador import limitar
from utils.validacao import validar_texto, validar_senha

login = Blueprint("login", __name__)

# No padrão REST, o login é tratado como o recurso "sessão":
#   POST   /api/sessao -> faz login (cria a sessão)
#   GET    /api/sessao -> mostra quem está logado
#   DELETE /api/sessao -> faz logout (apaga a sessão)

# Hash de uma senha qualquer. É usado quando o e-mail não existe, para o servidor
# gastar o mesmo tempo nos dois casos. Assim ninguém descobre quais e-mails existem
# medindo o tempo da resposta.
HASH_FALSO = generate_password_hash("senha-falsa-so-para-gastar-tempo")


@login.route("/api/sessao", methods=["POST"])
@limitar(5, 60)  # no máximo 5 tentativas por minuto por IP (freia ataque de força bruta)
def entrar():
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify(erro="Envie e-mail e senha em JSON."), 400

    email, erro_email = validar_texto(dados.get("email"), "e-mail", 1, 150)
    senha = dados.get("senha")
    erro_senha = validar_senha(senha)

    erros = [erro for erro in (erro_email, erro_senha) if erro]

    if erros:
        return jsonify(erro=" ".join(erros)), 400

    usuario = usuario_model.buscar_por_email(email.lower())

    # Compara a senha digitada com o hash salvo no banco.
    # A mensagem é a mesma nos dois casos para não revelar quais e-mails existem.
    hash_salvo = usuario[0]["senha"] if usuario else HASH_FALSO
    senha_correta = check_password_hash(hash_salvo, senha)

    if not usuario or not senha_correta:
        return jsonify(erro="E-mail ou senha inválidos."), 401

    session.clear()
    session["usuario_id"] = usuario[0]["id"]
    session["nome"] = usuario[0]["nome"]

    return jsonify(mensagem="Login realizado com sucesso.", nome=usuario[0]["nome"])


@login.route("/api/sessao")
def usuario_logado():
    if "usuario_id" not in session:
        return jsonify(erro="Nenhum usuário logado."), 401

    return jsonify(id=session["usuario_id"], nome=session["nome"])


@login.route("/api/sessao", methods=["DELETE"])
def sair():
    session.clear()

    return jsonify(mensagem="Logout realizado com sucesso.")
