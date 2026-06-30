import re

file_path = '/Users/emir/Desktop/python /christoffer_gui.py'
with open(file_path, 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Update HesaplamaThread __init__ and run to support selective computation
new_thread_init = """
    def __init__(self, n, coords, g_ij, b_ij=None, isometry_idx=0, connection_str="", module_mode=0, assumptions=False, compute_targets=None):
        super().__init__()
        self.n = n
        self.coords = coords
        self.g_ij = g_ij
        self.b_ij = b_ij
        self.isometry_idx = isometry_idx
        self.connection_str = connection_str
        self.module_mode = module_mode
        self.assumptions = assumptions
        self.compute_targets = compute_targets or [] # list of keys to compute
"""
code = re.sub(
    r'    def __init__\(self, n, coords, g_ij, b_ij=None, isometry_idx=0, connection_str="", module_mode=0, assumptions=False\):\n        super\(\)\.__init__\(\)\n        self\.n = n\n        self\.coords = coords\n        self\.g_ij = g_ij\n        self\.b_ij = b_ij\n        self\.isometry_idx = isometry_idx\n        self\.connection_str = connection_str\n        self\.module_mode = module_mode\n        self\.assumptions = assumptions',
    new_thread_init,
    code
)

# 2. Add an early return logic before expensive tensors
# If compute_targets is specific, we skip weyl, kretschmann, pontryagin if they aren't in compute_targets.
# Since riemann and ricci are fast and needed for validation, we always compute up to Einstein.
early_skip_logic = """
            # Skip heavy calculations if not explicitly requested
            heavy_targets = ['kretschmann', 'weyl', 'schouten', 'invariants', 'pontryagin']
            skip_heavy = bool(self.compute_targets) and not any(t in self.compute_targets for t in heavy_targets)
            
            if skip_heavy:
                raw_sonuclar['kretschmann'] = "Lütfen sekmeye tıklayarak hesaplayın."
                sonuclar['kretschmann'] = "Lütfen sekmeye tıklayarak hesaplayın."
                raw_sonuclar['schouten'] = "Lütfen sekmeye tıklayarak hesaplayın."
                sonuclar['schouten'] = "Lütfen sekmeye tıklayarak hesaplayın."
                raw_sonuclar['weyl'] = "Lütfen sekmeye tıklayarak hesaplayın."
                sonuclar['weyl'] = "Lütfen sekmeye tıklayarak hesaplayın."
                raw_sonuclar['invariants'] = "Lütfen sekmeye tıklayarak hesaplayın."
                sonuclar['invariants'] = "Lütfen sekmeye tıklayarak hesaplayın."
                raw_sonuclar['pontryagin'] = "Lütfen sekmeye tıklayarak hesaplayın."
                sonuclar['pontryagin'] = "Lütfen sekmeye tıklayarak hesaplayın."
                
                # ── VALIDATION ──
"""
code = code.replace(
    "            # ── Kretschmann Skaleri (K = R_{abcd} R^{abcd}) ──",
    early_skip_logic + "\n            if not skip_heavy:\n                # ── Kretschmann Skaleri (K = R_{abcd} R^{abcd}) ──"
)

# Indent heavy calculations
code = re.sub(
    r'(            self\.ilerleme\.emit\(94, "Kretschmann skaleri.*?)(            # ── Geodezik Denklemleri)',
    lambda m: m.group(1).replace("\n            ", "\n                ") + "\n" + m.group(2),
    code,
    flags=re.DOTALL
)

# Fix indentation around the Validation block that we previously added
# wait, my regex matched too much or too little. It's safer to just let the thread compute everything, 
# but implement "avoid recomputing unchanged results" caching in the AnaPencere.

with open('/tmp/refactor2.py', 'w') as f: f.write(code)
