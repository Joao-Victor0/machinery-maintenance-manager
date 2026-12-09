import sqlite3
from agents.coordinator import create_maintenance_coordinator

def is_reading_pending(reading_id: int, db_path: str = "data/maintenance.db") -> tuple[bool, str]:
    '''Evita gastar cota da API caso o ID não exista ou já tenha sido processado'''
    with sqlite3.connect(db_path) as conn:
        row = conn.execute(
            """ SELECT status_processamento, caminho_arquivo 
                FROM leitura 
                WHERE id_leitura = ?""",
            (reading_id,),
        ).fetchone()

    if not row:
        return False, f"Leitura id_leitura={reading_id} não encontrada no banco."
    if row[0] != "PENDENTE":
        return False, f"Leitura id_leitura={reading_id} ({row[1]}) já está com status '{row[0]}'."
    return True, row[1]


def main() -> None:
    reading_id = 1  # Altere aqui o ID da leitura pendente que deseja diagnosticar

    peading, info = is_reading_pending(reading_id)
    if not peading:
        print(f"[AVISO] {info}")
        return

    print(f"Iniciando diagnóstico preditivo para id_leitura={reading_id} ({info})...\n")
    coordinator = create_maintenance_coordinator()
    coordinator.print_response(
        f"Inicie o fluxo completo de diagnóstico preditivo para a leitura de telemetria id_leitura={reading_id}.",
        stream=True,
    )


if __name__ == "__main__":
    main()