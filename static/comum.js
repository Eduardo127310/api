// Segurança (XSS): troca os caracteres especiais do HTML por texto comum.
// Tudo que veio do banco passa por aqui antes de entrar na página,
// então "<script>" aparece escrito na tela em vez de ser executado.
function escapar(texto) {
    return String(texto)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}
