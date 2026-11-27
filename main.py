"""Ponto de entrada (Composition Root) do Sistema de Fichas Automáticas Johann."""
from infrastructure.database import DatabaseManager
from infrastructure.repositories.sqlite_personagem_repo import SQLitePersonagemRepository
from infrastructure.repositories.sqlite_magia_repo import SQLiteMagiaRepository
from services.motor_magia import MotorMagia, MotorCorrupcao
from services.motor_rolagem import MotorResolucao
from ui.app_johann import AplicacaoJohann


def main() -> None:
    # Injeção de Dependências (Clean Architecture)
    db = DatabaseManager()
    repo_personagem = SQLitePersonagemRepository(db)
    repo_magia = SQLiteMagiaRepository(db)
    motor_rolagem = MotorResolucao()
    motor_magia = MotorMagia(motor_rolagem=motor_rolagem, motor_corrupcao=MotorCorrupcao())

    app = AplicacaoJohann(
        repo_personagem=repo_personagem,
        repo_magia=repo_magia,
        motor_rolagem=motor_rolagem,
        motor_magia=motor_magia,
    )
    try:
        app.mainloop()
    finally:
        db.fechar()


if __name__ == "__main__":
    main()
