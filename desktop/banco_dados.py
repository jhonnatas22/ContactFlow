"""Camada de armazenamento: toda a comunicação com o SQLite fica aqui."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

from contato import Contato

CAMINHO_PADRAO = Path(__file__).resolve().parent / "database" / "contatos.db"

COLUNAS = ("nome", "telefone", "email", "endereco", "cidade", "estado", "empresa",
           "profissao", "categoria", "observacoes", "favorito", "data_cadastro")


class ErroBancoDados(Exception):
    """Falha ao acessar o banco de dados."""


class BancoDados:
    def __init__(self, caminho=CAMINHO_PADRAO):
        self._caminho = Path(caminho)
        self._criar_tabela()

    @property
    def caminho(self) -> Path:
        return self._caminho

    @contextmanager
    def _conexao(self):
        """Abre a conexão, confirma ou desfaz a transação e sempre fecha."""
        conexao = None
        try:
            self._caminho.parent.mkdir(parents=True, exist_ok=True)
            conexao = sqlite3.connect(self._caminho)
            conexao.row_factory = sqlite3.Row
            with conexao:
                yield conexao
        except (sqlite3.Error, OSError) as erro:
            raise ErroBancoDados(f"Erro no banco de dados: {erro}") from erro
        finally:
            if conexao is not None:
                conexao.close()

    def _criar_tabela(self):
        with self._conexao() as conexao:
            conexao.execute("""
                CREATE TABLE IF NOT EXISTS contatos (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome          TEXT    NOT NULL,
                    telefone      TEXT    NOT NULL,
                    email         TEXT    NOT NULL DEFAULT '',
                    endereco      TEXT    NOT NULL DEFAULT '',
                    cidade        TEXT    NOT NULL DEFAULT '',
                    estado        TEXT    NOT NULL DEFAULT '',
                    empresa       TEXT    NOT NULL DEFAULT '',
                    profissao     TEXT    NOT NULL DEFAULT '',
                    categoria     TEXT    NOT NULL DEFAULT 'Outros',
                    observacoes   TEXT    NOT NULL DEFAULT '',
                    favorito      INTEGER NOT NULL DEFAULT 0,
                    data_cadastro TEXT    NOT NULL
                )
            """)

    # Os valores sempre vão como parâmetros (?), o que evita SQL injection.
    def inserir(self, contato: Contato) -> int:
        dados = contato.para_dict()
        sql = (f"INSERT INTO contatos ({', '.join(COLUNAS)}) "
               f"VALUES ({', '.join('?' * len(COLUNAS))})")
        with self._conexao() as conexao:
            return conexao.execute(sql, [dados[c] for c in COLUNAS]).lastrowid

    def atualizar(self, contato: Contato) -> bool:
        dados = contato.para_dict()
        atribuicoes = ", ".join(f"{c} = ?" for c in COLUNAS)
        with self._conexao() as conexao:
            cursor = conexao.execute(
                f"UPDATE contatos SET {atribuicoes} WHERE id = ?",
                [dados[c] for c in COLUNAS] + [contato.id])
            return cursor.rowcount > 0

    def remover(self, id_contato: int) -> bool:
        with self._conexao() as conexao:
            cursor = conexao.execute("DELETE FROM contatos WHERE id = ?", (id_contato,))
            return cursor.rowcount > 0

    def buscar_por_id(self, id_contato: int):
        with self._conexao() as conexao:
            linha = conexao.execute(
                "SELECT * FROM contatos WHERE id = ?", (id_contato,)).fetchone()
        return Contato.de_dict(linha) if linha else None

    def buscar_todos(self) -> list:
        with self._conexao() as conexao:
            linhas = conexao.execute("SELECT * FROM contatos").fetchall()
        return [Contato.de_dict(linha) for linha in linhas]

    def copiar_para(self, destino) -> None:
        """Gera uma cópia consistente do banco (backup)."""
        destino = Path(destino)
        if destino.resolve() == self._caminho.resolve():
            raise ErroBancoDados("Escolha um arquivo diferente do banco em uso.")
        with self._conexao() as origem:
            try:
                copia = sqlite3.connect(destino)
                try:
                    origem.backup(copia)
                finally:
                    copia.close()
            except sqlite3.Error as erro:
                raise ErroBancoDados(f"Não foi possível criar o backup: {erro}") from erro
