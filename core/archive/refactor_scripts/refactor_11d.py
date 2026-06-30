import re

file_path = '/Users/emir/Desktop/python /christoffer_gui.py'
with open(file_path, 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Update startup print and UI Header
code = code.replace(
    '    app = QApplication(sys.argv)',
    '    print("RUNNING UPDATED VERSION - 11D + B-field")\n    app = QApplication(sys.argv)'
)

code = code.replace(
    'emoji_title = QLabel("⊗  Eğrilik & Einstein Analizörü")',
    'emoji_title = QLabel("⊗  Eğrilik & Einstein Analizörü  [Final Build - 11D + B-field]")'
)

# 2. Update SpinBox to 11 and add warning label
dim_row_old = """
        self.spin_boyut = QSpinBox()
        self.spin_boyut.setRange(2, 6)
        self.spin_boyut.setValue(2)
        self.spin_boyut.setFixedWidth(80)
        dim_row.addWidget(dim_label)
        dim_row.addWidget(self.spin_boyut)
        dim_row.addStretch()
        params_layout.addLayout(dim_row)
"""
dim_row_new = """
        self.spin_boyut = QSpinBox()
        self.spin_boyut.setRange(2, 11)
        self.spin_boyut.setValue(2)
        self.spin_boyut.setFixedWidth(80)
        self.spin_boyut.valueChanged.connect(self._check_dimension_warning)
        dim_row.addWidget(dim_label)
        dim_row.addWidget(self.spin_boyut)
        
        self.lbl_dim_warning = QLabel("High-dimensional symbolic tensor calculations may take a long time.")
        self.lbl_dim_warning.setStyleSheet("color: #d29922; font-size: 11px;")
        self.lbl_dim_warning.setVisible(False)
        dim_row.addWidget(self.lbl_dim_warning)
        
        dim_row.addStretch()
        params_layout.addLayout(dim_row)
"""
code = code.replace(dim_row_old.strip('\n'), dim_row_new.strip('\n'))

# Add _check_dimension_warning method to AnaPencere
warning_method = """
    def _check_dimension_warning(self, value):
        if hasattr(self, 'lbl_dim_warning'):
            self.lbl_dim_warning.setVisible(value > 6)
"""
code = code.replace(
    '    def _module_changed(self, index):',
    warning_method + '\n    def _module_changed(self, index):'
)

# 3. UI updates for "Hide zero components"
hide_zero_chk = """
        # ── Assumptions Toggle ──
        self.chk_assumptions = QCheckBox("SymPy Varsayımları: 'real', 'positive' (Sadeleştirmeyi Güçlendirir)")
        self.chk_assumptions.setChecked(True)
        self.chk_assumptions.setStyleSheet("padding-left: 4px;")
        left_layout.addWidget(self.chk_assumptions)
        
        self.chk_hide_zero = QCheckBox("Hide zero components")
        self.chk_hide_zero.setChecked(True)
        self.chk_hide_zero.setStyleSheet("padding-left: 4px; color: #8b949e;")
        left_layout.addWidget(self.chk_hide_zero)
"""
code = re.sub(
    r'        # ── Assumptions Toggle ──\n        self\.chk_assumptions = QCheckBox\("SymPy Varsayımları: \'real\', \'positive\' \(Sadeleştirmeyi Güçlendirir\)"\)\n        self\.chk_assumptions\.setChecked\(True\)\n        self\.chk_assumptions\.setStyleSheet\("padding-left: 4px;"\)\n        left_layout\.addWidget\(self\.chk_assumptions\)',
    hide_zero_chk.strip('\n'),
    code
)

# 4. Refactor B-Field Panel UI
# Old: 
#         self.t_duality_group = QGroupBox("🔄  B-Alanı ve İzometri Koordinatı (T-Duality İçin)")
#         t_layout = QVBoxLayout(self.t_duality_group)
old_t_duality = """
        # ── T-Duality Panel İçin ──
        self.t_duality_group = QGroupBox("🔄  B-Alanı ve İzometri Koordinatı (T-Duality İçin)")
        t_layout = QVBoxLayout(self.t_duality_group)
        t_layout.setSpacing(6)
        
        t_hint = QLabel("Buscher dönüşümleri için Anti-simetrik B-Alanını ve hedef izometri eksenini belirleyin.")
        t_hint.setStyleSheet("color: #8b949e; font-size: 13px;")
        t_layout.addWidget(t_hint)
        
        t_combo_row = QHBoxLayout()
        t_combo_lbl = QLabel("İzometri Koordinatı:")
        t_combo_lbl.setStyleSheet("font-weight: bold; color: #c9d1d9;")
        self.combo_isometry = QComboBox()
        self.combo_isometry.setToolTip("T-Duality dönüşümü yapılacak koordinatı seçin")
        t_combo_row.addWidget(t_combo_lbl)
        t_combo_row.addWidget(self.combo_isometry, 1)
        t_layout.addLayout(t_combo_row)
"""
new_b_field_panel = """
        # ── B-field / Kalb-Ramond Field Panel ──
        self.t_duality_group = QGroupBox("🌀 B-field / Kalb-Ramond Field & T-Duality")
        self.t_duality_group.setCheckable(True)
        self.t_duality_group.setChecked(False)
        t_layout = QVBoxLayout(self.t_duality_group)
        t_layout.setSpacing(6)
        
        b_btns = QHBoxLayout()
        self.btn_zero_b = QPushButton("Create Zero B-field")
        self.btn_zero_b.clicked.connect(self._create_zero_bfield)
        self.btn_enforce_antisym = QPushButton("Enforce Antisymmetry")
        self.btn_enforce_antisym.clicked.connect(self._enforce_bfield_antisymmetry)
        b_btns.addWidget(self.btn_zero_b)
        b_btns.addWidget(self.btn_enforce_antisym)
        t_layout.addLayout(b_btns)
        
        self.lbl_b_validation = QLabel("B-field status: N/A")
        self.lbl_b_validation.setStyleSheet("color: #8b949e; font-size: 12px;")
        t_layout.addWidget(self.lbl_b_validation)
        
        t_combo_row = QHBoxLayout()
        t_combo_lbl = QLabel("T-Duality Dual Koordinatı:")
        t_combo_lbl.setStyleSheet("font-weight: bold; color: #c9d1d9;")
        self.combo_isometry = QComboBox()
        t_combo_row.addWidget(t_combo_lbl)
        t_combo_row.addWidget(self.combo_isometry, 1)
        t_layout.addLayout(t_combo_row)
"""
code = code.replace(old_t_duality.strip('\n'), new_b_field_panel.strip('\n'))

# Make t_duality_group always visible, but only enabled if its checkbox is checked
# Wait, currently it is hidden if module_mode != 1. I will change _module_changed
old_module_changed = """
    # ── Sidebar Modül Seçimi ──
    def _module_changed(self, index):
        self.module_mode = index
        is_t_duality = (index == 1)
        is_torsion = (index == 2)
        
        self.bfield_scroll.setVisible(is_t_duality)
        self.combo_isometry.setVisible(is_t_duality)
        self.torsion_group.setVisible(is_torsion)
"""
new_module_changed = """
    # ── Sidebar Modül Seçimi ──
    def _module_changed(self, index):
        self.module_mode = index
        # We now use the checkable group box for B-field visibility, so we don't hide it here.
        is_torsion = (index == 2)
        self.torsion_group.setVisible(is_torsion)
"""
code = code.replace(old_module_changed.strip('\n'), new_module_changed.strip('\n'))

# Add B-field button methods to AnaPencere
b_field_methods = """
    def _create_zero_bfield(self):
        for i in range(len(self.bfield_inputs)):
            for j in range(len(self.bfield_inputs[i])):
                if self.bfield_inputs[i][j].isEnabled():
                    self.bfield_inputs[i][j].setText("0")
        self._validate_bfield()

    def _enforce_bfield_antisymmetry(self):
        n = len(self.bfield_inputs)
        for i in range(n):
            for j in range(i+1, n):
                text = self.bfield_inputs[i][j].text().strip()
                if not text: text = "0"
                if text.startswith('-'): val = text[1:]
                elif text != "0": val = "-" + text
                else: val = "0"
                self.bfield_inputs[j][i].setText(val)
        self._validate_bfield()
        
    def _validate_bfield(self):
        n = len(self.bfield_inputs)
        is_antisym = True
        for i in range(n):
            if self.bfield_inputs[i][i].text().strip() not in ["0", ""]:
                is_antisym = False
            for j in range(i+1, n):
                t1 = self.bfield_inputs[i][j].text().strip() or "0"
                t2 = self.bfield_inputs[j][i].text().strip() or "0"
                # A very basic string check for antisymmetry
                if t1 == "0" and t2 == "0": continue
                if t1 == "-" + t2 or t2 == "-" + t1: continue
                is_antisym = False
        
        if is_antisym:
            self.lbl_b_validation.setText("B-field is antisymmetric")
            self.lbl_b_validation.setStyleSheet("color: #3fb950; font-size: 12px;")
        else:
            self.lbl_b_validation.setText("B-field is not antisymmetric")
            self.lbl_b_validation.setStyleSheet("color: #f85149; font-size: 12px;")
"""
code = code.replace(
    '    def _antisimetri_guncelle(self, i, j, text):',
    b_field_methods.strip('\n') + '\n\n    def _antisimetri_guncelle(self, i, j, text):'
)

# Connect _validate_bfield to text changes
code = code.replace(
    '                self.bfield_inputs[i][j].textChanged.connect(\n                    lambda text, _i=i, _j=j: self._antisimetri_guncelle(_i, _j, text)\n                )',
    '                self.bfield_inputs[i][j].textChanged.connect(\n                    lambda text, _i=i, _j=j: [self._antisimetri_guncelle(_i, _j, text), self._validate_bfield()]\n                )'
)

# Remove the line that hides t_duality_group originally
code = code.replace('self.t_duality_group.setVisible(False)', '# self.t_duality_group.setVisible(False)')

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("UI Refactoring completed successfully.")
