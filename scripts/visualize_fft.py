from core.fft_tree import FFTTree
from tools.fft import get_reading_metadata, load_mat_signal


def render_fft_internals(
    reading_id: int = 1,
    n_samples: int = 8,
    db_path: str = "data/maintenance.db",
) -> None:
    """Gera os diagramas pedagógicos da árvore de recursão e da borboleta (Cooley-Tukey)."""
    # Carrega um sinal real do banco para demonstrar a decomposição em potência de 2
    file_path, _ = get_reading_metadata(reading_id, db_path=db_path)
    real_signal = load_mat_signal(file_path, preferred_sensor="DE_time")

    # Recorta apenas N amostras (ex: N=8) para manter a legibilidade visual do grafo
    sample_segment = real_signal[:n_samples].tolist()

    visual_tree = FFTTree()
    visual_tree.fft(sample_segment)

    # Renderiza os diagramas internos da transformada
    visual_tree.draw_tree()
    visual_tree.draw_butterfly()


def render_fft_any_signal(samples: list):
    visual_tree = FFTTree()
    visual_tree.fft(samples)

    # Renderiza os diagramas internos da transformada
    visual_tree.draw_tree()
    visual_tree.draw_butterfly()


if __name__ == "__main__":
    # Executa a visualização usando a Leitura #1 com N = 8 amostras
    render_fft_any_signal([2, 4, 7, 10])
    #render_fft_internals(reading_id=1, n_samples=8)