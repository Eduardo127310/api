from flask import Blueprint, jsonify, request, session
from models import receita_model
from utils.limitador import limitar
from utils.validacao import validar_texto, validar_pagina, validar_busca

receitas = Blueprint("receitas", __name__)

# Campos da receita: nome no JSON -> (nome para a mensagem, mínimo, máximo, várias linhas?)
CAMPOS = {
    "titulo": ("título", 3, 150, False),
    "descricao": ("descrição", 5, 255, False),
    "ingredientes": ("ingredientes", 3, 2000, True),
    "modo_preparo": ("modo de preparo", 5, 2000, True),
}


# GET /api/receitas?busca=bolo&page=2
# No padrão REST, o termo de busca é um filtro da coleção e vai na query string.
# Antes era /api/receitas/busca/bolo, que tratava "busca" como se fosse um recurso.
@receitas.route("/api/receitas")
def listar():
    termo, erro_busca = validar_busca(request.args.get("busca"), "busca")
    pagina, erro_pagina = validar_pagina(request.args.get("page"))

    erros = [erro for erro in (erro_busca, erro_pagina) if erro]

    if erros:
        return jsonify(erro=" ".join(erros)), 400

    resultado, total = receita_model.listar(termo, pagina)

    return jsonify(
        receitas=resultado,
        pagina=pagina,
        paginas=(total + 4) // 5
    )


# GET /api/receitas/3: uma receita específica
@receitas.route("/api/receitas/<int:receita_id>")
def buscar(receita_id):
    receita = receita_model.buscar(receita_id)

    if not receita:
        return jsonify(erro="Receita não encontrada."), 404

    return jsonify(receita[0])


# POST /api/receitas: só para usuário logado
@receitas.route("/api/receitas", methods=["POST"])
@limitar(10, 60)  # no máximo 10 receitas por minuto por IP
def inserir():
    # Controle de permissão
    if "usuario_id" not in session:
        return jsonify(erro="Faça login para cadastrar receitas."), 401

    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify(erro="Envie os dados da receita em JSON."), 400

    # Validação dos campos
    receita = {}
    erros = []

    for campo, (rotulo, minimo, maximo, varias_linhas) in CAMPOS.items():
        valor, erro = validar_texto(dados.get(campo), rotulo, minimo, maximo, varias_linhas)

        if erro:
            erros.append(erro)
        else:
            receita[campo] = valor

    if erros:
        return jsonify(erro=" ".join(erros)), 400

    # O autor vem da sessão, e não do JSON enviado
    novo_id = receita_model.inserir(receita, session["usuario_id"])

    # 201 Created, com o endereço da receita criada no cabeçalho Location
    return (
        jsonify(mensagem="Receita cadastrada com sucesso.", id=novo_id),
        201,
        {"Location": f"/api/receitas/{novo_id}"}
    )
