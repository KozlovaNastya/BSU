# Лабораторная работа №5. Метод Монте-Карло для СЛАУ.
# Вариант 6:
#   A = [[1.2, 0.5, 0.3], [-0.4, 1.2, 0.1], [0.3, -0.1, 1.2]]
#   f = [4, 1, -1]

import math
import numpy as np
import matplotlib.pyplot as plt

np.random.seed(42)

# ---------- Данные варианта 6 ----------
A = np.array([
    [1.2,  0.5,  0.3],
    [-0.4, 1.2,  0.1],
    [0.3, -0.1,  1.2]
], dtype=float)

f = np.array([4.0, 1.0, -1.0])

n = len(f)   # размерность системы

# ---------- 1. Точное решение (через np.linalg.solve) ----------
x_exact = np.linalg.solve(A, f)
print("1. ТОЧНОЕ РЕШЕНИЕ (np.linalg.solve):")
print(f"   x = {x_exact}\n")

# ---------- 2. Приводим к виду x = Bx + f ----------
# A = I - B  =>  B = I - A
I = np.eye(n)
B = I - A
print("2. МАТРИЦА B = I - A:")
print(B)
print()

# Проверка сходимости (спектральный радиус B < 1)
eig = np.linalg.eigvals(B)
print(f"Спектральный радиус B: {max(abs(eig)):.4f}  (должно быть < 1)\n")

# ---------- 3. Матрица переходов P ----------
# P_ij = |b_ij| / sum_j |b_ij|
P = np.zeros_like(B)
for i in range(n):
    s = np.sum(np.abs(B[i]))
    if s > 0:
        P[i] = np.abs(B[i]) / s
    else:
        P[i, i] = 1.0   # если строка нулевая - застряли

print("3. МАТРИЦА ПЕРЕХОДОВ P:")
print(P)
print()

# ---------- 4. Начальное распределение ----------
# Пропорционально |f_i|, чтобы чаще стартовать там, где f больше
pi_start = np.abs(f) / np.sum(np.abs(f))

# ---------- 5. Одна цепь Маркова длиной L ----------
def run_chain(L, start_state):
    """
    Одна цепь Маркова, стартующая в start_state.
    Возвращает вклад в оценку x_start_state.
    """
    state = start_state
    Q = 1.0
    total = 0.0
    
    # 0-й член: f_{start}
    total += f[state]
    
    for _ in range(L):
        i = state
        j = np.random.choice(n, p=P[i])
        if P[i, j] > 0:
            Q *= B[i, j] / P[i, j]
        else:
            Q = 0
        total += Q * f[j]
        state = j
    
    return total


def mc_solve(N, L):
    """
    Для каждой координаты i запускаем N цепей, стартующих в i.
    Оценка x_i = среднее вкладов этих цепей.
    """
    x_mc = np.zeros(n)
    for i in range(n):
        acc = 0.0
        for _ in range(N):
            acc += run_chain(L, start_state=i)
        x_mc[i] = acc / N
    return x_mc

# ---------- 7. Сравнение при разных N и L ----------
print("4. РЕЗУЛЬТАТЫ МОНТЕ-КАРЛО\n")
for L in [3, 5, 10, 20]:
    print(f"L = {L}:")
    for N in [100, 1000, 10000]:
        x_mc = mc_solve(N, L)
        err = np.max(np.abs(x_mc - x_exact))
        print(f"  N = {N:>6}: x = [{x_mc[0]:.4f}, {x_mc[1]:.4f}, {x_mc[2]:.4f}]  "
              f"max|err| = {err:.4e}")
    print()

# ---------- 8. Графики -------
---
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# 8a. Зависимость точности от N при фиксированном L
L_fixed = 10
Ns = [10, 30, 100, 300, 1000, 3000, 10000, 30000]
errs = []
for N in Ns:
    x_mc = mc_solve(N, L_fixed)
    errs.append(np.max(np.abs(x_mc - x_exact)))

ax = axes[0]
ax.loglog(Ns, np.maximum(errs, 1e-14), "o-", label="max|ошибка|")
# теоретическая скорость 1/sqrt(N)
ref = errs[0] * np.sqrt(Ns[0]) / np.sqrt(Ns)
ax.loglog(Ns, ref, "r--", label="~ 1/√N")
ax.set_xlabel("N (число цепей)")
ax.set_ylabel("max|ошибка|")
ax.set_title(f"Точность vs N (L = {L_fixed})")
ax.legend(); ax.grid(True, which="both", alpha=0.3)

# 8b. Зависимость точности от L при фиксированном N
N_fixed = 5000
Ls = [1, 2, 3, 5, 7, 10, 15, 20, 30]
errs_L = []
for L in Ls:
    x_mc = mc_solve(N_fixed, L)
    errs_L.append(np.max(np.abs(x_mc - x_exact)))

ax = axes[1]
ax.semilogy(Ls, np.maximum(errs_L, 1e-14), "o-", color="darkorange")
ax.set_xlabel("L (длина цепи)")
ax.set_ylabel("max|ошибка|")
ax.set_title(f"Точность vs L (N = {N_fixed})")
ax.grid(True, which="both", alpha=0.3)

plt.tight_layout()
plt.savefig("lab5_plots.png", dpi=120)
plt.show()
print("Графики сохранены в lab5_plots.png")

# ============================================================
# 8. HEATMAP: ошибка от N и L (отдельно от основных графиков)
# ============================================================
from matplotlib.colors import LogNorm

print("\nСчитаем сетку для heatmap...")

N_grid = [10, 30, 100, 300, 1000, 3000, 10000, 30000]
L_grid = [1, 2, 3, 5, 7, 10, 15, 20, 30]

err_grid = np.zeros((len(L_grid), len(N_grid)))
for i, L in enumerate(L_grid):
    for j, N in enumerate(N_grid):
        x_mc = mc_solve(N, L)
        err_grid[i, j] = np.max(np.abs(x_mc - x_exact))

# --- Отдельная фигура для heatmap ---
fig_h, ax_h = plt.subplots(figsize=(10, 6))

im = ax_h.imshow(
    err_grid,
    aspect="auto",
    cmap="viridis",
    norm=LogNorm(vmin=err_grid.min(), vmax=err_grid.max()),
    origin="lower"
)

ax_h.set_xticks(range(len(N_grid)))
ax_h.set_xticklabels([str(N) for N in N_grid], rotation=45)
ax_h.set_yticks(range(len(L_grid)))
ax_h.set_yticklabels([str(L) for L in L_grid])
ax_h.set_xlabel("N — число цепей")
ax_h.set_ylabel("L — длина цепи")
ax_h.set_title("max|ошибка| в зависимости от N и L (лог-шкала)")

cbar = plt.colorbar(im, ax=ax_h)
cbar.set_label("max|ошибка| (лог-шкала)")

# подписи значений в клетках
mid = np.sqrt(err_grid.min() * err_grid.max())
for i in range(len(L_grid)):
    for j in range(len(N_grid)):
        val = err_grid[i, j]
        color = "white" if val > mid else "black"
        ax_h.text(j, i, f"{val:.1e}", ha="center", va="center",
                  color=color, fontsize=7)

plt.tight_layout()
plt.savefig("lab5_heatmap.png", dpi=130)
plt.show()
print("Heatmap сохранён в lab5_heatmap.png")