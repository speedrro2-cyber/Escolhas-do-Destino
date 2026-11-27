"""Implementação SQLite do contrato IRepositorioMagia."""
import json
from typing import List

from domain.interfaces.contratos import IRepositorioMagia
from domain.models.magia import MagiaModular
from infrastructure.database import DatabaseManager


class SQLiteMagiaRepository(IRepositorioMagia):
    """Persiste o grimório de magias customizadas de cada personagem."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    def salvar(self, personagem_nome: str, magia: MagiaModular) -> None:
        dados_json = json.dumps(magia.to_dict(), ensure_ascii=False)
        cursor = self._db.connection.cursor()
        cursor.execute(
            """
            INSERT INTO magias_customizadas (id, personagem_nome, nome, dados_json)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                nome = excluded.nome,
                dados_json = excluded.dados_json
            """,
            (magia.id, personagem_nome, magia.nome, dados_json),
        )
        self._db.connection.commit()

    def listar_por_personagem(self, personagem_nome: str) -> List[MagiaModular]:
        cursor = self._db.connection.cursor()
        cursor.execute(
            "SELECT dados_json FROM magias_customizadas WHERE personagem_nome = ? ORDER BY nome ASC",
            (personagem_nome,),
        )
        return [MagiaModular.from_dict(json.loads(r[0])) for r in cursor.fetchall()]

    def deletar(self, magia_id: str) -> bool:
        cursor = self._db.connection.cursor()
        cursor.execute("DELETE FROM magias_customizadas WHERE id = ?", (magia_id,))
        self._db.connection.commit()
        return cursor.rowcount > 0
