"""Implementação SQLite do contrato IRepositorioPersonagem."""
import json
from typing import List, Optional

from domain.interfaces.contratos import IRepositorioPersonagem
from domain.models.personagem import Personagem
from infrastructure.database import DatabaseManager


class SQLitePersonagemRepository(IRepositorioPersonagem):
    """Salva e carrega fichas completas de personagem em JSON dentro do SQLite."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    def salvar(self, personagem: Personagem) -> str:
        dados_json = json.dumps(personagem.to_dict(), ensure_ascii=False)
        cursor = self._db.connection.cursor()
        cursor.execute(
            """
            INSERT INTO personagens (nome, dados_json)
            VALUES (?, ?)
            ON CONFLICT(nome) DO UPDATE SET dados_json = excluded.dados_json
            """,
            (personagem.nome, dados_json),
        )
        self._db.connection.commit()
        return f"Ficha '{personagem.nome}' salva com sucesso."

    def carregar(self, nome: str) -> Optional[Personagem]:
        cursor = self._db.connection.cursor()
        cursor.execute("SELECT dados_json FROM personagens WHERE nome = ?", (nome,))
        row = cursor.fetchone()
        if not row:
            return None
        return Personagem.from_dict(json.loads(row[0]))

    def listar_nomes(self) -> List[str]:
        cursor = self._db.connection.cursor()
        cursor.execute("SELECT nome FROM personagens ORDER BY nome ASC")
        return [r[0] for r in cursor.fetchall()]

    def deletar(self, nome: str) -> bool:
        cursor = self._db.connection.cursor()
        cursor.execute("DELETE FROM personagens WHERE nome = ?", (nome,))
        self._db.connection.commit()
        return cursor.rowcount > 0
