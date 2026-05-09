import re

file_path = '/Users/emir/Desktop/python /christoffer_gui.py'
with open(file_path, 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Update AnaPencere.hesapla to pass hide_zero
old_thread_call = """
        # Thread başlat
        self.thread = HesaplamaThread(
            n=n, 
            coords=coords, 
            metric_matrix=metric_matrix, 
            b_ij=b_ij, 
            isometry_idx=isometry_index, 
            connection_str=connection_str, 
            module_mode=module_mode, 
            assumptions=use_assumptions
        )
"""
new_thread_call = """
        # Thread başlat
        hide_zero = getattr(self, 'chk_hide_zero', None) and self.chk_hide_zero.isChecked()
        self.thread = HesaplamaThread(
            n=n, 
            coords=coords, 
            metric_matrix=metric_matrix, 
            b_ij=b_ij, 
            isometry_idx=isometry_index, 
            connection_str=connection_str, 
            module_mode=module_mode, 
            assumptions=use_assumptions,
            hide_zero=hide_zero
        )
"""
code = code.replace(old_thread_call.strip('\n'), new_thread_call.strip('\n'))

# 2. Update HesaplamaThread.__init__
old_init = """
    def __init__(self, n, coords, metric_matrix, b_ij=None, isometry_idx=0, connection_str="", module_mode=0, assumptions=False):
        super().__init__()
        self.n = n
        self.coords = coords
        self.metric_matrix = metric_matrix
        self.b_ij = b_ij
        self.isometry_idx = isometry_idx
        self.connection_str = connection_str
        self.module_mode = module_mode
        self.assumptions = assumptions
"""
new_init = """
    def __init__(self, n, coords, metric_matrix, b_ij=None, isometry_idx=0, connection_str="", module_mode=0, assumptions=False, hide_zero=True):
        super().__init__()
        self.n = n
        self.coords = coords
        self.metric_matrix = metric_matrix
        self.b_ij = b_ij
        self.isometry_idx = isometry_idx
        self.connection_str = connection_str
        self.module_mode = module_mode
        self.assumptions = assumptions
        self.hide_zero = hide_zero

    def deep_simplify(self, expr):
        if self.n > 6 or not self.assumptions:
            return sp.simplify(expr)
        try:
            simped = sp.cancel(expr)
            simped = sp.trigsimp(simped)
            simped = sp.factor(simped)
            simped = sp.simplify(simped)
            return simped
        except Exception:
            return sp.simplify(expr)
"""
code = code.replace(old_init.strip('\n'), new_init.strip('\n'))

# 3. Apply deep_simplify and hide_zero logic in all calculations
# This script will replace sp.simplify(val) with self.deep_simplify(val)
# And if res != 0 with if not (self.hide_zero and res == 0)

replacements = [
    ("res = sp.simplify(val)", "res = self.deep_simplify(val)"),
    ("if res != 0:", "if not (self.hide_zero and res == 0):"),
    ("term1 = self.deep_simplify(sp.diff", "term1 = sp.simplify(sp.diff"), # Just in case it matched wrongly
]

for old, new in replacements:
    code = code.replace(old, new)

# 4. Buscher rules
buscher_old = """
                    for j in range(n):
                        if i == y and j == y:
                            g_prime[i, j] = 1 / gyy
                        elif i == y:
                            g_prime[i, j] = self.b_ij[y, j] / gyy
                            b_prime[i, j] = metric_matrix[y, j] / gyy
                        elif j == y:
                            g_prime[i, j] = self.b_ij[i, y] / gyy
                            b_prime[i, j] = - metric_matrix[i, y] / gyy
                        else:
                            g_prime[i, j] = metric_matrix[i, j] - (metric_matrix[i, y]*metric_matrix[y, j] - self.b_ij[i, y]*self.b_ij[y, j]) / gyy
                            b_prime[i, j] = self.b_ij[i, j] - (metric_matrix[i, y]*self.b_ij[y, j] - self.b_ij[i, y]*metric_matrix[y, j]) / gyy
"""

buscher_new = """
                    for j in range(n):
                        if i == y and j == y:
                            g_prime[i, j] = 1 / gyy
                        elif i == y:
                            g_prime[i, j] = self.b_ij[y, j] / gyy
                            b_prime[i, j] = metric_matrix[y, j] / gyy
                        elif j == y:
                            g_prime[i, j] = self.b_ij[i, y] / gyy
                            b_prime[i, j] = -metric_matrix[i, y] / gyy
                        else:
                            g_prime[i, j] = metric_matrix[i, j] - (metric_matrix[y, i]*metric_matrix[y, j] - self.b_ij[y, i]*self.b_ij[y, j]) / gyy
                            b_prime[i, j] = self.b_ij[i, j] - (metric_matrix[y, i]*self.b_ij[y, j] - self.b_ij[y, i]*metric_matrix[y, j]) / gyy
"""
code = code.replace(buscher_old.strip('\n'), buscher_new.strip('\n'))

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("Calculus Refactoring completed successfully.")
