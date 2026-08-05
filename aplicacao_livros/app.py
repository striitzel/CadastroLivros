from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "biblioteca-secreta"
DB_PATH = Path(__file__).parent / "livros.db"


def conectar():
    conexao = sqlite3.connect(DB_PATH)
    conexao.row_factory = sqlite3.Row
    return conexao


def criar_banco():
    with conectar() as conexao:
        conexao.execute("""
            CREATE TABLE IF NOT EXISTS livros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                autor TEXT NOT NULL,
                categoria TEXT NOT NULL,
                ano INTEGER,
                isbn TEXT,
                quantidade INTEGER NOT NULL DEFAULT 1,
                data_cadastro DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)


@app.route("/")
def index():
    busca = request.args.get("busca", "").strip()

    with conectar() as conexao:
        if busca:
            livros = conexao.execute("""
                SELECT * FROM livros
                WHERE titulo LIKE ?
                   OR autor LIKE ?
                   OR categoria LIKE ?
                   OR isbn LIKE ?
                ORDER BY titulo
            """, tuple([f"%{busca}%"] * 4)).fetchall()
        else:
            livros = conexao.execute(
                "SELECT * FROM livros ORDER BY titulo"
            ).fetchall()

        total = conexao.execute(
            "SELECT COUNT(*) AS total FROM livros"
        ).fetchone()["total"]

        exemplares = conexao.execute(
            "SELECT COALESCE(SUM(quantidade), 0) AS total FROM livros"
        ).fetchone()["total"]

    return render_template(
        "index.html",
        livros=livros,
        busca=busca,
        total=total,
        exemplares=exemplares
    )


@app.route("/cadastrar", methods=["POST"])
def cadastrar():
    titulo = request.form.get("titulo", "").strip()
    autor = request.form.get("autor", "").strip()
    categoria = request.form.get("categoria", "").strip()
    ano = request.form.get("ano", "").strip()
    isbn = request.form.get("isbn", "").strip()
    quantidade = request.form.get("quantidade", "1").strip()

    if not titulo or not autor or not categoria:
        flash("Preencha os campos obrigatórios.", "erro")
        return redirect(url_for("index"))

    try:
        ano_valor = int(ano) if ano else None
        quantidade_valor = max(1, int(quantidade))
    except ValueError:
        flash("Ano e quantidade devem conter números válidos.", "erro")
        return redirect(url_for("index"))

    with conectar() as conexao:
        conexao.execute("""
            INSERT INTO livros
            (titulo, autor, categoria, ano, isbn, quantidade)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (titulo, autor, categoria, ano_valor, isbn, quantidade_valor))

    flash("Livro cadastrado com sucesso!", "sucesso")
    return redirect(url_for("index"))


@app.route("/editar/<int:livro_id>", methods=["GET", "POST"])
def editar(livro_id):
    with conectar() as conexao:
        livro = conexao.execute(
            "SELECT * FROM livros WHERE id = ?", (livro_id,)
        ).fetchone()

        if not livro:
            flash("Livro não encontrado.", "erro")
            return redirect(url_for("index"))

        if request.method == "POST":
            titulo = request.form.get("titulo", "").strip()
            autor = request.form.get("autor", "").strip()
            categoria = request.form.get("categoria", "").strip()
            ano = request.form.get("ano", "").strip()
            isbn = request.form.get("isbn", "").strip()
            quantidade = request.form.get("quantidade", "1").strip()

            if not titulo or not autor or not categoria:
                flash("Preencha os campos obrigatórios.", "erro")
                return redirect(url_for("editar", livro_id=livro_id))

            try:
                ano_valor = int(ano) if ano else None
                quantidade_valor = max(1, int(quantidade))
            except ValueError:
                flash("Ano e quantidade devem conter números válidos.", "erro")
                return redirect(url_for("editar", livro_id=livro_id))

            conexao.execute("""
                UPDATE livros
                SET titulo = ?, autor = ?, categoria = ?,
                    ano = ?, isbn = ?, quantidade = ?
                WHERE id = ?
            """, (
                titulo, autor, categoria, ano_valor,
                isbn, quantidade_valor, livro_id
            ))

            flash("Livro atualizado com sucesso!", "sucesso")
            return redirect(url_for("index"))

    return render_template("editar.html", livro=livro)


@app.route("/excluir/<int:livro_id>", methods=["POST"])
def excluir(livro_id):
    with conectar() as conexao:
        conexao.execute("DELETE FROM livros WHERE id = ?", (livro_id,))

    flash("Livro excluído com sucesso!", "sucesso")
    return redirect(url_for("index"))


if __name__ == "__main__":
    criar_banco()
    app.run(debug=True)
