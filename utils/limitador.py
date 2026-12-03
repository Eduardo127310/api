import time
from functools import wraps
from threading import Lock

from flask import jsonify, request

# Rate limiter (limitador de requisições): protege contra força bruta no login,
# criação de contas em massa e sobrecarga do servidor.
#
# Cada IP pode fazer no máximo N requisições dentro de uma janela de tempo.
# Passou disso, a API responde 429 (Too Many Requests) até a janela liberar.
#
# Atenção: o controle fica na memória de um único processo. Para vários servidores
# o certo é guardar a contagem num Redis (a biblioteca Flask-Limiter faz isso).

JANELA_MAXIMA = 3600  # em segundos: a maior janela usada em toda a API

acessos = {}          # (regra, ip) -> horários das requisições recentes
trava = Lock()        # o Flask atende várias requisições ao mesmo tempo


def verificar(regra, maximo, segundos):
    # Devolve 0 se pode passar, ou quantos segundos faltam para poder tentar de novo.
    # request.remote_addr é o IP de quem conectou. Não usamos X-Forwarded-For porque
    # qualquer cliente consegue inventar esse cabeçalho e fugir do limite.
    chave = (regra, request.remote_addr)
    agora = time.monotonic()

    with trava:
        recentes = [h for h in acessos.get(chave, []) if agora - h < segundos]

        if len(recentes) >= maximo:
            acessos[chave] = recentes
            return int(segundos - (agora - recentes[0])) + 1

        recentes.append(agora)
        acessos[chave] = recentes

        limpar(agora)

    return 0


def limpar(agora):
    # Sem isso o dicionário cresceria para sempre, uma entrada por IP já visto
    if len(acessos) < 10000:
        return

    for chave in list(acessos):
        if not acessos[chave] or agora - acessos[chave][-1] > JANELA_MAXIMA:
            del acessos[chave]


def resposta_429(espera):
    resposta = jsonify(erro="Muitas requisições. Tente novamente em alguns instantes.")
    resposta.status_code = 429
    resposta.headers["Retry-After"] = str(espera)  # diz ao cliente quando tentar de novo

    return resposta


def limitar(maximo, segundos):
    # Decorator para limites específicos de uma rota. Exemplo: @limitar(5, 60)
    def decorador(funcao):
        @wraps(funcao)
        def interna(*args, **kwargs):
            # request.endpoint (ex.: "login.entrar") separa o contador de cada rota
            espera = verificar(request.endpoint, maximo, segundos)

            if espera:
                return resposta_429(espera)

            return funcao(*args, **kwargs)

        return interna

    return decorador


def limite_geral(maximo, segundos):
    # Limite que vale para todas as rotas (usado no before_request do app.py).
    # Devolve None quando pode passar: assim o Flask segue para a rota normalmente.
    espera = verificar("geral", maximo, segundos)

    if espera:
        return resposta_429(espera)

    return None
