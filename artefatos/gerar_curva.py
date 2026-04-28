import matplotlib.pyplot as plt
import numpy as np

# Data
labels = ['A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8']
tradicional = [5, 2, 2, 1, 1, 2, 2, 1]
regras_fixas = [3, 3, 3, 2, 2, 3, 3, 2]
proposta = [1, 5, 5, 5, 5, 5, 4, 5]

x = np.arange(len(labels))

fig, ax = plt.subplots(figsize=(10, 5))

# Plot lines
ax.plot(x, tradicional, marker='o', linestyle='-', color='#F08080', linewidth=2, markersize=8, label='Prática Tradicional')
ax.plot(x, regras_fixas, marker='s', linestyle='-', color='#A9A9A9', linewidth=2, markersize=8, label='Regras Fixas')
ax.plot(x, proposta, marker='^', linestyle='-', color='#4169E1', linewidth=3, markersize=10, label='Solução Proposta')

# Labels and layout
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=12)
ax.set_yticks(range(1, 6))
ax.set_ylim(0.5, 5.5)
ax.set_ylabel('Intensidade de Entrega', fontsize=12)
ax.set_title('Curva de Valor - Abordagens de Concessão de Crédito', fontsize=14, pad=20)
ax.grid(True, linestyle='--', alpha=0.6)

# Move legend outside or to bottom
ax.legend(loc='lower center', bbox_to_anchor=(0.5, -0.2), ncol=3, frameon=False, fontsize=11)

plt.tight_layout()
plt.savefig(r'c:\Users\Inteli\Documents\G05\g05\artefatos\assets\CurvaDeValor.png', dpi=300, bbox_inches='tight')
