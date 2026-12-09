import sqlite3
from pathlib import Path

def initialize_database(
        db_path: str = "data/maintenance.db",
        schema_path: str = "database.sql",
) -> None:
    '''Cria o arquivo do sqlite e executa 
        todas as tabelas do schema path'''

    db_file = Path(db_path)
    db_file.parent.mkdir(parents=True, exist_ok=True)

    schema_sql = Path(schema_path).read_text(encoding="utf-8")

    with sqlite3.connect(db_file) as connection:
        connection.execute("PRAGMA foreign_keys = ON;")
        connection.executescript(schema_sql)

        # Verifica tabelas criadas
        results = connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';"
        ).fetchall()

        tables = [row[0] for row in results]

    print(f'Base de Dados pronta: {db_file.resolve()}')
    print(f'Tabelas criadas: ({len(tables)}): {','.join(tables)}')


if __name__ == "__main__":
    initialize_database()