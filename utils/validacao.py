import re
import unicodedata

# Funções de validação usadas pelos controllers.
# Padrão de todas: devolvem o valor limpo e a mensagem de erro (erro é None se estiver tudo certo).

REGEX_EMAIL = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$")

TAMANHO_MAXIMO_SENHA = 128   # evita que alguém mande uma senha gigante só para travar o servidor
ULTIMA_PAGINA = 100000


def tem_caractere_de_controle(texto, permite_quebra_de_linha):
    # Caracteres de controle (categoria "Cc") são invisíveis, como o byte nulo.
    # Nos campos de várias linhas só a quebra de linha e o tab são aceitos.
    for letra in texto:
        if unicodedata.category(letra) != "Cc":
            continue
        if permite_quebra_de_linha and letra in "\n\r\t":
            continue
        return True

    return False


def validar_texto(valor, rotulo, minimo, maximo, varias_linhas=False):
    # Campo que nem foi enviado
    if valor is None:
        return None, f"O campo {rotulo} é obrigatório."

    # Tem que ser texto: sem isso, um número ou uma lista enviados no JSON passariam batido
    if not isinstance(valor, str):
        return None, f"O campo {rotulo} deve ser um texto."

    texto = valor.strip()

    if not texto:
        return None, f"O campo {rotulo} é obrigatório."

    if len(texto) < minimo:
        return None, f"O campo {rotulo} deve ter no mínimo {minimo} caracteres."

    if len(texto) > maximo:
        return None, f"O campo {rotulo} deve ter no máximo {maximo} caracteres."

    if tem_caractere_de_controle(texto, varias_linhas):
        return None, f"O campo {rotulo} tem caracteres inválidos."

    return texto, None


def validar_email(valor):
    email, erro = validar_texto(valor, "e-mail", 6, 150)

    if erro:
        return None, erro

    if not REGEX_EMAIL.match(email):
        return None, "Informe um e-mail válido."

    # O e-mail é salvo em minúsculas para "Ana@email.com" e "ana@email.com" serem o mesmo
    return email.lower(), None


def validar_senha(valor, nova=False):
    # A senha não passa por strip(): espaços no começo ou no fim fazem parte dela
    if valor is None or valor == "":
        return "O campo senha é obrigatório."

    if not isinstance(valor, str):
        return "O campo senha deve ser um texto."

    if len(valor) > TAMANHO_MAXIMO_SENHA:
        return f"O campo senha deve ter no máximo {TAMANHO_MAXIMO_SENHA} caracteres."

    # No login só conferimos o formato. As regras abaixo valem apenas para senhas novas.
    if not nova:
        return None

    if len(valor) < 8:
        return "A senha deve ter no mínimo 8 caracteres."

    if not any(letra.isalpha() for letra in valor) or not any(letra.isdigit() for letra in valor):
        return "A senha deve ter pelo menos uma letra e um número."

    return None


def validar_pagina(valor):
    # Aceita só dígitos de 0 a 9. Antes, "?page=abc" virava página 1 sem avisar ninguém.
    if valor is None:
        return 1, None

    if not re.fullmatch(r"[0-9]{1,6}", valor) or not 1 <= int(valor) <= ULTIMA_PAGINA:
        return None, f"O parâmetro page deve ser um número inteiro de 1 a {ULTIMA_PAGINA}."

    return int(valor), None


def validar_busca(valor, rotulo):
    # Termo de busca é opcional: sem ele a rota lista tudo
    if valor is None or not valor.strip():
        return "", None

    texto = valor.strip()

    if len(texto) > 100:
        return None, f"O parâmetro {rotulo} deve ter no máximo 100 caracteres."

    if tem_caractere_de_controle(texto, False):
        return None, f"O parâmetro {rotulo} tem caracteres inválidos."

    return texto, None
