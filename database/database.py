import os

import mysql.connector


# Os dados de conexão podem vir de variáveis de ambiente (para não ficarem no código).
# Se não existirem, valem os padrões abaixo, que servem para rodar na máquina local.
def conectar():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "api_receitas")
    )


# Segurança (SQL Injection): os valores NUNCA são concatenados no SQL.
# Eles vão separados, em "parametros", e o conector se encarrega de escapá-los.

# Usada para SELECT: devolve as linhas encontradas
def consultar(sql, parametros=()):
    conexao = conectar()

    try:
        cursor = conexao.cursor(dictionary=True)
        cursor.execute(sql, parametros)

        return cursor.fetchall()
    finally:
        # o finally fecha a conexão mesmo quando acontece um erro
        conexao.close()


# Usada para INSERT: grava no banco (commit) e devolve o id criado
def executar(sql, parametros=()):
    conexao = conectar()

    try:
        cursor = conexao.cursor()
        cursor.execute(sql, parametros)
        conexao.commit()

        return cursor.lastrowid
    finally:
        conexao.close()


# No LIKE, os símbolos % e _ são curingas. Se o usuário digitar apenas "%", a busca
# devolveria o banco inteiro. Esta função transforma os curingas em texto comum.
# O "!" é o caractere de escape, e o SQL precisa trazer: LIKE %s ESCAPE '!'
def escapar_like(texto):
    return (texto.replace("!", "!!")
                 .replace("%", "!%")
                 .replace("_", "!_"))
