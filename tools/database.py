import sqlite3
import uuid
from pathlib import Path


def get_machine_and_bearing_context(
    reading_id: int,
    db_path: str = "data/maintenance.db",
) -> dict:
    '''Busca os metadados da máquina, rolamentos (BPFO, BPFI, BSF, FTF) e histórico de manutenção'''
    db_file = Path(db_path)
    with sqlite3.connect(db_file) as connect:
        connect.execute("PRAGMA foreign_keys = ON;")

        # 1. Identifica o sensor, a máquina e os dados da leitura via JOIN
        machine_row = connect.execute(
            """
            SELECT l.id_leitura, l.timestamp_leitura, l.status_processamento,
                   s.codigo_sensor, s.modelo AS modelo_sensor,
                   m.codigo_maquina, m.modelo AS modelo_maquina, m.setor
            FROM leitura l
            INNER JOIN sensor s ON l.codigo_sensor = s.codigo_sensor
            INNER JOIN maquina m ON s.codigo_maquina = m.codigo_maquina
            WHERE l.id_leitura = ?;
            """,
            (reading_id,),
        ).fetchone()

        if not machine_row:
            raise ValueError(f"Leitura {reading_id} ou máquina vinculada não encontrada.")

        codigo_maquina = machine_row[5]

        # 2. Busca os rolamentos instalados na máquina e suas frequências de falha
        bearing_rows = connect.execute(
            """
            SELECT id_rolamento, modelo, BPFO, BPFI, BSF, FTF
            FROM rolamento
            WHERE codigo_maquina = ?;
            """,
            (codigo_maquina,),
        ).fetchall()

        bearings = [
            {
                "id_rolamento": r[0],
                "modelo": r[1],
                "BPFO_hz": r[2],
                "BPFI_hz": r[3],
                "BSF_hz": r[4],
                "FTF_hz": r[5],
            }
            for r in bearing_rows
        ]

        # 3. Busca o histórico de intervenções anteriores da máquina
        history_rows = connect.execute(
            """
            SELECT codigo_manutencao, data_manutencao, tipo_intervencao, observacao
            FROM historico_manutencao
            WHERE codigo_maquina = ?
            ORDER BY data_manutencao DESC;
            """,
            (codigo_maquina,),
        ).fetchall()

        history = [
            {
                "codigo_manutencao": h[0],
                "data_manutencao": h[1],
                "tipo_intervencao": h[2],
                "observacao": h[3],
            }
            for h in history_rows
        ]

        return {
            "id_leitura": machine_row[0],
            "timestamp_leitura": machine_row[1],
            "status_processamento": machine_row[2],
            "sensor": {"codigo": machine_row[3], "modelo": machine_row[4]},
            "maquina": {
                "codigo": codigo_maquina,
                "modelo": machine_row[6],
                "setor": machine_row[7],
            },
            "rolamentos": bearings,
            "historico_manutencao": history,
        }


def save_diagnostic_report(
    reading_id: int,
    technical_opinion: str,
    db_path: str = "data/maintenance.db",
) -> dict:
    '''Registra a ordem de serviço na tabela diagnostico e atualiza o status da leitura'''
    db_file = Path(db_path)
    # Garante limite de 100 caracteres definido em VARCHAR(100) do schema
    truncated_opinion = technical_opinion.strip()[:100]
    diag_code = f"DIAG-{reading_id:03d}-{uuid.uuid4().hex[:6].upper()}"

    with sqlite3.connect(db_file) as connect:
        connect.execute("PRAGMA foreign_keys = ON;")

        connect.execute(
            """
            INSERT INTO diagnostico (codigo_diagnostico, id_leitura, parecer_tecnico)
            VALUES (?, ?, ?);
            """,
            (diag_code, reading_id, truncated_opinion),
        )

        connect.execute(
            """
            UPDATE leitura
            SET status_processamento = 'PROCESSADO'
            WHERE id_leitura = ?;
            """,
            (reading_id,),
        )

        connect.commit()

    return {
        "status": "sucesso",
        "codigo_diagnostico": diag_code,
        "id_leitura": reading_id,
        "parecer_salvo": truncated_opinion,
    }