"""Gerenciador de conexão e inicialização do banco SQLite (substitui rusqlite)."""
import os
import sqlite3
from pathlib import Path


class DatabaseManager:
    """Inicializa o SQLite local de forma segura, garantindo criação da pasta de dados."""

    def __init__(self, db_path: str | None = None) -> None:
        if db_path is None:
            pasta_dados = Path(__file__).resolve().parent.parent / "data"
            pasta_dados.mkdir(parents=True, exist_ok=True)
            db_path = str(pasta_dados / "escolhas_do_destino.db")
        elif db_path != ":memory:":
            os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)

        self.db_path = db_path
        self._conn = sqlite3.connect(self.db_path)
        self._inicializar_tabelas()

    @property
    def connection(self) -> sqlite3.Connection:
        return self._conn

    def _inicializar_tabelas(self) -> None:
        cursor = self._conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS personagens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT UNIQUE NOT NULL,
                dados_json TEXT NOT NULL
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS magias_customizadas (
                id TEXT PRIMARY KEY,
                personagem_nome TEXT NOT NULL,
                nome TEXT NOT NULL,
                dados_json TEXT NOT NULL,
                FOREIGN KEY (personagem_nome) REFERENCES personagens(nome) ON DELETE CASCADE
            )
            """
        )
        self._conn.commit()

    def fechar(self) -> None:
        self._conn.close()
