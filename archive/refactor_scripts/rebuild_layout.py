import re

file_path = '/Users/emir/Desktop/python /christoffer_gui.py'
with open(file_path, 'r', encoding='utf-8') as f:
    code = f.read()

parts = code.split("# ── Metrik Tensör ──")
part1 = parts[0]
subparts = parts[1].split("# ── İlerleme Çubuğu ──")
part3 = subparts[1]

new_ui = """
        metrik_group = QGroupBox("📐  Metric Tensor (g_ij)")
        metrik_inner_layout = QVBoxLayout(metrik_group)
        metrik_inner_layout.setSpacing(8)

        # Oluştur butonu
        btn_row = QHBoxLayout()
        self.btn_olustur = QPushButton("🔄  Matris Oluştur")
        self.btn_olustur.setObjectName("btnOlustur")
        self.btn_olustur.clicked.connect(self.matris_olustur)
        self.btn_olustur.setCursor(Qt.PointingHandCursor)
        btn_row.addWidget(self.btn_olustur)
        
        btn_row.addStretch()

        hint = QLabel("Koordinatları girip matris oluşturun")
        hint.setObjectName("sectionHeader")
        btn_row.addWidget(hint)
        metrik_inner_layout.addLayout(btn_row)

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

        # ── T-Duality Panel ──
        self.t_duality_group = QGroupBox("🔄  T-Duality (Buscher Transformation)")
        t_layout = QVBoxLayout(self.t_duality_group)
        t_layout.setSpacing(10)
        
        # Section 2: Kalb-Ramond Field
        bfield_header = QLabel("Kalb–Ramond Field (B_ij)")
        bfield_header.setStyleSheet("color: #a371f7; font-weight: bold; font-size: 14px;")
        bfield_header.setToolTip("Antisymmetric 2-form field used in string theory and T-duality")
        
        bfield_subtitle = QLabel("Antisymmetric tensor required for T-duality")
        bfield_subtitle.setStyleSheet("color: #8b949e; font-size: 12px;")
        
        t_layout.addWidget(bfield_header)
        t_layout.addWidget(bfield_subtitle)
        
        self.bfield_scroll = QScrollArea()
        self.bfield_scroll.setWidgetResizable(True)
        self.bfield_scroll.setMinimumHeight(140)
        self.bfield_container = QWidget()
        self.bfield_grid = QGridLayout(self.bfield_container)
        self.bfield_grid.setSpacing(6)
        self.bfield_scroll.setWidget(self.bfield_container)
        t_layout.addWidget(self.bfield_scroll)
        
        b_btns = QHBoxLayout()
        self.btn_zero_b = QPushButton("Zero Matrix")
        self.btn_zero_b.clicked.connect(self._create_zero_bfield)
        self.btn_enforce_antisym = QPushButton("Make Antisymmetric")
        self.btn_enforce_antisym.clicked.connect(self._enforce_bfield_antisymmetry)
        b_btns.addWidget(self.btn_zero_b)
        b_btns.addWidget(self.btn_enforce_antisym)
        t_layout.addLayout(b_btns)
        
        # Section 3: Isometry Direction
        t_combo_row = QHBoxLayout()
        t_combo_lbl = QLabel("Isometry Direction:")
        t_combo_lbl.setStyleSheet("font-weight: bold; color: #c9d1d9;")
        self.combo_isometry = QComboBox()
        t_combo_row.addWidget(t_combo_lbl)
        t_combo_row.addWidget(self.combo_isometry, 1)
        t_layout.addLayout(t_combo_row)
        
        self.t_duality_group.setVisible(False)
        left_layout.addWidget(self.t_duality_group)

        # ── Torsiyon & Bağlantı Text ──
        self.torsion_group = QGroupBox("🌀  Affine Bağlantı Γᵏᵢⱼ (Opsiyonel)")
        torsion_layout = QVBoxLayout(self.torsion_group)
        torsion_hint = QLabel("Sıfırdan farklı bileşenleri satır satır girin (örn: Gamma^0_12 = r)")
        torsion_hint.setStyleSheet("color: #8b949e; font-size: 13px;")
        torsion_layout.addWidget(torsion_hint)
        self.txt_connection = QTextEdit()
        self.txt_connection.setPlaceholderText("Boş bırakılırsa Levi-Civita bağlantısı (sıfır torsiyon) kullanılır...")
        self.txt_connection.setMaximumHeight(100)
        torsion_layout.addWidget(self.txt_connection)
        self.torsion_group.setVisible(False)
        left_layout.addWidget(self.torsion_group)

        # ── Butonlar ──
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.btn_hesapla = QPushButton("⚡  Hesapla")
        self.btn_hesapla.setObjectName("btnHesapla")
        self.btn_hesapla.clicked.connect(self.hesapla)
        self.btn_hesapla.setCursor(Qt.PointingHandCursor)

        self.btn_temizle = QPushButton("🗑  Temizle")
        self.btn_temizle.setObjectName("btnTemizle")
        self.btn_temizle.clicked.connect(self.temizle)
        self.btn_temizle.setCursor(Qt.PointingHandCursor)

        btn_layout.addWidget(self.btn_hesapla, 2)
        btn_layout.addWidget(self.btn_temizle, 1)
        left_layout.addLayout(btn_layout)

"""

old_module_changed = """    def _module_changed(self, index):
        self.module_mode = index
        is_t_duality = (index == 1)
        is_torsion = (index == 2)
        
        self.bfield_scroll.setVisible(is_t_duality)
        self.combo_isometry.setVisible(is_t_duality)
        if hasattr(self, "t_duality_group"):
            self.t_duality_group.setVisible(is_t_duality)
        self.torsion_group.setVisible(is_torsion)"""

new_module_changed = """    def _module_changed(self, index):
        self.module_mode = index
        is_t_duality = (index == 1)
        is_torsion = (index == 2)
        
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
                self.btn_hesapla.setText("⚡  Hesapla")"""

new_code = part1 + "# ── Metrik Tensör ──\n" + new_ui.strip('\n') + "\n\n        # ── İlerleme Çubuğu ──" + part3
new_code = new_code.replace(old_module_changed, new_module_changed)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(new_code)

print("UI refactoring successful.")
