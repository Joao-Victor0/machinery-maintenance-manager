import sqlite3
from pathlib import Path
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from tools.fft import extract_signal_features, load_mat_signal


def parse_label_from_filename(file_path: Path) -> str:
    '''Extrai a classe do defeito e severidade a partir do prefixo do arquivo CWRU'''
    stem = file_path.stem  # Ex: 'B007_1_123' ou 'Time_Normal_1_098'
    if "Normal" in stem:
        return "Normal"
    # Pega o prefixo antes do primeiro underscore (ex: B007, IR014, OR021)
    return stem.split("_")[0]


def train_bearing_classifier(
    db_path: str = "data/maintenance.db",
    model_output_path: str = "models/bearing_classifier.joblib",
    n_samples: int = 8192,
    overlap: float = 0.5,
) -> None:
    '''Treina um Random Forest usando janelamento deslizante nos sinais cadastrados no SQLite'''
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute("SELECT caminho_arquivo, taxa_amostragem FROM leitura;").fetchall()

    X_data = []
    y_labels = []
    feature_names = []
    step = int(n_samples * (1.0 - overlap))

    for file_str, fs in rows:
        path = Path(file_str)
        label = parse_label_from_filename(path)
        signal = load_mat_signal(path, preferred_sensor="DE_time")

        # Fatiamento por janela deslizante (Data Augmentation)
        for start in range(0, len(signal) - n_samples + 1, step):
            segment = signal[start : start + n_samples]
            feats = extract_signal_features(segment, float(fs))
            if not feature_names:
                feature_names = list(feats.keys())
            X_data.append([feats[k] for k in feature_names])
            y_labels.append(label)

    X = np.array(X_data)
    y = np.array(y_labels)

    # Divisão estratificada (80% treino, 20% teste) para validar acurácia por classe
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    clf = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
    clf.fit(X_train, y_train)

    print("=== Relatório de Validação do Classificador (20% Teste) ===")
    print(classification_report(y_test, clf.predict(X_test)))

    # Salva o modelo e a ordem exata das colunas de features
    out_path = Path(model_output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": clf, "feature_names": feature_names}, out_path)
    print(f"Modelo salvo com sucesso em: {out_path}")


if __name__ == "__main__":
    train_bearing_classifier()