// O número do usuário vem do HTML: <body data-usuario-id="3">
const usuarioId = document.body.dataset.usuarioId;


async function carregarPerfil() {

    const respostaUsuario = await fetch("/api/usuarios/" + usuarioId);
    const usuario = await respostaUsuario.json();

    if (!respostaUsuario.ok) {
        document.getElementById("nome").textContent = usuario.erro;
        return;
    }

    document.getElementById("nome").textContent = usuario.nome;
    document.getElementById("email").textContent = usuario.email;

    // As receitas do usuário são outro recurso: /api/usuarios/<id>/receitas
    const respostaReceitas = await fetch("/api/usuarios/" + usuarioId + "/receitas");
    const receitas = await respostaReceitas.json();

    document.getElementById("receitas").innerHTML =
        receitas.map(r => `
            <li>
                <b>${escapar(r.titulo)}</b><br>
                ${escapar(r.descricao)}<br>
                Ingredientes: ${escapar(r.ingredientes)}<br>
                Modo de preparo: ${escapar(r.modo_preparo)}
            </li>
        `).join("");
}


carregarPerfil();
