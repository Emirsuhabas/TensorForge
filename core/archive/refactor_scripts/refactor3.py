import re

file_path = '/Users/emir/Desktop/python /christoffer_gui.py'
with open(file_path, 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Global Rename of g_ij to metric_matrix
code = code.replace('g_ij', 'metric_matrix')

# 2. Fix HesaplamaThread.run()
# The original code has:
#         try:
#             start_time = time.time()
#             print(f"[DEBUG] Hesaplama Basladi - Metric: {metric_matrix}, Coords: {coords}")
#             n = self.n
#             coords = self.coords
#             metric_matrix = self.metric_matrix
old_run_start = """
            start_time = time.time()
            print(f"[DEBUG] Hesaplama Basladi - Metric: {metric_matrix}, Coords: {coords}")
            n = self.n
            coords = self.coords
            metric_matrix = self.metric_matrix
"""
new_run_start = """
            start_time = time.time()
            metric_matrix = self.metric_matrix
            coords = self.coords
            n = self.n
            
            if metric_matrix is None:
                self.hata.emit("Metric matrix is not initialized. Please create or select a metric first.")
                return
                
            print(f"[DEBUG] Hesaplama Basladi - Metric: {metric_matrix}, Coords: {coords}")
"""
if "print(f\"[DEBUG]" in code:
    code = re.sub(
        r'            start_time = time\.time\(\)\n            print\(f"\[DEBUG\] Hesaplama Basladi - Metric: \{metric_matrix\}, Coords: \{coords\}"\)\n            n = self\.n\n            coords = self\.coords\n            metric_matrix = self\.metric_matrix',
        new_run_start.strip('\n'),
        code
    )

# 3. Refactor preset methods
old_presets = """
    # ── Hazır Şablonlar / Presets ──
    def _apply_preset(self, index):
        if index == 1: # Minkowski
            self.spin_boyut.setValue(4)
            self.txt_koordinat.setText("t, x, y, z")
            self.matris_olustur()
            self._fill_matrix(["-1", "1", "1", "1"])
        elif index == 2: # Schwarzschild
            self.spin_boyut.setValue(4)
            self.txt_koordinat.setText("t, r, theta, phi")
            self.matris_olustur()
            self._fill_matrix(["-(1 - 2*M/r)", "1/(1 - 2*M/r)", "r**2", "r**2 * sin(theta)**2"])
        elif index == 3: # FLRW
            self.spin_boyut.setValue(4)
            self.txt_koordinat.setText("t, r, theta, phi")
            self.matris_olustur()
            self._fill_matrix(["-1", "a**2 / (1 - k*r**2)", "a**2 * r**2", "a**2 * r**2 * sin(theta)**2"])
        elif index == 4: # de Sitter
            self.spin_boyut.setValue(4)
            self.txt_koordinat.setText("t, x, y, z")
            self.matris_olustur()
            self._fill_matrix(["-1", "exp(2*H*t)", "exp(2*H*t)", "exp(2*H*t)"])
        elif index == 0: # Özel
            self.spin_boyut.setValue(2)
            self.txt_koordinat.setText("r, theta")
            self.matris_olustur()
"""

new_presets = """
    # ── Hazır Şablonlar / Presets ──
    def _get_preset_data(self, index):
        if index == 1: # Minkowski
            return (4, "t, x, y, z", ["-1", "1", "1", "1"])
        elif index == 2: # Schwarzschild
            return (4, "t, r, theta, phi", ["-(1 - 2*M/r)", "1/(1 - 2*M/r)", "r**2", "r**2 * sin(theta)**2"])
        elif index == 3: # FLRW
            return (4, "t, r, theta, phi", ["-1", "a**2 / (1 - k*r**2)", "a**2 * r**2", "a**2 * r**2 * sin(theta)**2"])
        elif index == 4: # de Sitter
            return (4, "t, x, y, z", ["-1", "exp(2*H*t)", "exp(2*H*t)", "exp(2*H*t)"])
        elif index == 0: # Özel
            return (2, "r, theta", ["1", "1"])
        return (2, "r, theta", ["1", "1"])

    def _apply_preset(self, index):
        dimension, coords_str, metric_matrix_diag = self._get_preset_data(index)
        self.spin_boyut.setValue(dimension)
        self.txt_koordinat.setText(coords_str)
        self.matris_olustur()
        if index != 0:
            self._fill_matrix(metric_matrix_diag)
        return coords_str, metric_matrix_diag, dimension
"""
code = code.replace(old_presets.strip('\n'), new_presets.strip('\n'))

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("Refactoring completed successfully.")
