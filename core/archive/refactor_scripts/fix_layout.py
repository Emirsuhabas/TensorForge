import re

file_path = '/Users/emir/Desktop/python /christoffer_gui.py'
with open(file_path, 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Remove metrik_scroll
metrik_scroll_old = """
        # Metrik Tensör Matrix Scroll
        self.metrik_scroll = QScrollArea()
        self.metrik_scroll.setWidgetResizable(True)
        self.metrik_scroll.setMinimumHeight(160)
        self.metrik_container = QWidget()
        self.metrik_grid = QGridLayout(self.metrik_container)
        self.metrik_grid.setSpacing(6)
        self.metrik_scroll.setWidget(self.metrik_container)
        
        metrik_inner_layout.addWidget(self.metrik_scroll)
        left_layout.addWidget(metrik_group, 1)
"""

metrik_scroll_new = """
        self.metrik_container = QWidget()
        self.metrik_grid = QGridLayout(self.metrik_container)
        self.metrik_grid.setSpacing(6)
        
        metrik_inner_layout.addWidget(self.metrik_container)
        left_layout.addWidget(metrik_group)
"""

code = code.replace(metrik_scroll_old.strip('\n'), metrik_scroll_new.strip('\n'))

# 2. Remove bfield_scroll
bfield_scroll_old = """
        self.bfield_scroll = QScrollArea()
        self.bfield_scroll.setWidgetResizable(True)
        self.bfield_scroll.setMinimumHeight(140)
        self.bfield_container = QWidget()
        self.bfield_grid = QGridLayout(self.bfield_container)
        self.bfield_grid.setSpacing(6)
        self.bfield_scroll.setWidget(self.bfield_container)
        t_layout.addWidget(self.bfield_scroll)
"""

bfield_scroll_new = """
        self.bfield_container = QWidget()
        self.bfield_grid = QGridLayout(self.bfield_container)
        self.bfield_grid.setSpacing(6)
        t_layout.addWidget(self.bfield_container)
"""

code = code.replace(bfield_scroll_old.strip('\n'), bfield_scroll_new.strip('\n'))

# 3. Add Run Buscher button to T-Duality panel
combo_row_old = """
        # Section 3: Isometry Direction
        t_combo_row = QHBoxLayout()
        t_combo_lbl = QLabel("Isometry Direction:")
        t_combo_lbl.setStyleSheet("font-weight: bold; color: #c9d1d9;")
        self.combo_isometry = QComboBox()
        t_combo_row.addWidget(t_combo_lbl)
        t_combo_row.addWidget(self.combo_isometry, 1)
        t_layout.addLayout(t_combo_row)
"""

combo_row_new = """
        # Section 3: Isometry Direction
        t_combo_row = QHBoxLayout()
        t_combo_lbl = QLabel("Isometry Direction:")
        t_combo_lbl.setStyleSheet("font-weight: bold; color: #c9d1d9;")
        self.combo_isometry = QComboBox()
        t_combo_row.addWidget(t_combo_lbl)
        t_combo_row.addWidget(self.combo_isometry, 1)
        t_layout.addLayout(t_combo_row)
        
        # Section 4: Run Buscher Transformation
        self.btn_run_buscher = QPushButton("⚡  Run Buscher Transformation")
        self.btn_run_buscher.setObjectName("btnRunBuscher")
        self.btn_run_buscher.clicked.connect(self.hesapla)
        self.btn_run_buscher.setCursor(Qt.PointingHandCursor)
        self.btn_run_buscher.setStyleSheet("background-color: #a371f7; color: white; font-weight: bold;")
        t_layout.addWidget(self.btn_run_buscher)
"""

code = code.replace(combo_row_old.strip('\n'), combo_row_new.strip('\n'))

# 4. Wrap left_panel in QScrollArea
wrap_old = """
        splitter.addWidget(left_panel)
"""

wrap_new = """
        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setFrameShape(QFrame.NoFrame)
        left_scroll.setWidget(left_panel)
        splitter.addWidget(left_scroll)
"""

code = code.replace(wrap_old.strip('\n'), wrap_new.strip('\n'))

# 5. Fix _module_changed
mod_changed_old = """
    def _module_changed(self, index):
        self.module_mode = index
        is_t_duality = (index == 1)
        is_torsion = (index == 2)
        
        self.bfield_scroll.setVisible(is_t_duality)
        self.combo_isometry.setVisible(is_t_duality)
        if hasattr(self, "t_duality_group"):
            self.t_duality_group.setVisible(is_t_duality)
            if is_t_duality:
                self.t_duality_group.setStyleSheet("QGroupBox { border: 1px solid #a371f7; background-color: rgba(163, 113, 247, 0.05); }")
            else:
                self.t_duality_group.setStyleSheet("")
                
        self.torsion_group.setVisible(is_torsion)
        
        if hasattr(self, "btn_hesapla"):
            if is_t_duality:
                self.btn_hesapla.setText("⚡  Run Buscher Transformation")
            else:
                self.btn_hesapla.setText("⚡  Hesapla")
"""

mod_changed_new = """
    def _module_changed(self, index):
        self.module_mode = index
        is_t_duality = (index == 1)
        is_torsion = (index == 2)
        
        if hasattr(self, "t_duality_group"):
            self.t_duality_group.setVisible(is_t_duality)
            if is_t_duality:
                self.t_duality_group.setStyleSheet("QGroupBox { border: 1px solid #a371f7; background-color: rgba(163, 113, 247, 0.05); }")
            else:
                self.t_duality_group.setStyleSheet("")
                
        if hasattr(self, "torsion_group"):
            self.torsion_group.setVisible(is_torsion)
            
        # Hide global hesapla button if in T-Duality mode, since we have a dedicated one inside the group
        if hasattr(self, "btn_hesapla"):
            self.btn_hesapla.setVisible(not is_t_duality)
"""

code = code.replace(mod_changed_old.strip('\n'), mod_changed_new.strip('\n'))

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(code)

print("UI refactoring successful.")
