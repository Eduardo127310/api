let pagina = 1;
let termo = "";


function valor(id) {
    return document.getElementById(id).value;
}


function limpar(...ids) {
    ids.forEach(id => document.getElementById(id).value = "");
}


function mostrarMensagem(texto) {
    document.getElementById("mensagem").textContent = texto;
}


function mostrarStatus(nome) {
    document.getElementById("status").textContent =
        nome ? "Logado como " + nome : "Você não está logado.";
}


// Envia JSON para a API. Se der erro, mostra a mensagem da API e devolve null.
async function enviar(metodo, url, dados) {
    const opcoes = { method: metodo };

    // Só manda corpo quando há dados (o DELETE do logout não precisa)
    if (dados) {
        opcoes.headers = { "Content-Type": "application/json" };
        opcoes.body = JSON.stringify(dados);
    }

    const resposta = await fetch(url, opcoes);
    const resultado = await resposta.json();

    if (!resposta.ok) {
        mostrarMensagem(resultado.erro);
        return null;
    }

    mostrarMensagem(resultado.mensagem);
    return resultado;
}


async function verificarLogin() {
    const resposta = await fetch("/api/sessao");
    const dados = await resposta.json();

    mostrarStatus(resposta.ok ? dados.nome : null);
}


async function cadastrarUsuario() {
    const dados = await enviar("POST", "/api/usuarios", {
        nome: valor("cadastro_nome"),
        email: valor("cadastro_email"),
        senha: valor("cadastro_senha")
    });

    // A senha sai da tela em qualquer caso
    limpar("cadastro_senha");

    if (dados) {
        limpar("cadastro_nome", "cadastro_email");
        mostrarMensagem("Usuário cadastrado! Agora faça o login.");
    }
}


async function entrar() {
    const dados = await enviar("POST", "/api/sessao", {
        email: valor("email"),
        senha: valor("senha")
    });

    limpar("senha");

    if (dados) {
        mostrarStatus(dados.nome);
    }
}


async function sair() {
    const dados = await enviar("DELETE", "/api/sessao");

    if (dados) {
        mostrarStatus(null);
    }
}


async function cadastrarReceita() {
    const dados = await enviar("POST", "/api/receitas", {
        titulo: valor("titulo"),
        descricao: valor("descricao"),
        ingredientes: valor("ingredientes"),
        modo_preparo: valor("modo_preparo")
    });

    if (dados) {
        limpar("titulo", "descricao", "ingredientes", "modo_preparo");

        buscarReceitas(1);
    }
}


async function buscarReceitas(numero, novaBusca = false) {

    if (novaBusca) {
        termo = valor("termo");
    }

    // REST: o termo é um filtro da coleção, por isso vai na query string
    let url = "/api/receitas?page=" + numero;

    if (termo) {
        url += "&busca=" + encodeURIComponent(termo);
    }

    const resposta = await fetch(url);
    const dados = await resposta.json();

    if (!resposta.ok) {
        mostrarMensagem(dados.erro);
        return;
    }

    pagina = dados.pagina;

    document.getElementById("receitas").innerHTML =
        dados.receitas.map(r => `
            <li>
                <b>${escapar(r.titulo)}</b><br>
                ${escapar(r.descricao)}<br>
                Ingredientes: ${escapar(r.ingredientes)}<br>
                Modo de preparo: ${escapar(r.modo_preparo)}<br>
                Autor: <a href="/perfil/${escapar(r.usuario_id)}">${escapar(r.autor)}</a>
            </li>
        `).join("");

    document.getElementById("pagina").textContent =
        "Página " + pagina;

    document.getElementById("anterior").disabled =
        pagina <= 1;

    document.getElementById("proxima").disabled =
        pagina >= dados.paginas;
}


async function buscarUsuarios() {

    const nome = valor("nome");

    if (!nome) return;

    const resposta = await fetch(
        "/api/usuarios?nome=" + encodeURIComponent(nome)
    );

    const dados = await resposta.json();

    if (!resposta.ok) {
        mostrarMensagem(dados.erro);
        return;
    }

    document.getElementById("usuarios").innerHTML =
        dados.map(u => `
            <li>
                <a href="/perfil/${escapar(u.id)}">${escapar(u.nome)}</a>
            </li>
        `).join("");
}


// Com a política de segurança (CSP), não dá mais para usar onclick="..." dentro do HTML.
// Os botões ganham seus eventos aqui.
document.getElementById("botao_cadastrar").addEventListener("click", cadastrarUsuario);
document.getElementById("botao_entrar").addEventListener("click", entrar);
document.getElementById("botao_sair").addEventListener("click", sair);
document.getElementById("botao_cadastrar_receita").addEventListener("click", cadastrarReceita);
document.getElementById("botao_buscar_receitas").addEventListener("click", () => buscarReceitas(1, true));
document.getElementById("botao_buscar_usuarios").addEventListener("click", buscarUsuarios);
document.getElementById("anterior").addEventListener("click", () => buscarReceitas(pagina - 1));
document.getElementById("proxima").addEventListener("click", () => buscarReceitas(pagina + 1));


verificarLogin();
buscarReceitas(1);
