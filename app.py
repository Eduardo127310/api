import os
import secrets

from flask import Flask, render_template, jsonify
from controllers.receita_controller import receitas
from controllers.usuario_controller import usuarios
from controllers.login_controller import login
from utils.limitador import limite_geral

app = Flask(__name__)

# Segurança da sessão de login
# A chave que assina o cookie vem da variável de ambiente SECRET_KEY (assim o login
# continua valendo depois de reiniciar o servidor). Sem ela, gera uma chave aleatória.
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_HTTPONLY"] = True   # o JavaScript não consegue ler o cookie
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"  # outro site não consegue usar o cookie (CSRF)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024   # corpo da requisição de no máximo 64 KB

app.register_blueprint(receitas)
app.register_blueprint(usuarios)
app.register_blueprint(login)


# Rate limiter geral: vale para TODAS as rotas, inclusive as de consulta (GET).
# As rotas sensíveis (login, cadastro, nova receita) ainda têm limites próprios mais rígidos.
@app.before_request
def limitar_todas_as_rotas():
    return limite_geral(200, 60)  # no máximo 200 requisições por minuto por IP


# Cabeçalhos de segurança enviados em todas as respostas
@app.after_request
def cabecalhos_de_seguranca(resposta):
    # CSP (XSS): o navegador só executa scripts vindos do próprio site.
    # Scripts injetados no HTML (inline) e de outros domínios são bloqueados.
    resposta.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "object-src 'none'; "
        "base-uri 'self'; "
        "form-action 'self'; "
        "frame-ancestors 'none'"
    )
    resposta.headers["X-Content-Type-Options"] = "nosniff"  # não "adivinha" o tipo do arquivo
    resposta.headers["X-Frame-Options"] = "DENY"            # a página não abre dentro de iframe
    resposta.headers["Referrer-Policy"] = "same-origin"     # não vaza a URL para outros sites

    return resposta


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/perfil/<int:usuario_id>")
def perfil(usuario_id):
    return render_template("perfil.html", usuario_id=usuario_id)


# Erros sempre respondidos em JSON, sem mostrar detalhes internos
@app.errorhandler(404)
def nao_encontrado(erro):
    return jsonify(erro="Recurso não encontrado."), 404


@app.errorhandler(405)
def metodo_nao_permitido(erro):
    return jsonify(erro="Método não permitido nesta rota."), 405


@app.errorhandler(413)
def corpo_muito_grande(erro):
    return jsonify(erro="Os dados enviados são grandes demais."), 413


@app.errorhandler(500)
def erro_interno(erro):
    return jsonify(erro="Erro interno no servidor."), 500


if __name__ == "__main__":
    # debug desligado: o modo debug mostra o código e os erros para qualquer visitante
    app.run(debug=False)
