# Classe do Nó

class Node:
    def __init__(self, value=None):
        self.value = value #armazena a amostra nas folhas (N = 1)
        self.left = None #subárvore dos índices locais pares (G)
        self.right = None #subárvore dos índices locais ímpares (H)
