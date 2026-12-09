import joblib
import numpy as np
from pathlib import Path
from tools.fft import extract_signal_features, get_reading_metadata, load_mat_signal

_MODEL_CACHE = None


def _load_classifier_artifact(model_path: str = "models/bearing_classifier.joblib") -> dict:
    '''Carrega o modelo serializado com cache em memória para inferência rápida'''
    global _MODEL_CACHE
    if _MODEL_CACHE is None:
        path = Path(model_path)
        if not path.exists():
            raise FileNotFoundError(
                f"Modelo não encontrado em {path}. Execute 'python -m scripts.train_classifier' primeiro."
            )
        _MODEL_CACHE = joblib.load(path)
    return _MODEL_CACHE


def run_classifier_tool(
    reading_id: int,
    n_samples: int = 8192,
    db_path: str = "data/maintenance.db",
) -> dict:
    '''
    Tool Classifier para o agente Signal Analyst:
    Carrega o sinal pelo ID da leitura, extrai as features e retorna o diagnóstico estatístico.
    '''
    artifact = _load_classifier_artifact()
    model = artifact["model"]
    feature_names = artifact["feature_names"]

    # Busca o sinal diretamente pelo reading_id sem depender de repasse JSON do LLM
    file_path, fs = get_reading_metadata(reading_id, db_path=db_path)
    raw_signal = load_mat_signal(file_path, preferred_sensor="DE_time")

    if len(raw_signal) < n_samples:
        raise ValueError(f"Sinal tem apenas {len(raw_signal)} amostras; menor que N={n_samples}.")

    features = extract_signal_features(raw_signal[:n_samples], fs)

    # Monta o vetor na mesma ordem exata usada durante o treinamento
    feature_vector = np.array([[features[name] for name in feature_names]], dtype=np.float64)

    predicted_class = str(model.predict(feature_vector)[0])
    probabilities = model.predict_proba(feature_vector)[0]
    classes = model.classes_

    # Ordena as top 3 classes mais prováveis para dar contexto rico ao agente
    prob_dict = {
        str(cls): round(float(prob) * 100.0, 2)
        for cls, prob in sorted(zip(classes, probabilities), key=lambda x: x[1], reverse=True)[:3]
    }

    return {
        "id_leitura": reading_id,
        "classe_predita": predicted_class,
        "confianca_percentual": prob_dict[predicted_class],
        "top_3_probabilidades": prob_dict,
    }