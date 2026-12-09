import matplotlib.pyplot as plt
from core.node import Node
from math import log2
from cmath import exp, pi


class FFTTree:
    def __init__(self):
        self.root = None
        self.N = 0


    def _insert(self, node, current_idx, sample_value, depth):
        # Se ainda não existir, cria uma passagem de vazio
        if node is None: node = Node()

        # Caso base: depth = 0, salva a amostra
        if depth == 0:
            node.value = sample_value
            return node

        # Decide o caminho pelo resto da divisão da posição do número atual 
        # Sua nova posição pela divisão inteira por 2 dessa posição atual
        if current_idx % 2 == 0:
            node.left = self._insert(node.left, current_idx // 2, sample_value, depth - 1)

        else:
            node.right = self._insert(node.right, current_idx // 2, sample_value, depth - 1)

        return node


    def store_data(self, data):
        """Constrói a árvore binária de decimação no tempo a partir da lista de entrada."""
        if not data: return None

        self.N = len(data)

        # Verifica se N é potência de 2 (ex: 2, 4, 8, 16)
        if (self.N & (self.N - 1)) != 0:
            raise ValueError("O tamanho da lista deve ser uma potência de 2.")

        # Calcula quanto de profundidade a árvore precisa ter
        depth = int(log2(len(data)))
        self.root = Node()

        # Usa o enumerate para pegar índice n de x_n
        for index, sample_value in enumerate(data):
            self._insert(self.root, index, sample_value, depth)

        return self.root  


    def _compute_recursive(self, node, current_N):
        """Percorre a árvore de baixo para cima aplicando o Diagrama de Butterfly."""
        # Caso base: N = 1, DFT de um ponto é o próprio valor
        if current_N == 1 or (node.left is None and node.right is None):
            return [node.value]

        # 1. Desce na árvore para pegar os espectros prontos dos filhos
        G = self._compute_recursive(node.left, current_N // 2) #pares
        H = self._compute_recursive(node.right, current_N // 2) #ímpares

        # 2. Combina G e H usando o Diagrama de Butterfly para formar o espectro de tamanho current_N
        X = [0j] * current_N #cria a lista X que armazena números complexos
        half_N = current_N // 2 #pega a metade de current_N

        for r in range(half_N):
            # Fator de giro W_N^r = e^(-j * 2*pi * r / N)
            W = exp(-2j * pi * r / current_N)

            X[r]          = G[r] + W * H[r] #1° metade (soma)
            X[r + half_N] = G[r] - W * H[r] #2° metade (subtração)

        return X


    def _plot_node(self, node, ax, x, y, dx, label):
        if node is None: return

        # Define cor e texto do nó (verde para folhas com dados, azul para nós internos)
        is_leaf = (node.left is None and node.right is None)
        face_color = "#a8e6cf" if is_leaf else "#dcedc1"
        edge_color = "#2e7d32" if is_leaf else "#33691e"
        text = f"Folha\nx = {node.value}" if is_leaf else label

        # Desenha as linhas de conexõa para os filhos antes de desenhar os circulos
        if node.left:
            x_left, y_left = x - dx, y - 1
            ax.plot([x, x_left], [y, y_left], color="#555555", lw=1.8, zorder=1)
            ax.text((x + x_left)/2 - 0.03, (y + y_left)/2, "Par (0)", fontsize=8, color="#1565c0", ha="right")
            self._plot_node(node.left, ax, x_left, y_left, dx / 2, "Pares (G)")

        if node.right:
            x_right, y_right = x + dx, y - 1
            ax.plot([x, x_right], [y, y_right], color="#555555", lw=1.8, zorder=1)
            ax.text((x + x_right)/2 + 0.03, (y + y_right)/2, "Ímpar (1)", fontsize=8, color="#c62828", ha="left")
            self._plot_node(node.right, ax, x_right, y_right, dx / 2, "Ímpares (H)")

        # Desenha a caixinha/círculo do nó atual
        ax.text(
            x, y, text,
            ha="center", va="center", fontsize=10, fontweight="bold", zorder=2,
            bbox=dict(boxstyle="round,pad=0.5", facecolor=face_color, edgecolor=edge_color, lw=2)
        )


    def draw_tree(self):
        """Desenha a árvore binária da FFT graficamente usando Matplotlib."""
        if self.root is None:
            print('A árvore está vazoa.')
            return

        fig, ax = plt.subplots(figsize=(10, 6))
        ax.axis("off")
        ax.set_title("Árvore de Decimação no Tempo (FFT)", fontsize=14, fontweight="bold", pad=20)

        # Inicia o desenho na raiz (x=0, y=0) com espaçamento horizontal inicial dx=1.0
        self._plot_node(node=self.root, ax=ax, x=0, y=0, dx=1.0, label=f"Raiz (N={self.N})")
        plt.tight_layout()
        plt.show()


    def fft(self, data=None):
        """Executa o fluxo completo: monta a árvore (se fornecida nova lista) e calcula a FFT."""
        if data is not None:
            self.store_data(data)

        if self.root is None:
            return []

        return self._compute_recursive(self.root, self.N)


    def _get_leaves(self, node):
        """Extrai os valores das folhas da esquerda para a direita (ordem bit-reversal)."""
        if node is None: return []
        if node.left is None and node.right is None: return [node.value]

        return self._get_leaves(node.left) + self._get_leaves(node.right)


    def fmt(self, val):
        """Formata números reais e complexos de forma compacta."""
        if isinstance(val, complex):
            r, im = round(val.real, 2), round(val.imag, 2)
            if abs(im) < 1e-9:
                return f"{r:g}"
            if abs(r) < 1e-9:
                return f"{im:g}j"
            sign = "+" if im >= 0 else "-"
            return f"{r:g}{sign}{abs(im):g}j"
        return f"{round(val, 2):g}"


    def draw_butterfly(self):
        """Desenha o Diagrama de Butterfly completo com os valores de cada estágio."""
        if self.root is None:
            print("A árvore está vazia.")
            return

        num_stages = int(log2(self.N))

        # Estágio 0 começa com as folhas na ordem embaralhada da árvore
        stages_values = [self._get_leaves(self.root)]

        # Calcula os valores de todos os estágio para exibir nos nós
        current_vals = list(stages_values[0])

        for s in range(num_stages):
            next_vals = [0j] * self.N
            block_size = 2 ** (s + 1)
            half_block = block_size // 2
            for start in range(0, self.N, block_size):
                for r in range(half_block):
                    W = exp(-2j * pi * r / block_size)
                    top = current_vals[start + r]
                    bot = current_vals[start + r + half_block] * W
                    next_vals[start + r] = top + bot
                    next_vals[start + r + half_block] = top - bot
            stages_values.append(next_vals)
            current_vals = next_vals

        fig, ax = plt.subplots(figsize=(3.2 * (num_stages + 1), 1.1 * self.N))
        ax.axis("off")
        ax.set_title(f"Diagrama de Butterfly FFT (N = {self.N})", fontsize=14, fontweight="bold", pad=20)

        # 1. Desenha as conexões (linhas horizontais e cruzamentos em X) entre estágios
        for s in range(num_stages):
            block_size = 2 ** (s + 1)
            half_block = block_size // 2
            for start in range(0, self.N, block_size):
                for r in range(half_block):
                    idx_top = start + r
                    idx_bot = start + r + half_block
                    y_top = -idx_top
                    y_bot = -idx_bot

                    # Linhas horizontais diretas
                    ax.plot([s, s + 1], [y_top, y_top], color="#78909c", lw=1.5, zorder=1)
                    ax.plot([s, s + 1], [y_bot, y_bot], color="#78909c", lw=1.5, zorder=1)

                    # Linhas diagonais cruzadas (Borboleta)
                    ax.plot([s, s + 1], [y_top, y_bot], color="#1e88e5", lw=1.5, alpha=0.8, zorder=1)
                    ax.plot([s, s + 1], [y_bot, y_top], color="#e53935", lw=1.5, alpha=0.8, zorder=1)

                    # Rótulo do fator de giro W e sinal (-1) na linha inferior
                    ax.text(s + 0.18, y_bot - 0.16, f"W({block_size},{r})", fontsize=8, color="#6a1b9a", fontweight="bold")
                    ax.text(s + 0.82, y_bot + 0.08, "-1", fontsize=8, color="#c62828", fontweight="bold")

        # 2. Desenha os nós com os valores numéricos em cada estágio
        for s in range(num_stages + 1):
            header = "Entrada\n(Folhas)" if s == 0 else (f"Saída X[r]" if s == num_stages else f"Estágio {s}")
            ax.text(s, 0.8, header, ha="center", va="center", fontsize=10, fontweight="bold", color="#263238")

            for i in range(self.N):
                y = -i
                val_str = self.fmt(stages_values[s][i])
                if s == num_stages:
                    val_str = f"X[{i}] = {val_str}"

                # Cores distintas para Entrada, Estágios Intermediários e Saída Final
                bg = "#e3f2fd" if s == 0 else ("#c8e6c9" if s == num_stages else "#fff9c4")
                ec = "#1565c0" if s == 0 else ("#2e7d32" if s == num_stages else "#f9a825")

                ax.text(
                    s, y, val_str,
                    ha="center", va="center", fontsize=9, fontweight="bold", zorder=3,
                    bbox=dict(boxstyle="round,pad=0.35", facecolor=bg, edgecolor=ec, lw=1.8)
                )

        ax.set_xlim(-0.5, num_stages + 0.6)
        ax.set_ylim(-self.N + 0.3, 1.3)
        plt.tight_layout()
        plt.show()
