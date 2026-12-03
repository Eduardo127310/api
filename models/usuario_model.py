from database.database import consultar, executar, escapar_like


# Nunca selecionamos a coluna "senha" nas rotas públicas
def listar(nome):
    return consultar(
        "SELECT id, nome FROM usuarios WHERE nome LIKE %s ESCAPE '!' ORDER BY nome LIMIT 50",
        ("%" + escapar_like(nome) + "%",)
    )


# O e-mail não é devolvido: o perfil é público e o e-mail é um dado pessoal
def buscar(usuario_id):
    return consultar(
        "SELECT id, nome FROM usuarios WHERE id = %s",
        (usuario_id,)
    )


# Usada no login e no cadastro (para ver se o e-mail já existe).
# Devolve o hash da senha, por isso o resultado nunca vai direto para a resposta da API.
def buscar_por_email(email):
    return consultar(
        "SELECT id, nome, senha FROM usuarios WHERE email = %s",
        (email,)
    )


# Recebe o HASH da senha, nunca a senha pura
def inserir(nome, email, senha_hash):
    return executar(
        "INSERT INTO usuarios (nome, email, senha) VALUES (%s, %s, %s)",
        (nome, email, senha_hash)
    )
