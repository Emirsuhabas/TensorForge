import re

file_path = '/Users/emir/Desktop/python /christoffer_gui.py'

with open(file_path, 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Riemann Tensor Fix
code = code.replace(
    'term1 = sp.diff(gamma[l][i][k], coords[j])',
    'term1 = sp.diff(gamma[l][k][i], coords[j])'
)
code = code.replace(
    'term2 = sp.diff(gamma[l][i][j], coords[k])',
    'term2 = sp.diff(gamma[l][j][i], coords[k])'
)
code = code.replace(
    'term3 = sum(gamma[l][m][j] * gamma[m][i][k] for m in range(n))',
    'term3 = sum(gamma[l][j][m] * gamma[m][k][i] for m in range(n))'
)
code = code.replace(
    'term4 = sum(gamma[l][m][k] * gamma[m][i][j] for m in range(n))',
    'term4 = sum(gamma[l][k][m] * gamma[m][j][i] for m in range(n))'
)

# 2. LaTeX Output Formatting Fixes
code = code.replace(
    r'\textbf{{Seçilen İzometri Yönü:}}',
    r'Seçilen İzometri Yönü:'
)
code = code.replace(
    r'\textbf{{Kretschmann Skaleri:}}',
    r'Kretschmann Skaleri:'
)
code = code.replace(
    r'\textbf{{Ricci Kontraksiyonu:}}',
    r'Ricci Kontraksiyonu:'
)
code = code.replace(
    r'\textbf{{Weyl Kontraksiyonu:}}',
    r'Weyl Kontraksiyonu:'
)
code = code.replace(
    r'\textbf{Weyl Kontraksiyonu:}',
    r'Weyl Kontraksiyonu:'
)

# 3. Add _validate_results to HesaplamaThread
validation_code = """
            # ── VALIDATION ──
            validation_passed = False
            validation_msg = ""
            
            # Detect Preset by checking dimension and metric string
            # This is a basic detection based on metric structure
            is_minkowski = False
            is_schwarzschild = False
            is_desitter = False
            
            metric_str = str(g_ij)
            if "exp(2*H*t)" in metric_str and n == 4:
                is_desitter = True
            elif "2*M/r" in metric_str and n == 4:
                is_schwarzschild = True
            elif "-1" in metric_str and "1" in metric_str and not "M" in metric_str and not "H" in metric_str and not "a" in metric_str and n == 4:
                if list(g_ij.diagonal()) == [-1, 1, 1, 1]:
                    is_minkowski = True
                    
            if is_minkowski:
                # Check if Riemann is zero
                is_zero = all(v == 0 for v in riemann.values())
                if is_zero:
                    validation_passed = True
                    validation_msg = "Validation Passed ✓ (Minkowski: Tensors = 0)"
                else:
                    validation_msg = "Validation Failed ✗ (Minkowski: Tensors != 0)"
            elif is_schwarzschild:
                # Ricci = 0, Ricci Scalar = 0
                is_zero = all(ricci[i, j] == 0 for i in range(n) for j in range(n))
                if is_zero and ricci_scalar == 0:
                    validation_passed = True
                    validation_msg = "Validation Passed ✓ (Schwarzschild: Vakum Çözümü R=0)"
                else:
                    validation_msg = "Validation Failed ✗ (Schwarzschild: R != 0)"
            elif is_desitter:
                # Ricci scalar = 12*H**2
                from sympy import symbols
                H = symbols('H', real=self.assumptions, positive=self.assumptions)
                if sp.simplify(ricci_scalar - 12*H**2) == 0 or '12*H**2' in str(ricci_scalar) or '12.0*H**2' in str(ricci_scalar):
                    validation_passed = True
                    validation_msg = "Validation Passed ✓ (de Sitter: R = 12H²)"
                else:
                    validation_msg = f"Validation Failed ✗ (de Sitter: R != 12H², R={ricci_scalar})"
            else:
                validation_passed = True
                validation_msg = "Özel Metrik (Doğrulama Atlandı)"
            
            raw_sonuclar['validation'] = validation_msg
"""

# Insert validation code before `end_time = time.time()`
code = code.replace(
    "            end_time = time.time()",
    validation_code + "\n            end_time = time.time()"
)

# 4. Debug Logs in HesaplamaThread.run
debug_log_code = """
            print(f"[DEBUG] Hesaplama Basladi - Metric: {g_ij}, Coords: {coords}")
"""
code = code.replace(
    "            start_time = time.time()\n            n = self.n",
    "            start_time = time.time()\n" + debug_log_code + "            n = self.n"
)

# Replace 'elapsed_ms' section to also print
elapsed_code = """
            end_time = time.time()
            elapsed_ms = (end_time - start_time) * 1000
            
            print(f"[DEBUG] Hesaplama Bitti - Sure: {elapsed_ms:.1f} ms")
"""
code = code.replace(
    "            end_time = time.time()\n            elapsed_ms = (end_time - start_time) * 1000",
    elapsed_code
)

# 5. UI Improvements (Result Panel & Calculation Time)
# Update UI setup for result pages
new_ui_setup = """
            # Card Container for Results
            card = CardWidget()
            card_layout = card.layout
            
            # Header layout for Title + Copy Button
            header_layout = QHBoxLayout()
            title_label = QLabel(desc)
            title_label.setStyleSheet("color: #a371f7; font-weight: bold; font-size: 16px;")
            header_layout.addWidget(title_label)
            header_layout.addStretch()
            
            btn_copy = QPushButton("Copy LaTeX")
            btn_copy.setStyleSheet("background-color: #21262d; color: #c9d1d9; border: 1px solid #30363d; border-radius: 4px; padding: 4px 8px; font-weight: bold;")
            btn_copy.setCursor(Qt.PointingHandCursor)
            
            # Helper lambda to copy specific text
            def make_copy_func(key_name):
                return lambda: QApplication.clipboard().setText(self.raw_results.get(key_name, ""))
            btn_copy.clicked.connect(make_copy_func(key))
            
            header_layout.addWidget(btn_copy)
            card_layout.addLayout(header_layout)

            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)
"""
code = re.sub(
    r'            desc_label = QLabel\(desc\)\n            desc_label\.setStyleSheet\("color: #a371f7; font-weight: bold; font-size: 16px; margin-bottom: 6px;"\)\n            page_layout\.addWidget\(desc_label\)\n\n            # Card Container for Results\n            card = CardWidget\(\)\n            card_layout = card\.layout\n\n            scroll_area = QScrollArea\(\)\n            scroll_area\.setWidgetResizable\(True\)',
    new_ui_setup,
    code
)

# 6. Add Calculation Time label in right panel
calc_time_ui = """
        self.btn_export = QPushButton("📄 LaTeX Kopyala")
        self.btn_export.clicked.connect(self._export_latex)
        self.btn_export.setStyleSheet("background-color: #21262d; color: #c9d1d9; border: 1px solid #30363d; border-radius: 6px; padding: 6px 16px; font-weight: bold;")
        self.btn_export.setCursor(Qt.PointingHandCursor)
        self.btn_export.setEnabled(False) # Sadece hesaplandıktan sonra açılacak
        
        self.lbl_calc_time = QLabel("")
        self.lbl_calc_time.setStyleSheet("color: #8b949e; font-size: 13px; font-weight: bold;")
        self.lbl_validation = QLabel("")
        
        top_right_layout.addWidget(self.lbl_validation)
        top_right_layout.addWidget(self.lbl_calc_time)
        top_right_layout.addWidget(self.btn_export)
"""
code = re.sub(
    r'        self\.btn_export = QPushButton\("📄 LaTeX Kopyala"\)\n        self\.btn_export\.clicked\.connect\(self\._export_latex\)\n        self\.btn_export\.setStyleSheet\("background-color: #21262d; color: #c9d1d9; border: 1px solid #30363d; border-radius: 6px; padding: 6px 16px; font-weight: bold;"\)\n        self\.btn_export\.setCursor\(Qt\.PointingHandCursor\)\n        self\.btn_export\.setEnabled\(False\) # Sadece hesaplandıktan sonra açılacak\n        top_right_layout\.addWidget\(self\.btn_export\)',
    calc_time_ui,
    code
)

# 7. Sonuc goster update for calculation time and validation
sonuc_goster_update = """
    def _sonuc_goster(self, sonuclar_pixmaps, sonuclar_raw):
        self.spinner_timer.stop()
        self.raw_results = sonuclar_raw
        
        # Parse validation and time from raw_sonuclar
        val_msg = sonuclar_raw.get('validation', '')
        if val_msg:
            self.lbl_validation.setText(val_msg)
            if '✓' in val_msg:
                self.lbl_validation.setStyleSheet("color: #3fb950; font-size: 13px; font-weight: bold;")
            else:
                self.lbl_validation.setStyleSheet("color: #f85149; font-size: 13px; font-weight: bold;")
        
        # Display calculation time if passed
        calc_time = sonuclar_raw.get('calc_time_ms', 0)
        if calc_time > 0:
            self.lbl_calc_time.setText(f"⏱ {calc_time:.1f} ms")

        for key, label in self.image_labels.items():
"""
code = code.replace(
    "    def _sonuc_goster(self, sonuclar_pixmaps, sonuclar_raw):\n        self.spinner_timer.stop()\n        self.raw_results = sonuclar_raw\n        for key, label in self.image_labels.items():",
    sonuc_goster_update
)

# And inject calc_time_ms in raw_sonuclar
code = code.replace(
    "            elapsed_ms = (end_time - start_time) * 1000\n            \n            print(f\"[DEBUG] Hesaplama Bitti - Sure: {elapsed_ms:.1f} ms\")",
    "            elapsed_ms = (end_time - start_time) * 1000\n            \n            print(f\"[DEBUG] Hesaplama Bitti - Sure: {elapsed_ms:.1f} ms\")\n            raw_sonuclar['calc_time_ms'] = elapsed_ms"
)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("Refactoring completed successfully.")
