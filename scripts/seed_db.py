import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

# Frequência de rotação do eixo para condição de carga de 1 HP (1772 RPM)
SHAFT_RPM = 1772.0
SHAFT_FREQ_HZ = SHAFT_RPM / 60.0 #29.533 Hz


def compute_bearing_frequencies(
        bearing_model: str, shaft_freq_hz: float
) -> tuple[float, float, float, float]:
    '''Calcula as frequências características de defeito (BPFO, BPFI, BSF, FTF) em Hz.'''
    multpliers = {
        "SKF 6205-2RS JEM": (3.5848, 5.4152, 2.3567, 0.3983), #lado de acionamento
        "SKF 6203-2RS JEM": (3.0530, 4.9469, 1.9937, 0.3817), #lado do ventilador
    }

    if bearing_model not in multpliers:
        raise ValueError(f'Modelo do rolamento desconhecido: {bearing_model}')

    bpfo_m, bpfi_m, bsf_m, ftf_m = multpliers[bearing_model]
    return (
        round(bpfo_m * shaft_freq_hz, 2),
        round(bpfi_m * shaft_freq_hz, 2),
        round(bsf_m * shaft_freq_hz, 2),
        round(ftf_m * shaft_freq_hz, 2),
    )


def seed_database(
        db_path: str = "data/maintenance.db",
        signals_dir: str = "data/signals",
) -> None:
    '''Popula o banco maintenance.db seguindo a bancada CWRU'''
    db_file = Path(db_path)
    signals_path = Path(signals_dir)

    if not db_file.exists():
        raise FileNotFoundError(
            f"Banco de dados não encontrado em {db_file}. Execute init_db.py primeiro."
        )

    mat_files = sorted(signals_path.glob("*.mat"))
    if not mat_files:
        raise FileNotFoundError(
            f"Nenhum arquivo .mat encontrado em {signals_path.resolve()}."
        )

    with sqlite3.connect(db_file) as connect:
        # Ativa a integridade referencial para a conexão atual
        connect.execute("PRAGMA foreign_keys = ON;")

        # Tabela Máquina (cadastro da bancada de ensaios)
        machine_code = "CWRU-REL-2HP-01"
        connect.execute(
            """
            INSERT OR IGNORE INTO maquina(codigo_maquina, modelo, setor)
            VALUES (?, ?, ?);
            """,
            (machine_code, "Reliance Eletric 2HP", "Banca de Ensaios")
        )

        # Tabela Rolamento (acionamento e ventilador)
        bearing_models = ["SKF 6205-2RS JEM", "SKF 6203-2RS JEM"]
        for model in bearing_models:
            exists = connect.execute(
                """
                SELECT 1
                FROM rolamento
                WHERE codigo_maquina = ? AND modelo = ?;
                """,
                (machine_code, model)
            ).fetchone() #retorna uma tupla a partir de cursor

            if not exists:
                bpfo, bpfi, bsf, ftf = compute_bearing_frequencies(model, SHAFT_FREQ_HZ)
                connect.execute(
                    """
                    INSERT INTO rolamento(codigo_maquina, modelo, BPFO, BPFI, BSF, FTF)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (machine_code, model, bpfo, bpfi, bsf, ftf)
                )

        # Tabela Sensor (acelerômetros instalados na bancada: DE, FE e BA)
        sensors = [
            ("SENSOR-DE-ACC", machine_code, "Acelerometro Drive-End (DE - 12h)"),
            ("SENSOR-FE-ACC", machine_code, "Acelerometro Fan-End (FE - 12h)"),
            ("SENSOR-BA-ACC", machine_code, "Acelerometro Base (BA)"),
        ]
        connect.executemany(
            """
            INSERT OR IGNORE INTO sensor (codigo_sensor, codigo_maquina, modelo)
            VALUES (?, ?, ?)
            """,
            sensors
        )

        # Tabela Leitura (alimentada pelos .mat de data/signals/)
        base_time = datetime(2026, 11, 29, 8, 0, 0)
        sampling_rate_hz = 48000.0
        inserted_readings = 0

        for idx, mat_file in enumerate(mat_files):
            relative_path = mat_file.as_posix()
            already_exists = connect.execute(
                '''
                SELECT 1
                FROM leitura
                WHERE caminho_arquivo = ?;
                ''',
                (relative_path,)
            ).fetchone() #cursor para retornar uma tupla

            if not already_exists:
                timestamp_str = (base_time + timedelta(minutes=30 * idx)).strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

                connect.execute(
                    """
                    INSERT INTO LEITURA (codigo_sensor, timestamp_leitura, taxa_amostragem, caminho_arquivo, status_processamento)
                    VALUES (?, ?, ?, ?, ?);
                    """,
                    ("SENSOR-DE-ACC", timestamp_str, sampling_rate_hz, relative_path, "PENDENTE",),
                )
                inserted_readings += 1

        maintenance_history = [
            (
                "MAN-2026-001",
                machine_code,
                "2026-06-15",
                "Preventiva",
                "Lubrificacao dos rolamentos DE (SKF 6205) e FE (SKF 6203) e verificacao de alinhamento do eixo.",
            ),
            (
                "MAN-2026-012",
                machine_code,
                "2026-09-20",
                "Preditiva",
                "Coleta espectral de baseline sem picos anomalos em BPFO, BPFI ou BSF (Zona A - ISO 10816).",
            ),
        ]
        connect.executemany(
            """
            INSERT OR IGNORE INTO historico_manutencao (codigo_manutencao, codigo_maquina, data_manutencao, tipo_intervencao, observacao)
            VALUES (?, ?, ?, ?, ?)
            """,
            maintenance_history
        )

        # Diagnóstico (inicia vazia, pois é alimentada pelo Agente de Diagnóstico)
        

    # Final das inserções
    print("Banco populado com sucesso!")
    print(f" -> Máquina: {machine_code}")
    print(f" -> Rolamentos cadastrados: {len(bearing_models)} ({SHAFT_RPM} RPM / {SHAFT_FREQ_HZ:.2f} Hz)")
    print(f" -> Sensores cadastrados: {len(sensors)}")
    print(f" -> Novas leituras .mat inseridas: {inserted_readings}")


if __name__=="__main__":
    seed_database()