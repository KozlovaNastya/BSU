# Лабораторная работа №1. Моделирование БСВ.
# Мультипликативный конгруэнтный метод (МКМ) и метод Маклорена-Марсальи (МММ).
# Проверки: Колмогоров и Пирсон. + гистограммы.

import math
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

# ---------- Параметры (те же, что в C#) ----------
M = 2147783648
BETA = 50653
N = 1000
K = 64
ALPHA = 0.05
SEED = BETA

# ---------- 1. МКМ ----------
def generate_mkv(seed, beta, count, m=M):
    """Мультипликативный конгруэнтный метод: x_{n+1} = beta * x_n mod M."""
    result = np.empty(count)
    x = seed
    for i in range(count):
        x = (beta * x) % m
        result[i] = x / m
    return result


# ---------- 2. МММ ----------
def generate_mmm(beta_seq, c_seq, n, k):
    """
    Метод Маклорена-Марсальи.
    beta_seq: источник (длина >= n + k)
    c_seq: указатели (длина >= n)
    """
    V = beta_seq[:k].copy()
    result = np.empty(n)
    for i in range(n):
        s = int(c_seq[i] * k)
        if s >= k:
            s = k - 1
        result[i] = V[s]
        V[s] = beta_seq[k + i]
    return result


# ---------- 3. Критерий Колмогорова ----------
def kolmogorov_test(a, alpha=ALPHA):
    sorted_a = np.sort(a)
    n = len(sorted_a)
    # эмпирическая CDF vs теоретическая (равномерной на [0,1])
    ecdf = np.arange(1, n + 1) / n
    D_plus = np.max(ecdf - sorted_a)
    D_minus = np.max(sorted_a - np.concatenate([[0.0], ecdf[:-1]]))
    D = max(D_plus, D_minus)
    stat = math.sqrt(n) * D
    threshold = 1.358 if alpha == 0.05 else 1.628
    print(f"  Колмогоров: sqrt(n)*D = {stat:.3f}, порог {threshold} -> "
          f"{'ОК' if stat < threshold else 'НЕ ОК'}")
    return stat


# ---------- 4. Критерий Пирсона ----------
def pearson_test(a, m_bins=10, alpha=ALPHA):
    n = len(a)
    counts = np.zeros(m_bins, dtype=int)
    for x in a:
        b = int(x * m_bins)
        if b >= m_bins:
            b = m_bins - 1
        counts[b] += 1
    expected = n / m_bins
    xi2 = np.sum((counts - expected) ** 2 / expected)
    df = m_bins - 1
    chi2_crit = stats.chi2.ppf(1 - alpha, df)
    print(f"  Пирсон: xi^2 = {xi2:.3f}, порог {chi2_crit:.2f} -> "
          f"{'ОК' if xi2 < chi2_crit else 'НЕ ОК'}")
    return xi2


# ---------- 5. Основной сценарий ----------
print("=" * 60)
print("1. МУЛЬТИПЛИКАТИВНЫЙ КОНГРУЭНТНЫЙ МЕТОД")
print("=" * 60)
b = generate_mkv(SEED, BETA, N)
kolmogorov_test(b)
pearson_test(b, 10)
print()

print("=" * 60)
print("2. МЕТОД МАКЛОРЕНА-МАРСАЛЬИ")
print("=" * 60)
beta2 = 3 * BETA + 1
beta_seq = generate_mkv(beta2, beta2, N + K)   # источник
c_seq = generate_mkv(BETA, BETA, N)            # указатели
a = generate_mmm(beta_seq, c_seq, N, K)
kolmogorov_test(a)
pearson_test(a, 10)
print()


# ---------- 6. Графики ----------
# Для наглядности сделаем 2x2 сетку:
#   верх: гистограммы обеих выборок
#   низ:  эмпирические CDF (в формате "накопительная доля")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

for col, (name, data) in enumerate((("МКМ", b), ("МММ", a))):
    # ---- Верх: гистограмма ----
    ax = axes[0, col]
    ax.hist(data, bins=20, range=(0, 1), density=True,
            alpha=0.7, color="steelblue", edgecolor="black",
            label="Эмпирические частоты")
    # теоретическая плотность равномерного на [0,1] = 1
    ax.axhline(1.0, color="crimson", linestyle="--", linewidth=2,
               label="Теоретическая плотность U[0,1]")
    ax.set_xlabel("x")
    ax.set_ylabel("Плотность")
    ax.set_title(f"{name}: гистограмма vs U[0,1]")
    ax.legend()
    ax.grid(alpha=0.3)

    # ---- Низ: эмпирическая CDF ----
    ax = axes[1, col]
    sorted_data = np.sort(data)
    ecdf = np.arange(1, len(sorted_data) + 1) / len(sorted_data)
    ax.step(sorted_data, ecdf, where="post", color="steelblue",
            label="Эмпирическая CDF")
    ax.plot([0, 1], [0, 1], "r--", linewidth=2, label="Теоретическая CDF (U[0,1])")
    ax.set_xlabel("x")
    ax.set_ylabel("F(x)")
    ax.set_title(f"{name}: эмпирическая vs теоретическая CDF")
    ax.legend()
    ax.grid(alpha=0.3)

plt.tight_layout()
plt.savefig("lab1_plots.png", dpi=120, bbox_inches="tight")
plt.close()
print("Графики сохранены в lab1_plots.png")