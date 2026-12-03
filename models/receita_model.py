from database.database import consultar, executar, escapar_like


def listar(termo, pagina):
    busca = "%" + escapar_like(termo) + "%"
    parametros = (busca, busca, busca)

    condicao = """
        WHERE titulo LIKE %s ESCAPE '!'
        OR ingredientes LIKE %s ESCAPE '!'
        OR descricao LIKE %s ESCAPE '!'
    """

    total = consultar(
        "SELECT COUNT(*) AS total FROM receitas " + condicao,
        parametros
    )[0]["total"]

    # DESC: as receitas mais novas aparecem primeiro
    receitas = consultar("""
        SELECT r.*, u.nome AS autor
        FROM receitas r
        JOIN usuarios u ON u.id = r.usuario_id
    """ + condicao + """
        ORDER BY r.id DESC
        LIMIT 5 OFFSET %s
    """, parametros + ((pagina - 1) * 5,))

    return receitas, total


def buscar(receita_id):
    return consultar("""
        SELECT r.*, u.nome AS autor
        FROM receitas r
        JOIN usuarios u ON u.id = r.usuario_id
        WHERE r.id = %s
    """, (receita_id,))


def listar_por_usuario(usuario_id):
    return consultar(
        "SELECT * FROM receitas WHERE usuario_id = %s ORDER BY id DESC",
        (usuario_id,)
    )


def inserir(receita, usuario_id):
    return executar("""
        INSERT INTO receitas (titulo, descricao, ingredientes, modo_preparo, usuario_id)
        VALUES (%s, %s, %s, %s, %s)
    """, (
        receita["titulo"],
        receita["descricao"],
        receita["ingredientes"],
        receita["modo_preparo"],
        usuario_id
    ))
