import sys
import os
import logging
import tempfile
import html

# ── Türkçe karakter içeren dizin yollarında Qt plugin hatasını düzelt ──
# Qt, yol içindeki "ı" gibi karakterleri çözümleyemiyor, bu yüzden elle ayarlıyoruz.
_module_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_module_dir) if os.path.basename(_module_dir) == "src" else _module_dir
_venv_plugins = os.path.join(_project_root, "venv", "lib", "python3.13", "site-packages", "PyQt5", "Qt5", "plugins")
if os.path.isdir(_venv_plugins):
    os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = _venv_plugins
else:
    try:
        import PyQt5
        _pkg_plugins = os.path.join(os.path.dirname(PyQt5.__file__), "Qt5", "plugins")
        if os.path.isdir(_pkg_plugins):
            os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = _pkg_plugins
    except ImportError:
        pass

_mpl_config_dir = os.path.join(tempfile.gettempdir(), "einstein_analyzer_mpl")
os.makedirs(_mpl_config_dir, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", _mpl_config_dir)

import sympy as sp
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QSpinBox, QGridLayout,
    QGroupBox, QScrollArea, QFrame, QSplitter, QProgressBar, QMessageBox,
    QSizePolicy, QTabWidget, QComboBox, QCheckBox, QListWidget, QStackedWidget,
    QTextEdit, QGraphicsDropShadowEffect, QListWidgetItem
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QPropertyAnimation, QEasingCurve, QTimer, QSize, QMimeData
from PyQt5.QtGui import QFont, QColor, QPalette, QIcon, QLinearGradient, QPainter, QPixmap, QImage, QFontMetrics

import time
import io
import matplotlib
matplotlib.use('Agg') # Render in background without bringing up a window
import matplotlib.pyplot as plt

logger = logging.getLogger(__name__)

# ─── Renk Paleti & Stil ──────────────────────────────────────────────────────

DARK_STYLE = """
QMainWindow {
    background-color: #111418;
}
QWidget {
    color: #d7dde5;
    font-family: 'Segoe UI', 'SF Pro Display', 'Helvetica Neue', sans-serif;
    font-size: 13px;
}
QGroupBox {
    background-color: #171b20;
    border: 1px solid #2a3038;
    border-radius: 8px;
    margin-top: 14px;
    padding: 20px 14px 14px 14px;
    font-weight: bold;
    font-size: 14px;
    color: #8fb4d8;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 14px;
    top: 3px;
    padding: 2px 8px;
    background-color: #171b20;
    border-radius: 4px;
    color: #8fb4d8;
}
QLineEdit {
    background-color: #0f1216;
    border: 1px solid #2a3038;
    border-radius: 6px;
    padding: 8px 12px;
    color: #eef3f8;
    font-size: 14px;
    selection-background-color: #2f6f9f;
}
QLineEdit:focus {
    border: 1px solid #6fa3c8;
    background-color: #10151b;
}
QLineEdit:hover {
    border: 1px solid #3b4652;
}
QSpinBox {
    background-color: #0f1216;
    border: 1px solid #2a3038;
    border-radius: 6px;
    padding: 8px 12px;
    color: #eef3f8;
    font-size: 14px;
}
QSpinBox:focus {
    border: 1px solid #6fa3c8;
}
QSpinBox::up-button, QSpinBox::down-button {
    background-color: #20262d;
    border: none;
    width: 20px;
}
QSpinBox::up-button:hover, QSpinBox::down-button:hover {
    background-color: #2a3038;
}
QPushButton#btnHesapla {
    background-color: #2f6f9f;
    color: #ffffff;
    border: 1px solid #3f83b5;
    border-radius: 6px;
    padding: 12px 32px;
    font-size: 15px;
    font-weight: bold;
    min-height: 20px;
}
QPushButton#btnHesapla:hover {
    background-color: #3f83b5;
}
QPushButton#btnHesapla:pressed {
    background-color: #245a82;
}
QPushButton#btnHesapla:disabled {
    background-color: #20262d;
    color: #66707d;
    border-color: #2a3038;
}
QPushButton#btnTemizle {
    background-color: #20262d;
    color: #d7dde5;
    border: 1px solid #2a3038;
    border-radius: 6px;
    padding: 12px 24px;
    font-size: 14px;
    font-weight: bold;
}
QPushButton#btnTemizle:hover {
    background-color: #2a3038;
    border-color: #3b4652;
}
QPushButton#btnOlustur {
    background-color: #29384a;
    color: #ffffff;
    border: 1px solid #3b5873;
    border-radius: 6px;
    padding: 10px 20px;
    font-size: 13px;
    font-weight: bold;
}
QPushButton#btnOlustur:hover {
    background-color: #33485f;
}
QTextEdit {
    background-color: #0f1216;
    border: 1px solid #2a3038;
    border-radius: 6px;
    padding: 12px;
    color: #d7dde5;
    font-family: 'JetBrains Mono', 'Fira Code', 'SF Mono', 'Consolas', monospace;
    font-size: 13px;
    line-height: 1.5;
}
QTabWidget::pane {
    border: 1px solid #2a3038;
    border-radius: 6px;
    background-color: #171b20;
    top: -1px;
}
QTabBar::tab {
    background-color: #111418;
    color: #98a3af;
    border: 1px solid #2a3038;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    padding: 10px 20px;
    margin-right: 2px;
    font-weight: bold;
    font-size: 12px;
}
QTabBar::tab:selected {
    background-color: #171b20;
    color: #8fb4d8;
    border-bottom: 2px solid #8fb4d8;
}
QTabBar::tab:hover {
    color: #d7dde5;
    background-color: #171b20;
}
QComboBox {
    background-color: #0f1216;
    border: 1px solid #2a3038;
    border-radius: 6px;
    padding: 6px 12px;
    color: #eef3f8;
}
QComboBox::drop-down { border: none; }
QCheckBox {
    color: #aab4bf;
    font-size: 13px;
}
QListWidget {
    background-color: #15191e;
    border: 1px solid #2a3038;
    border-radius: 6px;
    padding: 4px;
    color: #aab4bf;
    font-size: 14px;
    font-weight: bold;
}
QListWidget::item {
    padding: 10px;
    border-radius: 4px;
    margin-bottom: 2px;
}
QListWidget::item:selected {
    background-color: #2f6f9f;
    color: white;
}
QListWidget::item:hover:!selected {
    background-color: #20262d;
}
QStackedWidget {
    background-color: #111418;
}
QProgressBar {
    background-color: #20262d;
    border: none;
    border-radius: 4px;
    height: 8px;
    text-align: center;
}
QProgressBar::chunk {
    background-color: #2f6f9f;
    border-radius: 4px;
}
QScrollArea {
    border: none;
    background-color: transparent;
}
QScrollBar:vertical {
    background-color: #111418;
    width: 10px;
}
QScrollBar::handle:vertical {
    background-color: #2a3038;
    border-radius: 4px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background-color: #3b4652;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QLabel#titleLabel {
    font-size: 22px;
    font-weight: bold;
    color: #eef3f8;
}
QLabel#subtitleLabel {
    font-size: 13px;
    color: #98a3af;
}
QLabel#sectionHeader {
    font-size: 13px;
    color: #98a3af;
    font-weight: bold;
}
"""

# ─── Custom UI Bileşenleri ───────────────────────────────────────────────────

class HoverButton(QPushButton):
    def __init__(self, text, gradient_start="#20262d", gradient_end="#20262d", parent=None):
        super().__init__(text, parent)
        self.base_color = gradient_start
        self.hover_color = gradient_end
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.base_color};
                color: #d7dde5;
                border: 1px solid #2a3038;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {self.hover_color};
                border: 1px solid #4d657a;
                color: #eef3f8;
            }}
        """)
        # Scale animation prep
        self._anim = QPropertyAnimation(self, b"geometry")
        self._anim.setDuration(100)
        self._anim.setEasingCurve(QEasingCurve.OutQuad)

    def enterEvent(self, event):
        super().enterEvent(event)
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.hover_color};
                color: #eef3f8;
                border: 1px solid #4d657a;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
            }}
        """)

    def leaveEvent(self, event):
        super().leaveEvent(event)
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.base_color};
                color: #d7dde5;
                border: 1px solid #2a3038;
                border-radius: 6px;
                padding: 10px;
                font-weight: bold;
            }}
        """)

class CardWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(16, 16, 16, 16)
        self.setStyleSheet("""
            CardWidget {
                background-color: #171b20;
                border: 1px solid #2a3038;
                border-radius: 8px;
            }
        """)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(12)
        shadow.setColor(QColor(0, 0, 0, 100))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)

# ─── Hesaplama Thread'i ──────────────────────────────────────────────────────

class HesaplamaThread(QThread):
    """Arka planda SymPy hesaplamalarını çalıştırır."""
    ilerleme = pyqtSignal(int, str)  # (yüzde, mesaj)
    sonuc = pyqtSignal(dict, dict)  # (pixmap_dict, raw_latex_dict)
    hata = pyqtSignal(str)

    @staticmethod
    def _sanitize_latex(latex_str):
        """Matplotlib'in sınırlı LaTeX motoru (mathtext) için sympy çıktılarını düzenler."""
        if not latex_str:
            return latex_str
        # Matrislerde sorun çıkaran \left[ \begin{matrix} yapısını \begin{bmatrix} ile değiştirir
        latex_str = latex_str.replace(r"\left[\begin{matrix}", r"\begin{bmatrix}")
        latex_str = latex_str.replace(r"\end{matrix}\right]", r"\end{bmatrix}")
        # Bazen sympy değişken isimlerini (r, theta) birleştirince \thetar gibi hatalı semboller üretebiliyor
        latex_str = latex_str.replace(r"\thetar", r"\theta r")
        return latex_str

    @staticmethod
    def _prepare_render_line(line):
        """Matplotlib mathtext'in desteklemediği LaTeX parçalarını güvenli metne düşürür."""
        line = line.strip()
        if line.startswith("$$") and line.endswith("$$"):
            line = f"${line[2:-2].strip()}$"

        # mathtext \begin{matrix}/bmatrix desteklemez; bu satırları düz metin olarak bas.
        if r"\begin{" in line or r"\end{" in line:
            line = line.replace("$", "")

        return line

    @staticmethod
    def latex_to_pixmap(latex_str, dpi=120, text_color='#c9d1d9'):
        """LaTeX stringini (içinde yeni satırlar olabilir) arka planda renderlayıp QPixmap döner.
        Uzun listeler için otomatik kolon yapısı kullanır ve satır boşluklarını sabitler."""
        if not latex_str or latex_str.strip() == "":
            return None
            
        latex_str = HesaplamaThread._sanitize_latex(latex_str)
        lines = [line for line in latex_str.strip().split('\n') if line.strip()]
        
        # Alanı daha verimli kullanmak: Çok denklem varsa 2 veya 3 kolona böl
        if len(lines) > 20:   num_cols = 3
        elif len(lines) > 8:  num_cols = 2
        else:                 num_cols = 1
        
        num_rows = (len(lines) + num_cols - 1) // num_cols
        
        line_height = 0.40  # İnç cinsinden her satırın dikey alanı
        col_width = 3.5     # İnç cinsinden her kolonun yanal alanı
        
        fig_height = max(0.5, num_rows * line_height + 0.2)
        fig_width = num_cols * col_width + 0.5 
        
        fig = plt.figure(figsize=(fig_width, fig_height))
        fig.patch.set_alpha(0)  # transparan arka plan
        
        # [0,1] yerine tam mutlak konumlandırma
        ax = fig.add_axes([0, 0, 1, 1])
        ax.axis('off')
        ax.set_xlim(0, fig_width)
        ax.set_ylim(0, fig_height)
        
        try:
            for i, line in enumerate(lines):
                col = i // num_rows
                row = i % num_rows
                
                x_pos = col * col_width + 0.1
                y_pos = fig_height - 0.1 - (row * line_height)
                line = HesaplamaThread._prepare_render_line(line)
                ax.text(x_pos, y_pos, line, fontsize=13, color=text_color, verticalalignment='top')
            
            buf = io.BytesIO()
            # bbox_inches='tight' aralıklarımızı bozmadan resmi tam oturtur
            plt.savefig(buf, format='png', dpi=dpi, transparent=True, bbox_inches='tight', pad_inches=0.1)
            buf.seek(0)
            plt.close(fig)
            
            pixmap = QPixmap()
            pixmap.loadFromData(buf.getvalue(), 'PNG')
            return pixmap
        except Exception as e:
            plt.close(fig)
            logger.warning("LaTeX render error: %s", e)
            return None

    def __init__(self, n, coords, metric_matrix, b_ij=None, isometry_idx=0, connection_str="", module_mode=0, assumptions=False, hide_zero=True, selected_keys=None):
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
        self.selected_keys = selected_keys if selected_keys else set()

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

    @staticmethod
    def buscher_transform(metric_matrix, b_ij, isometry_idx):
        """Buscher T-duality transformation along a selected isometry direction."""
        n = metric_matrix.rows
        y = isometry_idx
        g_prime = sp.Matrix.zeros(n, n)
        b_prime = sp.Matrix.zeros(n, n)
        gyy = metric_matrix[y, y]

        if sp.simplify(gyy) == 0:
            raise ValueError("İzometri yönündeki metrik bileşeni sıfır olamaz.")

        for i in range(n):
            for j in range(n):
                if i == y and j == y:
                    g_prime[i, j] = 1 / gyy
                elif i == y:
                    g_prime[i, j] = b_ij[y, j] / gyy
                    b_prime[i, j] = metric_matrix[y, j] / gyy
                elif j == y:
                    g_prime[i, j] = b_ij[y, i] / gyy
                    b_prime[i, j] = -metric_matrix[y, i] / gyy
                else:
                    g_prime[i, j] = metric_matrix[i, j] - (
                        metric_matrix[y, i] * metric_matrix[y, j]
                        - b_ij[y, i] * b_ij[y, j]
                    ) / gyy
                    b_prime[i, j] = b_ij[i, j] - (
                        metric_matrix[y, i] * b_ij[y, j]
                        - b_ij[y, i] * metric_matrix[y, j]
                    ) / gyy

        for i in range(n):
            for j in range(n):
                g_prime[i, j] = sp.simplify(g_prime[i, j])
                b_prime[i, j] = sp.simplify(b_prime[i, j])

        return g_prime, b_prime

    def run(self):
        try:
            start_time = time.time()
            metric_matrix = self.metric_matrix
            coords = self.coords
            n = self.n

            if metric_matrix is None:
                self.hata.emit("Metric matrix is not initialized. Please create or select a metric first.")
                return

            logger.debug("Hesaplama basladi - metric=%s coords=%s", metric_matrix, coords)
            sonuclar = {}
            raw_sonuclar = {}

            # ── Selective Computation Flags ──
            s = self.selected_keys
            skip_msg = "Hesaplanmadı. Bu çıktıyı seçip hesaplamayı çalıştırın."

            need_buscher = 'buscher' in s
            need_torsion = bool(s & {'torsion', 'torsion_scalars'})
            need_christoffel_calc = bool(s & {'christoffel', 'torsion', 'torsion_scalars', 'riemann', 'riemann_low', 'ricci', 'ricci_scalar', 'einstein', 'schouten', 'weyl', 'kretschmann', 'pontryagin', 'invariants', 'geodezik'})
            need_riemann = bool(s & {'riemann', 'riemann_low', 'ricci', 'ricci_scalar', 'einstein', 'schouten', 'weyl', 'kretschmann', 'pontryagin', 'invariants'})
            need_riemann_low = bool(s & {'riemann_low', 'kretschmann', 'weyl', 'pontryagin', 'invariants'})
            need_ricci = bool(s & {'ricci', 'ricci_scalar', 'einstein', 'schouten', 'weyl', 'invariants'})
            need_ricci_scalar = bool(s & {'ricci_scalar', 'einstein', 'schouten', 'invariants'})
            need_einstein = 'einstein' in s
            need_schouten = bool(s & {'schouten', 'weyl'})
            need_kretschmann = 'kretschmann' in s
            need_weyl = bool(s & {'weyl', 'invariants'})
            need_pontryagin = bool(s & {'pontryagin', 'invariants'})
            need_invariants = 'invariants' in s
            need_geodesic = 'geodezik' in s

            # ── T-Duality ──
            if need_buscher and getattr(self, 'module_mode', 0) == 1 and getattr(self, 'b_ij', None) is not None:
                try:
                    self.ilerleme.emit(2, "T-Duality (Buscher) katsayıları hesaplanıyor...")
                    y = self.isometry_idx
                    gyy = metric_matrix[y, y]
                    if sp.simplify(gyy) == 0:
                        self.hata.emit(f"İzometri yönündeki metrik bileşeni g_{{{coords[y]}{coords[y]}}} sıfır olamaz!\nBuscher dönüşümü için g_kk ≠ 0 gereklidir.")
                        return
                    g_prime, b_prime = self.buscher_transform(metric_matrix, self.b_ij, y)
                    
                    duality_text = f"Seçilen İzometri Yönü: ${sp.latex(coords[y])}$ \\\\\\\\\n"
                    duality_text += f"$g'_{{ij}} = {sp.latex(g_prime)}$ \\\\\\\\\n"
                    duality_text += f"$B'_{{ij}} = {sp.latex(b_prime)}$\n"
                    raw_sonuclar['buscher'] = duality_text
                    sonuclar['buscher'] = self.latex_to_pixmap(duality_text)
                except Exception as e:
                    err_msg = f"T-Duality hesaplama hatası:\n{str(e)}\n\nLütfen metrik, B-alanı ve izometri yönünü kontrol edin."
                    self.hata.emit(err_msg)
                    return
            elif not need_buscher:
                raw_sonuclar['buscher'] = skip_msg
                sonuclar['buscher'] = skip_msg
            else:
                raw_sonuclar['buscher'] = "T-Duality modu aktif edilmedi veya B-alanı yok."
                sonuclar['buscher'] = "T-Duality modu aktif edilmedi veya B-alanı yok."

            # ── Ters Metrik ──
            g_up = None
            gamma = [[[0 for _ in range(n)] for _ in range(n)] for _ in range(n)]
            riemann = {}
            R_low_dict = {}
            ricci = sp.Matrix.zeros(n, n)
            ricci_scalar = 0
            schouten = sp.Matrix.zeros(n, n)
            C_low_dict = {}
            kretschmann = 0

            if need_christoffel_calc:
                self.ilerleme.emit(5, "Ters metrik tensör hesaplanıyor...")
                try:
                    g_up = metric_matrix.inv()
                except Exception:
                    self.hata.emit("Metrik tensörün tersi alınamıyor (Determinant sıfır olabilir).")
                    return
                sonuclar['g_up'] = self.latex_to_pixmap(f"$g^{{ij}} = {sp.latex(g_up)}$")

                # ── Christoffel Sembolleri ──
                self.ilerleme.emit(15, "Christoffel sembolleri hesaplanıyor...")
                christoffel_text = ""
                for k in range(n):
                    for i in range(n):
                        for j in range(i, n):
                            val = 0
                            for m in range(n):
                                term = sp.Rational(1, 2) * g_up[k, m] * (
                                    sp.diff(metric_matrix[j, m], coords[i]) +
                                    sp.diff(metric_matrix[i, m], coords[j]) -
                                    sp.diff(metric_matrix[i, j], coords[m])
                                )
                                val += term
                            res = self.deep_simplify(val)
                            gamma[k][i][j] = res
                            gamma[k][j][i] = res
                            if not (self.hide_zero and res == 0):
                                christoffel_text += f"$\\Gamma^{{{sp.latex(coords[k])}}}_{{{sp.latex(coords[i])}{sp.latex(coords[j])}}} = {sp.latex(res)}$\n"

                if 'christoffel' in s:
                    if not christoffel_text:
                        raw_sonuclar['christoffel'] = "Tüm Levi-Civita sembolleri sıfırdır (düz uzay)."
                        sonuclar['christoffel'] = "Tüm Levi-Civita sembolleri sıfırdır (düz uzay)."
                    else:
                        raw_sonuclar['christoffel'] = christoffel_text
                        sonuclar['christoffel'] = self.latex_to_pixmap(christoffel_text)
                else:
                    raw_sonuclar['christoffel'] = skip_msg
                    sonuclar['christoffel'] = skip_msg
            else:
                raw_sonuclar['christoffel'] = skip_msg
                sonuclar['christoffel'] = skip_msg

            # ── Torsiyon İncelemesi ──
            torsion_tensor = [[[0 for _ in range(n)] for _ in range(n)] for _ in range(n)]
            if need_torsion and need_christoffel_calc:
                if getattr(self, 'module_mode', 0) == 2 and self.connection_str.strip():
                    import re
                    yerel_degiskenler = {str(c): c for c in coords}
                    lines = self.connection_str.split('\n')
                    for line in lines:
                        line = line.strip()
                        if not line:
                            continue
                        m = re.match(r'Gamma\^(\d+)_(\d+)(\d+)\s*=\s*(.+)', line)
                        if m:
                            try:
                                k_idx = int(m.group(1))
                                i_idx = int(m.group(2))
                                j_idx = int(m.group(3))
                                expr = sp.sympify(m.group(4), locals=yerel_degiskenler)
                                gamma[k_idx][i_idx][j_idx] = expr
                            except Exception as e:
                                logger.warning("Connection parse error: %s", e)

                # Torsion T^k_ij = Gamma^k_ij - Gamma^k_ji
                torsion_text = ""
                for k in range(n):
                    for i in range(n):
                        for j in range(i+1, n):
                            T_val = sp.simplify(gamma[k][i][j] - gamma[k][j][i])
                            torsion_tensor[k][i][j] = T_val
                            torsion_tensor[k][j][i] = -T_val
                            if T_val != 0:
                                torsion_text += f"$T^{{{sp.latex(coords[k])}}}_{{{sp.latex(coords[i])}{sp.latex(coords[j])}}} = {sp.latex(T_val)}$\n"

                if 'torsion' in s:
                    if not torsion_text:
                        raw_sonuclar['torsion'] = "Sıfır torsiyon."
                        sonuclar['torsion'] = "Sıfır torsiyon."
                    else:
                        raw_sonuclar['torsion'] = torsion_text
                        sonuclar['torsion'] = self.latex_to_pixmap(torsion_text)
                else:
                    raw_sonuclar['torsion'] = skip_msg
                    sonuclar['torsion'] = skip_msg

                # Torsiyon İnvariantları
                if 'torsion_scalars' in s:
                    T_scalars_text = ""
                    T_ijk = {}
                    for k in range(n):
                        for i in range(n):
                            for j in range(n):
                                if torsion_tensor[k][i][j] != 0:
                                    val = sum(metric_matrix[k, m] * torsion_tensor[m][i][j] for m in range(n))
                                    T_ijk[(k, i, j)] = sp.simplify(val)
                    
                    # T_ijk T^ijk
                    t_square = 0
                    if T_ijk:
                        for (a, b, c), val_low in T_ijk.items():
                            val_up = 0
                            for (k, i, j), t_kij in T_ijk.items():
                                term = g_up[a, k] * g_up[b, i] * g_up[c, j] * t_kij
                                if term != 0:
                                    val_up += term
                            t_square += val_low * val_up
                        t_square = sp.simplify(t_square)
                        T_scalars_text += f"$T_{{ijk}} T^{{ijk}} = {sp.latex(t_square)}$\n"
                    
                    raw_sonuclar['torsion_scalars'] = T_scalars_text if T_scalars_text else "Uygulanamaz."
                    sonuclar['torsion_scalars'] = self.latex_to_pixmap(T_scalars_text) if T_scalars_text else "Uygulanamaz."
                else:
                    raw_sonuclar['torsion_scalars'] = skip_msg
                    sonuclar['torsion_scalars'] = skip_msg
            else:
                raw_sonuclar['torsion'] = skip_msg
                sonuclar['torsion'] = skip_msg
                raw_sonuclar['torsion_scalars'] = skip_msg
                sonuclar['torsion_scalars'] = skip_msg

            # ── Riemann Tensörü ──
            if need_riemann and need_christoffel_calc:
                self.ilerleme.emit(40, "Riemann eğrilik tensörü hesaplanıyor...")
                riemann_text = ""
                for l in range(n):
                    for i in range(n):
                        for j in range(n):
                            for k in range(j + 1, n):
                                term1 = sp.diff(gamma[l][k][i], coords[j])
                                term2 = sp.diff(gamma[l][j][i], coords[k])
                                term3 = sum(gamma[l][j][m] * gamma[m][k][i] for m in range(n))
                                term4 = sum(gamma[l][k][m] * gamma[m][j][i] for m in range(n))
                                res = sp.simplify(term1 - term2 + term3 - term4)
                                if not (self.hide_zero and res == 0):
                                    riemann[(l, i, j, k)] = res
                                    riemann[(l, i, k, j)] = -res
                                    riemann_text += f"$R^{{{sp.latex(coords[l])}}}_{{{sp.latex(coords[i])}{sp.latex(coords[j])}{sp.latex(coords[k])}}} = {sp.latex(res)}$\n"

                if 'riemann' in s:
                    if not riemann_text:
                        raw_sonuclar['riemann'] = "Tüm Riemann tensör bileşenleri sıfırdır (düz uzay)."
                        sonuclar['riemann'] = "Tüm Riemann tensör bileşenleri sıfırdır (düz uzay)."
                    else:
                        raw_sonuclar['riemann'] = riemann_text
                        sonuclar['riemann'] = self.latex_to_pixmap(riemann_text)
                else:
                    raw_sonuclar['riemann'] = skip_msg
                    sonuclar['riemann'] = skip_msg
            else:
                raw_sonuclar['riemann'] = skip_msg
                sonuclar['riemann'] = skip_msg

            # ── Alt İndisli Riemann ──
            if need_riemann_low and need_riemann and need_christoffel_calc:
                self.ilerleme.emit(55, "Alt indisli Riemann tensörü hesaplanıyor...")
                riemann_low_text = ""
                for l in range(n):
                    for i in range(l + 1, n):
                        for j in range(n):
                            for k in range(j + 1, n):
                                val_low = sum(metric_matrix[l, m] * riemann.get((m, i, j, k), 0) for m in range(n))
                                val_low = sp.simplify(val_low)
                                if val_low != 0:
                                    R_low_dict[(l, i, j, k)] = val_low
                                    R_low_dict[(l, i, k, j)] = -val_low
                                    R_low_dict[(i, l, j, k)] = -val_low
                                    R_low_dict[(i, l, k, j)] = val_low
                                    
                if 'riemann_low' in s:
                    for l in range(n):
                        for i in range(n):
                            for j in range(n):
                                for k in range(j + 1, n):
                                    val = R_low_dict.get((l, i, j, k), 0)
                                    if val != 0:
                                        riemann_low_text += f"$R_{{{sp.latex(coords[l])}{sp.latex(coords[i])}{sp.latex(coords[j])}{sp.latex(coords[k])}}} = {sp.latex(val)}$\n"
                    if not riemann_low_text:
                        raw_sonuclar['riemann_low'] = "Tüm alt indisli Riemann bileşenleri sıfırdır."
                        sonuclar['riemann_low'] = "Tüm alt indisli Riemann bileşenleri sıfırdır."
                    else:
                        raw_sonuclar['riemann_low'] = riemann_low_text
                        sonuclar['riemann_low'] = self.latex_to_pixmap(riemann_low_text)
                else:
                    raw_sonuclar['riemann_low'] = skip_msg
                    sonuclar['riemann_low'] = skip_msg
            else:
                raw_sonuclar['riemann_low'] = skip_msg
                sonuclar['riemann_low'] = skip_msg

            # ── Ricci Tensörü ──
            ricci = sp.Matrix.zeros(n, n)
            if need_ricci and need_riemann and need_christoffel_calc:
                self.ilerleme.emit(70, "Ricci tensörü hesaplanıyor...")
                ricci_text = ""
                for i in range(n):
                    for j in range(n):
                        val = sum(riemann.get((l, i, l, j), 0) for l in range(n))
                        ricci[i, j] = sp.simplify(val)
                if 'ricci' in s:
                    for i in range(n):
                        for j in range(i, n): # Ricci is symmetric
                            val = ricci[i, j]
                            if val != 0:
                                ricci_text += f"$R_{{{sp.latex(coords[i])}{sp.latex(coords[j])}}} = {sp.latex(val)}$\n"
                    
                    if not ricci_text:
                        raw_sonuclar['ricci'] = "Tüm Ricci tensör bileşenleri sıfırdır."
                        sonuclar['ricci'] = "Tüm Ricci tensör bileşenleri sıfırdır."
                    else:
                        raw_sonuclar['ricci'] = ricci_text
                        sonuclar['ricci'] = self.latex_to_pixmap(ricci_text)
                else:
                    raw_sonuclar['ricci'] = skip_msg
                    sonuclar['ricci'] = skip_msg
            else:
                raw_sonuclar['ricci'] = skip_msg
                sonuclar['ricci'] = skip_msg

            # ── Ricci Skaleri ──
            ricci_scalar = sp.Integer(0)
            if need_ricci_scalar and need_ricci and need_riemann and need_christoffel_calc:
                self.ilerleme.emit(85, "Ricci skaleri hesaplanıyor...")
                ricci_scalar = sp.simplify(
                    sum(g_up[i, j] * ricci[i, j] for i in range(n) for j in range(n))
                )
                if 'ricci_scalar' in s:
                    raw_sonuclar['ricci_scalar'] = f"$R = {sp.latex(ricci_scalar)}$"
                    sonuclar['ricci_scalar'] = self.latex_to_pixmap(raw_sonuclar['ricci_scalar'])
                else:
                    raw_sonuclar['ricci_scalar'] = skip_msg
                    sonuclar['ricci_scalar'] = skip_msg
            else:
                raw_sonuclar['ricci_scalar'] = skip_msg
                sonuclar['ricci_scalar'] = skip_msg

            # ── Einstein Tensörü ──
            if 'einstein' in s:
                if need_ricci_scalar and need_ricci and need_riemann and need_christoffel_calc:
                    self.ilerleme.emit(92, "Einstein tensörü hesaplanıyor...")
                    einstein = sp.Matrix.zeros(n, n)
                    einstein_text = ""
                    for i in range(n):
                        for j in range(n):
                            einstein[i, j] = sp.simplify(
                                ricci[i, j] - sp.Rational(1, 2) * ricci_scalar * metric_matrix[i, j]
                            )
                    for i in range(n):
                        for j in range(i, n): # Einstein tensor is symmetric
                            val = einstein[i, j]
                            if val != 0:
                                einstein_text += f"$G_{{{sp.latex(coords[i])}{sp.latex(coords[j])}}} = {sp.latex(val)}$\n"

                    if not einstein_text:
                        raw_sonuclar['einstein'] = "Tüm Einstein tensör bileşenleri sıfırdır (Vakum)."
                        sonuclar['einstein'] = "Tüm Einstein tensör bileşenleri sıfırdır (Vakum)."
                    else:
                        raw_sonuclar['einstein'] = einstein_text
                        sonuclar['einstein'] = self.latex_to_pixmap(einstein_text)
                else:
                    raw_sonuclar['einstein'] = skip_msg
                    sonuclar['einstein'] = skip_msg
            else:
                raw_sonuclar['einstein'] = skip_msg
                sonuclar['einstein'] = skip_msg

            # ── Kretschmann Skaleri (K = R_{abcd} R^{abcd}) ──
            if 'kretschmann' in s:
                if need_riemann_low and need_riemann and need_christoffel_calc:
                    self.ilerleme.emit(94, "Kretschmann skaleri hesaplanıyor...")
                    kretschmann = 0
                    if R_low_dict:
                        for (a, b, c, d), R_abcd in R_low_dict.items():
                            R_up = 0
                            for (m, nn, p, q), R_mnpq in R_low_dict.items():
                                term = g_up[a, m] * g_up[b, nn] * g_up[c, p] * g_up[d, q] * R_mnpq
                                if term != 0:
                                    R_up += term
                            if R_up != 0:
                                kretschmann += R_up * R_abcd
                        kretschmann = sp.simplify(kretschmann)
                    raw_sonuclar['kretschmann'] = f"$K = {sp.latex(kretschmann)}$"
                    sonuclar['kretschmann'] = self.latex_to_pixmap(raw_sonuclar['kretschmann'])
                else:
                    raw_sonuclar['kretschmann'] = skip_msg
                    sonuclar['kretschmann'] = skip_msg
            else:
                raw_sonuclar['kretschmann'] = skip_msg
                sonuclar['kretschmann'] = skip_msg

            # ── Schouten Tensörü (P_{ij}) ──
            schouten = sp.Matrix.zeros(n, n)
            if need_schouten and need_ricci_scalar and need_ricci and need_riemann and need_christoffel_calc:
                self.ilerleme.emit(96, "Schouten tensörü hesaplanıyor...")
                schouten_text = ""
                if n >= 3:
                    for i in range(n):
                        for j in range(n):
                            schouten[i, j] = sp.simplify((ricci[i, j] - (ricci_scalar / (2 * (n - 1))) * metric_matrix[i, j]) / (n - 2))
                    
                    if 'schouten' in s:
                        for i in range(n):
                            for j in range(i, n): # Schouten tensor belongs to symmetric class
                                val = schouten[i, j]
                                if val != 0:
                                    schouten_text += f"$P_{{{sp.latex(coords[i])}{sp.latex(coords[j])}}} = {sp.latex(val)}$\n"
                        
                        if not schouten_text:
                            raw_sonuclar['schouten'] = "Tüm Schouten tensör bileşenleri sıfırdır."
                            sonuclar['schouten'] = "Tüm Schouten tensör bileşenleri sıfırdır."
                        else:
                            raw_sonuclar['schouten'] = schouten_text
                            sonuclar['schouten'] = self.latex_to_pixmap(schouten_text)
                    else:
                        raw_sonuclar['schouten'] = skip_msg
                        sonuclar['schouten'] = skip_msg
                else:
                    if 'schouten' in s:
                        raw_sonuclar['schouten'] = "Schouten tensörü n>=3 boyut için tanımlıdır."
                        sonuclar['schouten'] = "Schouten tensörü n>=3 boyut için tanımlıdır."
                    else:
                        raw_sonuclar['schouten'] = skip_msg
                        sonuclar['schouten'] = skip_msg
            else:
                raw_sonuclar['schouten'] = skip_msg
                sonuclar['schouten'] = skip_msg
                raw_sonuclar['schouten'] = "Schouten tensörü n>=3 boyut için tanımlıdır."
                sonuclar['schouten'] = "Schouten tensörü n>=3 boyut için tanımlıdır."

            # ── Weyl Tensörü (C_{lijk}) ──
            C_low_dict = {}
            if 'weyl' in s:
                if need_weyl and need_schouten and need_ricci_scalar and need_ricci and need_riemann and need_christoffel_calc:
                    self.ilerleme.emit(98, "Weyl tensörü hesaplanıyor...")
                    weyl_text = ""
                    if n >= 4:
                        for l in range(n):
                            for i in range(n):
                                for j in range(n):
                                    for k in range(j + 1, n):
                                        R_lijk = R_low_dict.get((l, i, j, k), 0)
                                        term1 = metric_matrix[l, j] * schouten[i, k]
                                        term2 = metric_matrix[l, k] * schouten[i, j]
                                        term3 = metric_matrix[i, k] * schouten[l, j]
                                        term4 = metric_matrix[i, j] * schouten[l, k]
                                        
                                        C_lijk = sp.simplify(R_lijk - (term1 - term2 + term3 - term4))
                                        if C_lijk != 0:
                                            weyl_text += f"$C_{{{sp.latex(coords[l])}{sp.latex(coords[i])}{sp.latex(coords[j])}{sp.latex(coords[k])}}} = {sp.latex(C_lijk)}$\n"
                                            C_low_dict[(l, i, j, k)] = C_lijk
                                            C_low_dict[(l, i, k, j)] = -C_lijk
                                            C_low_dict[(i, l, j, k)] = -C_lijk
                                            C_low_dict[(i, l, k, j)] = C_lijk
                        
                        if not weyl_text:
                            raw_sonuclar['weyl'] = "Tüm Weyl tensör bileşenleri sıfırdır (Konformal düz uzay)."
                            sonuclar['weyl'] = "Tüm Weyl tensör bileşenleri sıfırdır (Konformal düz uzay)."
                        else:
                            raw_sonuclar['weyl'] = weyl_text
                            sonuclar['weyl'] = self.latex_to_pixmap(weyl_text)
                    else:
                        raw_sonuclar['weyl'] = "Weyl tensörü n>=4 boyut için tanımlıdır."
                        sonuclar['weyl'] = "Weyl tensörü n>=4 boyut için tanımlıdır."
                else:
                    raw_sonuclar['weyl'] = skip_msg
                    sonuclar['weyl'] = skip_msg
            else:
                raw_sonuclar['weyl'] = skip_msg
                sonuclar['weyl'] = skip_msg

            # ── Genel İnvariantlar + Kontraksiyonlar ──
            if 'invariants' in s:
                if need_invariants and need_ricci_scalar and need_ricci and need_riemann and need_christoffel_calc:
                    self.ilerleme.emit(98, "Skaler invariantlar (Ricci, Weyl, Chern-Pontryagin) hesaplanıyor...")
                    invariants_text = f"Ricci Skaleri: $R = {sp.latex(ricci_scalar)}$ \\\\\\\\\n"
                    
                    # Ricci Contraction
                    ricci_sq = 0
                    for i in range(n):
                        for j in range(n):
                            if ricci[i, j] != 0:
                                term_up = sum(g_up[i, a] * g_up[j, b] * ricci[a, b] for a in range(n) for b in range(n))
                                ricci_sq += ricci[i, j] * term_up
                    ricci_sq = sp.simplify(ricci_sq)
                    invariants_text += f"Ricci Kontraksiyonu: $R_{{ab}} R^{{ab}} = {sp.latex(ricci_sq)}$ \\\\\\\\\n"

                    # Weyl Contraction
                    if not C_low_dict and n >= 4 and need_schouten and need_ricci_scalar and need_ricci and need_riemann and need_christoffel_calc:
                        for l in range(n):
                            for i in range(n):
                                for j in range(n):
                                    for k in range(j + 1, n):
                                        R_lijk = R_low_dict.get((l, i, j, k), 0)
                                        term1 = metric_matrix[l, j] * schouten[i, k]
                                        term2 = metric_matrix[l, k] * schouten[i, j]
                                        term3 = metric_matrix[i, k] * schouten[l, j]
                                        term4 = metric_matrix[i, j] * schouten[l, k]
                                        C_lijk = sp.simplify(R_lijk - (term1 - term2 + term3 - term4))
                                        if C_lijk != 0:
                                            C_low_dict[(l, i, j, k)] = C_lijk
                                            C_low_dict[(l, i, k, j)] = -C_lijk
                                            C_low_dict[(i, l, j, k)] = -C_lijk
                                            C_low_dict[(i, l, k, j)] = C_lijk

                    weyl_sq = 0
                    if C_low_dict:
                        for (a, b, c, d), C_abcd in C_low_dict.items():
                            C_up = 0
                            for (m, nn, p, q), C_mnpq in C_low_dict.items():
                                term = g_up[a, m] * g_up[b, nn] * g_up[c, p] * g_up[d, q] * C_mnpq
                                if term != 0:
                                    C_up += term
                            if C_up != 0:
                                weyl_sq += C_up * C_abcd
                        weyl_sq = sp.simplify(weyl_sq)
                        invariants_text += f"Weyl Kontraksiyonu: $C_{{abcd}} C^{{abcd}} = {sp.latex(weyl_sq)}$ \\\\\\\\\n"
                    else:
                        invariants_text += f"Weyl Kontraksiyonu: $n<4$ veya $C_{{abcd}}=0$ \\\\\\\\\n"
                        
                    raw_sonuclar['invariants'] = invariants_text
                    sonuclar['invariants'] = self.latex_to_pixmap(invariants_text)
                else:
                    raw_sonuclar['invariants'] = skip_msg
                    sonuclar['invariants'] = skip_msg
            else:
                raw_sonuclar['invariants'] = skip_msg
                sonuclar['invariants'] = skip_msg

            # Chern-Pontryagin
            if 'pontryagin' in s:
                if need_pontryagin and need_riemann_low and need_riemann and need_christoffel_calc:
                    pontryagin = 0
                    pontryagin_text = ""
                    if n == 4 and R_low_dict:
                        try:
                            sqrt_g = sp.sqrt(sp.simplify(sp.Abs(metric_matrix.det())))
                            from sympy import LeviCivita
                            for a in range(n):
                                for b in range(n):
                                    for c in range(n):
                                        for d in range(n):
                                            lc = LeviCivita(a,b,c,d)
                                            if lc == 0: continue
                                            for p in range(n):
                                                for q in range(n):
                                                    for r in range(n):
                                                        for s in range(n):
                                                            term1 = R_low_dict.get((a, b, p, q), 0)
                                                            term2 = R_low_dict.get((c, d, r, s), 0)
                                                            if term1 != 0 and term2 != 0:
                                                                pontryagin += lc * g_up[p, r] * g_up[q, s] * term1 * term2
                            pontryagin = sp.simplify(pontryagin / (2 * sqrt_g))
                            pontryagin_text = f"$P = {sp.latex(pontryagin)}$"
                        except Exception as e:
                            pontryagin_text = "Hesaplama hatasi"
                    
                    if pontryagin_text:
                        raw_sonuclar['pontryagin'] = pontryagin_text
                        sonuclar['pontryagin'] = self.latex_to_pixmap(pontryagin_text)
                        if 'invariants' in s and 'invariants' in raw_sonuclar and raw_sonuclar['invariants'] != skip_msg:
                            raw_sonuclar['invariants'] += f"Chern-Pontryagin: $P = {sp.latex(pontryagin)}$ \\\\\\\\\n"
                            sonuclar['invariants'] = self.latex_to_pixmap(raw_sonuclar['invariants'])
                    else:
                        raw_sonuclar['pontryagin'] = f"Chern-Pontryagin skaleri sadece 4 boyutlu manifoldlar için tanımlıdır. Mevcut boyut: {n}."
                        sonuclar['pontryagin'] = f"Chern-Pontryagin skaleri sadece 4 boyutlu manifoldlar için tanımlıdır. Mevcut boyut: {n}."
                        if 'invariants' in s and 'invariants' in raw_sonuclar and raw_sonuclar['invariants'] != skip_msg:
                            raw_sonuclar['invariants'] += f"Chern-Pontryagin: Sadece n=4 için geçerlidir (Mevcut n={n}) \\\\\\\\\n"
                            sonuclar['invariants'] = self.latex_to_pixmap(raw_sonuclar['invariants'])
                else:
                    raw_sonuclar['pontryagin'] = skip_msg
                    sonuclar['pontryagin'] = skip_msg
            else:
                raw_sonuclar['pontryagin'] = skip_msg
                sonuclar['pontryagin'] = skip_msg

            # ── Geodezik Denklemleri (d^2x^l / d\tau^2 + ... = 0) ──
            if 'geodezik' in s:
                if need_christoffel_calc:
                    self.ilerleme.emit(99, "Geodezik denklemleri derleniyor...")
                    geodezik_text = ""
                    dx = [sp.Symbol(f"\\dot{{{sp.latex(c)}}}") for c in coords]
                    for k in range(n):
                        rhs = 0
                        for i in range(n):
                            for j in range(n):
                                rhs += gamma[k][i][j] * dx[i] * dx[j]
                        
                        rhs = sp.simplify(-rhs)
                        lhs = sp.Symbol(f"\\ddot{{{sp.latex(coords[k])}}}")
                        # Eq form: \ddot{x} = ...
                        geodezik_text += f"$$ {sp.latex(sp.Eq(lhs, rhs))} $$\n"
                    
                    raw_sonuclar['geodezik'] = geodezik_text
                    sonuclar['geodezik'] = self.latex_to_pixmap(geodezik_text)
                else:
                    raw_sonuclar['geodezik'] = skip_msg
                    sonuclar['geodezik'] = skip_msg
            else:
                raw_sonuclar['geodezik'] = skip_msg
                sonuclar['geodezik'] = skip_msg


            # ── VALIDATION ──
            validation_passed = False
            validation_msg = ""
            
            # Detect Preset by checking dimension and metric string
            # This is a basic detection based on metric structure
            is_minkowski = False
            is_schwarzschild = False
            is_desitter = False
            
            metric_str = str(metric_matrix)
            diag = list(metric_matrix.diagonal())
            minkowski_diag = [sp.Integer(-1), sp.Integer(1), sp.Integer(1), sp.Integer(1)]
            if "exp(2*H*t)" in metric_str and n in (4, 11):
                is_desitter = True
            elif ("2*M/r" in metric_str and n == 4) or ("mu/r**2" in metric_str and n == 5):
                is_schwarzschild = True
            elif n == 4 and all(sp.simplify(diag[i] - minkowski_diag[i]) == 0 for i in range(4)):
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
                # In D-dimensional de Sitter space, Ricci scalar is D(D-1)H**2.
                from sympy import symbols
                H = symbols('H', real=self.assumptions, positive=self.assumptions)
                expected_scalar = n * (n - 1) * H**2
                if sp.simplify(ricci_scalar - expected_scalar) == 0 or str(expected_scalar) in str(ricci_scalar):
                    validation_passed = True
                    validation_msg = f"Validation Passed ✓ ({n}D de Sitter: R = {sp.latex(expected_scalar)})"
                else:
                    validation_msg = f"Validation Failed ✗ ({n}D de Sitter: R != {expected_scalar}, R={ricci_scalar})"
            else:
                validation_passed = True
                validation_msg = "Özel Metrik (Doğrulama Atlandı)"
            
            raw_sonuclar['validation'] = validation_msg


            end_time = time.time()
            elapsed_ms = (end_time - start_time) * 1000
            
            logger.debug("Hesaplama bitti - sure=%.1f ms", elapsed_ms)
            raw_sonuclar['calc_time_ms'] = elapsed_ms

            
            self.ilerleme.emit(100, f"Hesaplama tamamlandı! ✓ ({elapsed_ms:.1f} ms)")
            self.sonuc.emit(sonuclar, raw_sonuclar)

        except Exception as e:
            self.hata.emit(str(e))


# ─── Ana Pencere ─────────────────────────────────────────────────────────────

class AnaPencere(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TensorForge")
        self.setMinimumSize(920, 640)
        self.resize(1180, 760)
        self.metrik_inputs = []
        self.bfield_inputs = []
        self.thread = None
        self.last_state_hash = None
        self.cached_pixmaps = None
        self.cached_raw = None
        self._init_ui()

    def _init_ui(self):
        self.spinner_timer = QTimer(self)
        self.spinner_timer.timeout.connect(self._animate_spinner)
        self.spinner_frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        self.spinner_idx = 0

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(20, 16, 20, 16)
        main_layout.setSpacing(12)

        # ── Başlık ──
        header = QWidget()
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(8, 0, 0, 0)
        header_layout.setSpacing(0)

        emoji_title = QLabel("TensorForge")
        emoji_title.setObjectName("titleLabel")
        header_layout.addWidget(emoji_title)
        main_layout.addWidget(header)

        # ── Ana Splitter ──
        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(1)
        splitter.setChildrenCollapsible(False)

        # ════════════ MODÜL MENÜSÜ ════════════
        self.modul_menu = QListWidget()
        self.modul_menu.setFixedWidth(170)
        self.module_mode = 0
        self.modul_menu.addItems([
            "GR & Curvature", 
            "T-Duality",
            "Torsion"
        ])
        self.modul_menu.currentRowChanged.connect(self._module_changed)
        splitter.addWidget(self.modul_menu)

        # ════════════ SOL PANEL ════════════
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 6, 0)
        left_layout.setSpacing(10)

        # ── Boyut ve Koordinat ──
        params_group = QGroupBox("Uzay Parametreleri")
        params_layout = QVBoxLayout(params_group)
        params_layout.setSpacing(10)

        # ── Hazır Şablonlar (Presets) ──
        preset_grid = QGridLayout()
        preset_grid.setSpacing(6)
        
        btn_mins = HoverButton("4D Minkowski", "#20262d", "#2a3440")
        btn_mins.clicked.connect(lambda: self._apply_preset(1))
        
        btn_schw = HoverButton("4D Schwarzschild", "#20262d", "#2a3440")
        btn_schw.clicked.connect(lambda: self._apply_preset(2))
        
        btn_ds_4d = HoverButton("4D de Sitter", "#20262d", "#2a3440")
        btn_ds_4d.clicked.connect(lambda: self._apply_preset(3))
        
        btn_tangherlini = HoverButton("5D Black Hole", "#20262d", "#2a3440")
        btn_tangherlini.clicked.connect(lambda: self._apply_preset(4))

        btn_ds_11d = HoverButton("11D de Sitter", "#20262d", "#2a3440")
        btn_ds_11d.clicked.connect(lambda: self._apply_preset(5))
        
        btn_custom = HoverButton("Özel", "#20262d", "#2a3440")
        btn_custom.clicked.connect(lambda: self._apply_preset(0))

        preset_buttons = [btn_mins, btn_schw, btn_ds_4d, btn_tangherlini, btn_ds_11d, btn_custom]
        for idx, button in enumerate(preset_buttons):
            button.setMinimumHeight(36)
            preset_grid.addWidget(button, idx // 3, idx % 3)
        
        params_layout.addLayout(preset_grid)

        # Boyut satırı
        dim_row = QHBoxLayout()
        dim_label = QLabel("Boyut (n):")
        dim_label.setStyleSheet("font-weight: bold; color: #d7dde5;")
        self.spin_boyut = QSpinBox()
        self.spin_boyut.setRange(2, 11)
        self.spin_boyut.setValue(2)
        self.spin_boyut.setFixedWidth(80)
        self.spin_boyut.valueChanged.connect(self._check_dimension_warning)
        dim_row.addWidget(dim_label)
        dim_row.addWidget(self.spin_boyut)
        
        self.lbl_dim_warning = QLabel("High-dimensional symbolic tensor calculations may take a long time.")
        self.lbl_dim_warning.setStyleSheet("color: #c9a15d; font-size: 11px;")
        self.lbl_dim_warning.setWordWrap(True)
        self.lbl_dim_warning.setVisible(False)
        dim_row.addWidget(self.lbl_dim_warning)
        
        dim_row.addStretch()
        params_layout.addLayout(dim_row)

        # Koordinat satırı
        coord_row = QHBoxLayout()
        coord_label = QLabel("Koordinatlar:")
        coord_label.setStyleSheet("font-weight: bold; color: #d7dde5;")
        self.txt_koordinat = QLineEdit()
        self.txt_koordinat.setPlaceholderText("Örn: r, theta  veya  t, r, theta, phi")
        self.txt_koordinat.setToolTip("Koordinat formatı: virgülle ayrılmış semboller. Örn: t, r, theta, phi")
        coord_row.addWidget(coord_label)
        coord_row.addWidget(self.txt_koordinat, 1)
        params_layout.addLayout(coord_row)

        # Bilgilendirme ve Yardım satırı (görünür text ve buton)
        help_row = QHBoxLayout()
        self.lbl_coord_hint = QLabel("Format: SymPy/Python syntax → use *, **, sin(), cos(), exp(), a(t)")
        self.lbl_coord_hint.setStyleSheet("color: #98a3af; font-size: 11px; padding-top: 2px;")
        self.lbl_coord_hint.setWordWrap(True)
        
        self.btn_help = QPushButton("Yardım / Format")
        self.btn_help.setStyleSheet("background-color: #20262d; color: #8fb4d8; font-weight: bold; padding: 4px 10px; border: 1px solid #2a3038; border-radius: 6px;")
        self.btn_help.setCursor(Qt.PointingHandCursor)
        self.btn_help.clicked.connect(self._show_help_dialog)
        self.btn_help.setToolTip("Giriş Formatı Yardım Pop-up'ını Aç")
        
        help_row.addWidget(self.lbl_coord_hint, 1)
        help_row.addWidget(self.btn_help)
        params_layout.addLayout(help_row)

        left_layout.addWidget(params_group)

        # ── Metrik Tensör ──
        metrik_group = QGroupBox()
        metrik_inner_layout = QVBoxLayout(metrik_group)
        metrik_inner_layout.setSpacing(8)

        # Custom Header inside QGroupBox for title and "?" button side-by-side
        metrik_title_row = QHBoxLayout()
        title_lbl = QLabel("Metric Tensor (g_ij)")
        title_lbl.setStyleSheet("font-weight: bold; color: #d7dde5; font-size: 14px;")
        
        self.btn_help_metric_title = QPushButton("?")
        self.btn_help_metric_title.setFixedSize(20, 20)
        self.btn_help_metric_title.setStyleSheet("background-color: #20262d; color: #8fb4d8; font-weight: bold; font-size: 12px; border: 1px solid #2a3038; border-radius: 10px;")
        self.btn_help_metric_title.clicked.connect(self._show_help_dialog)
        self.btn_help_metric_title.setCursor(Qt.PointingHandCursor)
        self.btn_help_metric_title.setToolTip("Metrik giriş formatı kurallarını ve geçerli SymPy sözdizimini göster")
        
        metrik_title_row.addWidget(title_lbl)
        metrik_title_row.addWidget(self.btn_help_metric_title)
        metrik_title_row.addStretch()
        metrik_inner_layout.addLayout(metrik_title_row)

        # Oluştur butonu satırı
        btn_row = QHBoxLayout()
        self.btn_olustur = QPushButton("Matris Oluştur")
        self.btn_olustur.setObjectName("btnOlustur")
        self.btn_olustur.clicked.connect(self.matris_olustur)
        self.btn_olustur.setCursor(Qt.PointingHandCursor)
        self.btn_olustur.setToolTip("Belirtilen boyut ve koordinatlara göre metrik matris hücrelerini oluşturur")
        btn_row.addWidget(self.btn_olustur)
        
        # Metric Help Button (near metric matrix input section)
        self.btn_help_metric = HoverButton("?", "#20262d", "#2a3440")
        self.btn_help_metric.setToolTip("Metrik giriş formatı kurallarını ve geçerli SymPy sözdizimini göster")
        self.btn_help_metric.setFixedSize(24, 24)
        self.btn_help_metric.setStyleSheet("font-weight: bold; font-size: 14px; border-radius: 12px; border: 1px solid #2a3038;")
        self.btn_help_metric.clicked.connect(self._show_help_dialog)
        btn_row.addWidget(self.btn_help_metric)
        
        btn_row.addStretch()

        hint = QLabel("Koordinatları girip matris oluşturun")
        hint.setObjectName("sectionHeader")
        hint.setWordWrap(True)
        btn_row.addWidget(hint)
        metrik_inner_layout.addLayout(btn_row)

        self.metrik_container = QWidget()
        self.metrik_grid = QGridLayout(self.metrik_container)
        self.metrik_grid.setSpacing(6)
        
        self.metrik_scroll = QScrollArea()
        self.metrik_scroll.setWidgetResizable(True)
        self.metrik_scroll.setMinimumHeight(150)
        self.metrik_scroll.setFrameShape(QFrame.NoFrame)
        self.metrik_scroll.setWidget(self.metrik_container)
        metrik_inner_layout.addWidget(self.metrik_scroll)
        
        # Format Info Field (Read-only format hint under the metric matrix input)
        self.lbl_metrik_hint = QLabel("Format İpucu: Çarpım için '*', Kuvvet için '**' kullanın (Örn: r**2, sin(theta)**2)")
        self.lbl_metrik_hint.setStyleSheet("color: #98a3af; font-size: 11px; padding: 4px;")
        self.lbl_metrik_hint.setWordWrap(True)
        self.lbl_metrik_hint.setToolTip("SymPy formatında geçerli matematik ifadeleri girin.")
        metrik_inner_layout.addWidget(self.lbl_metrik_hint)
        
        left_layout.addWidget(metrik_group)

        # ── T-Duality Panel ──
        self.t_duality_group = QGroupBox("T-Duality (Buscher Transformation)")
        t_layout = QVBoxLayout(self.t_duality_group)
        t_layout.setSpacing(10)
        
        # Section 2: Kalb-Ramond Field
        bfield_header = QLabel("Kalb–Ramond Field (B_ij)")
        bfield_header.setStyleSheet("color: #8fb4d8; font-weight: bold; font-size: 14px;")
        bfield_header.setToolTip("Antisymmetric 2-form field used in string theory and T-duality")
        
        bfield_subtitle = QLabel("Antisymmetric tensor required for T-duality")
        bfield_subtitle.setStyleSheet("color: #98a3af; font-size: 12px;")
        bfield_subtitle.setWordWrap(True)
        
        t_layout.addWidget(bfield_header)
        t_layout.addWidget(bfield_subtitle)
        
        self.bfield_container = QWidget()
        self.bfield_grid = QGridLayout(self.bfield_container)
        self.bfield_grid.setSpacing(6)
        self.bfield_scroll = QScrollArea()
        self.bfield_scroll.setWidgetResizable(True)
        self.bfield_scroll.setMinimumHeight(130)
        self.bfield_scroll.setFrameShape(QFrame.NoFrame)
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
        
        self.lbl_b_validation = QLabel("")
        self.lbl_b_validation.setStyleSheet("color: #98a3af; font-size: 12px;")
        t_layout.addWidget(self.lbl_b_validation)
        
        # Section 3: Isometry Direction
        t_combo_row = QHBoxLayout()
        t_combo_lbl = QLabel("Isometry Direction:")
        t_combo_lbl.setStyleSheet("font-weight: bold; color: #d7dde5;")
        self.combo_isometry = QComboBox()
        t_combo_row.addWidget(t_combo_lbl)
        t_combo_row.addWidget(self.combo_isometry, 1)
        t_layout.addLayout(t_combo_row)
        
        # Section 4: Run Buscher Transformation
        self.btn_run_buscher = QPushButton("Run Buscher Transformation")
        self.btn_run_buscher.setObjectName("btnRunBuscher")
        self.btn_run_buscher.clicked.connect(self.hesapla)
        self.btn_run_buscher.setCursor(Qt.PointingHandCursor)
        self.btn_run_buscher.setStyleSheet("background-color: #29384a; color: white; border: 1px solid #3b5873; border-radius: 6px; padding: 8px 12px; font-weight: bold;")
        t_layout.addWidget(self.btn_run_buscher)
        
        self.t_duality_group.setVisible(False)
        left_layout.addWidget(self.t_duality_group)

        # ── Torsiyon & Bağlantı Text ──
        self.torsion_group = QGroupBox("Affine Bağlantı Γᵏᵢⱼ (Opsiyonel)")
        torsion_layout = QVBoxLayout(self.torsion_group)
        torsion_hint = QLabel(
            "Levi-Civita dışındaki bağlantı bileşenlerini girin. "
            "Boş bırakılırsa standart GR varsayımıyla torsiyon sıfır çıkar."
        )
        torsion_hint.setStyleSheet("color: #98a3af; font-size: 13px;")
        torsion_hint.setWordWrap(True)
        torsion_layout.addWidget(torsion_hint)
        self.txt_connection = QTextEdit()
        self.txt_connection.setPlaceholderText("Örn:\nGamma^0_12 = r\nGamma^0_21 = -r")
        self.txt_connection.setMinimumHeight(120)
        self.txt_connection.setMaximumHeight(170)
        torsion_layout.addWidget(self.txt_connection)
        self.torsion_group.setVisible(False)
        left_layout.addWidget(self.torsion_group)

        # ── Butonlar ──
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.btn_hesapla = QPushButton("Hesapla")
        self.btn_hesapla.setObjectName("btnHesapla")
        self.btn_hesapla.clicked.connect(self.hesapla)
        self.btn_hesapla.setCursor(Qt.PointingHandCursor)

        self.btn_temizle = QPushButton("Temizle")
        self.btn_temizle.setObjectName("btnTemizle")
        self.btn_temizle.clicked.connect(self.temizle)
        self.btn_temizle.setCursor(Qt.PointingHandCursor)

        btn_layout.addWidget(self.btn_hesapla, 2)
        btn_layout.addWidget(self.btn_temizle, 1)
        left_layout.addLayout(btn_layout)

        # ── İlerleme Çubuğu ──
        self.progress = QProgressBar()
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(8)
        self.progress.setVisible(False)
        left_layout.addWidget(self.progress)
        
        # ── Assumptions Toggle ──
        self.chk_assumptions = QCheckBox("SymPy Varsayımları: 'real', 'positive' (Sadeleştirmeyi Güçlendirir)")
        self.chk_assumptions.setChecked(True)
        self.chk_assumptions.setStyleSheet("padding-left: 4px;")
        left_layout.addWidget(self.chk_assumptions)
        
        self.chk_hide_zero = QCheckBox("Hide zero components")
        self.chk_hide_zero.setChecked(True)
        self.chk_hide_zero.setStyleSheet("padding-left: 4px; color: #98a3af;")
        left_layout.addWidget(self.chk_hide_zero)

        self.lbl_durum = QLabel("")
        self.lbl_durum.setStyleSheet("color: #98a3af; font-size: 12px; padding-left: 4px;")
        self.lbl_durum.setVisible(False)
        left_layout.addWidget(self.lbl_durum)

        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setFrameShape(QFrame.NoFrame)
        left_scroll.setWidget(left_panel)
        splitter.addWidget(left_scroll)

        # ════════════ SAĞ PANEL (Sonuçlar) ════════════
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(6, 0, 0, 0)
        right_layout.setSpacing(8)

        # ── Dışa Aktar Butonu ──
        top_right_layout = QHBoxLayout()
        top_right_layout.addStretch()

        self.btn_export = QPushButton("LaTeX Kopyala")
        self.btn_export.clicked.connect(self._export_latex)
        self.btn_export.setStyleSheet("background-color: #20262d; color: #d7dde5; border: 1px solid #2a3038; border-radius: 6px; padding: 6px 16px; font-weight: bold;")
        self.btn_export.setCursor(Qt.PointingHandCursor)
        self.btn_export.setEnabled(False) # Sadece hesaplandıktan sonra açılacak
        
        self.lbl_calc_time = QLabel("")
        self.lbl_calc_time.setStyleSheet("color: #98a3af; font-size: 13px; font-weight: bold;")
        self.lbl_validation = QLabel("")
        self.lbl_validation.setWordWrap(True)
        
        top_right_layout.addWidget(self.lbl_validation)
        top_right_layout.addWidget(self.lbl_calc_time)
        top_right_layout.addWidget(self.btn_export)

        right_layout.addLayout(top_right_layout)

        # ── Dikey Sekme / Menu Yapısı ──
        tab_container = QWidget()
        tab_layout = QHBoxLayout(tab_container)
        tab_layout.setContentsMargins(0,0,0,0)
        tab_layout.setSpacing(10)
        
        result_nav = QWidget()
        result_nav.setFixedWidth(180)
        result_nav_layout = QVBoxLayout(result_nav)
        result_nav_layout.setContentsMargins(0, 0, 0, 0)
        result_nav_layout.setSpacing(6)

        self.chk_all_results = QCheckBox("Tümünü Hesapla")
        self.chk_all_results.setChecked(True)
        self.chk_all_results.setStyleSheet(
            "font-weight: bold; color: #8fb4d8; padding: 8px 10px; "
            "background-color: #15191e; border: 1px solid #2a3038; border-radius: 6px;"
        )
        self.chk_all_results.stateChanged.connect(self._toggle_all_result_checkboxes)
        result_nav_layout.addWidget(self.chk_all_results)

        self.list_widget = QListWidget()
        self.list_widget.setFixedWidth(180)
        self.stack_widget = QStackedWidget()
        
        result_nav_layout.addWidget(self.list_widget, 1)
        tab_layout.addWidget(result_nav)
        tab_layout.addWidget(self.stack_widget, 1)

        self.list_widget.currentRowChanged.connect(self.stack_widget.setCurrentIndex)
        right_layout.addWidget(tab_container, 1)

        # Sekme İsimleri ve İçerikleri
        self.tab_data = {
            "Christoffel (Γ)": ("christoffel", "Γᵏᵢⱼ Christoffel Sembolleri"),
            "Torsiyon (T)": ("torsion", "Tᵏᵢⱼ Torsiyon Tensörü"),
            "Riemann (R)": ("riemann", "Rˡᵢⱼₖ Riemann Eğrilik Tensörü"),
            "Riemann (Alt)": ("riemann_low", "Rₗᵢⱼₖ Alt İndisli Riemann"),
            "Ricci Tensörü": ("ricci", "Rᵢⱼ Ricci Tensörü"),
            "Ricci Skaleri": ("ricci_scalar", "R — Ricci Skaleri"),
            "Einstein (G)": ("einstein", "Gᵢⱼ Einstein Tensörü"),
            "Schouten (P)": ("schouten", "Pᵢⱼ Schouten Tensörü"),
            "Weyl (C)": ("weyl", "Cₗᵢⱼₖ Weyl Eğrilik Tensörü"),
            "Kretschmann": ("kretschmann", "K — Kretschmann Skaleri"),
            "Chern-Pontryagin": ("pontryagin", "P — Chern-Pontryagin Skaleri"),
            "Genel İnvariantlar": ("invariants", "Diğer Kontraksiyonlar ve İnvariantlar"),
            "Torsiyon İnvariant.": ("torsion_scalars", "Torsiyon Skalerleri"),
            "Geodezik Denklem": ("geodezik", "Geodezik Diferansiyel Denklemi"),
            "T-Duality (Buscher)": ("buscher", "T-Duality Dönüşümleri g'ᵢⱼ, B'ᵢⱼ"),
        }
        self.gr_result_keys = {
            "christoffel", "riemann", "riemann_low", "ricci", "ricci_scalar",
            "einstein", "schouten", "weyl", "kretschmann", "pontryagin",
            "invariants", "geodezik"
        }
        self.t_duality_result_keys = {"buscher"}
        self.torsion_result_keys = {"christoffel", "torsion", "torsion_scalars"}

        self.image_labels = {}
        self.result_checkboxes = {}
        self.result_items = {}
        self.raw_results = {} # Dışa aktarma için çiğ metinler
        for tab_name, (key, desc) in self.tab_data.items():
            item = QListWidgetItem()
            item.setSizeHint(QSize(176, 38))
            self.list_widget.addItem(item)
            self.result_items[key] = item

            cb_result = QCheckBox(tab_name)
            cb_result.setChecked(True)
            cb_result.setStyleSheet("QCheckBox { color: #d7dde5; font-weight: bold; padding-left: 4px; }")
            cb_result.stateChanged.connect(self._on_result_checkbox_changed)
            cb_result.clicked.connect(lambda _checked=False, _item=item: self.list_widget.setCurrentItem(_item))
            self.result_checkboxes[key] = cb_result
            self.list_widget.setItemWidget(item, cb_result)
            
            # Stack paneline eklenecek içerik sayfası
            page_widget = QWidget()
            page_layout = QVBoxLayout(page_widget)
            page_layout.setContentsMargins(12, 12, 12, 12)


            # Card Container for Results
            card = CardWidget()
            card_layout = card.layout
            
            # Header layout for Title
            header_layout = QHBoxLayout()
            title_label = QLabel(desc)
            title_label.setStyleSheet("color: #8fb4d8; font-weight: bold; font-size: 16px;")
            title_label.setWordWrap(True)
            header_layout.addWidget(title_label)
            header_layout.addStretch()
            card_layout.addLayout(header_layout)

            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)

            scroll_area.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")

            content_label = QLabel()
            content_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
            content_label.setStyleSheet("padding: 10px; font-size: 15px;")
            content_label.setText("<i>Henüz hesaplanmadı...</i>")
            
            scroll_area.setWidget(content_label)
            card_layout.addWidget(scroll_area)
            
            page_layout.addWidget(card)

            self.image_labels[key] = content_label
            self.stack_widget.addWidget(page_widget)

        # İlk seçeneği aktive et
        if self.list_widget.count() > 0:
            self.list_widget.setCurrentRow(0)

        splitter.addWidget(right_panel)

        splitter.setSizes([170, 420, 590])
        main_layout.addWidget(splitter, 1)

        # ── Preset Yükleyici Formatı ──
        self._apply_preset(0)
        self.modul_menu.setCurrentRow(0)
        self._apply_module_result_scope()

    # ── Sidebar Modül Seçimi ──

    def _check_dimension_warning(self, value):
        if hasattr(self, 'lbl_dim_warning'):
            self.lbl_dim_warning.setVisible(value > 6)
        if value > 6:
            heavy_keys = ['riemann_low', 'weyl', 'kretschmann', 'pontryagin', 'invariants']
            uncheck_occurred = False
            for key in heavy_keys:
                if hasattr(self, 'result_checkboxes') and key in self.result_checkboxes:
                    if self.result_checkboxes[key].isChecked():
                        self.result_checkboxes[key].setChecked(False)
                        uncheck_occurred = True
            if uncheck_occurred:
                QMessageBox.information(
                    self, 
                    "Yüksek Boyut Uyarısı", 
                    f"Boyut {value} olarak seçildi.\n\nYüksek boyutlu sembolik hesaplamalarda performansı korumak için alt indisli Riemann ve ağır invariant hesapları otomatik olarak devre dışı bırakıldı. İsterseniz bunları manuel olarak tekrar seçebilirsiniz."
                )

    def _show_help_dialog(self):
        msg = QMessageBox(self)
        msg.setWindowTitle("Yardım / Giriş Formatı Rehberi")
        msg.setIcon(QMessageBox.Information)
        msg.setStyleSheet("""
            QMessageBox {
                background-color: #171b20;
                color: #d7dde5;
            }
            QLabel {
                color: #d7dde5;
                font-size: 13px;
            }
            QPushButton {
                background-color: #20262d;
                color: #d7dde5;
                border: 1px solid #2a3038;
                border-radius: 6px;
                padding: 6px 12px;
                min-width: 80px;
                font-weight: bold;
            }
        """)
        
        text = (
            "GEÇERLİ GİRİŞ FORMATI (VALID SYMPY INPUT FORMAT)\n\n"
            "Kurallar:\n"
            "• Üs alma (kuvvet) işlemleri için her zaman ** kullanın (NOT ^)\n"
            "• Çarpma işlemleri için her zaman * kullanın (implicit multiplication is not allowed)\n"
            "• Kapalı/örtülü çarpım kullanmayın (örn: 2*t yazın, 2t yazmayın)\n\n"
            "Kullanabileceğiniz Fonksiyonlar:\n"
            "• sin(theta), cos(theta), exp(2*H*t), a(t)\n\n"
            "Doğru Örnekler (Correct Examples):\n"
            "• r**2\n"
            "• sin(theta)**2\n"
            "• exp(2*H*t)\n"
            "• 1/(1 - 2*M/r)\n\n"
            "Yanlış Örnekler (Wrong Examples):\n"
            "• r^2\n"
            "• 2Ht\n"
            "• e^(2Ht)\n"
            "• sin²(theta)"
        )
        msg.setText(text)
        msg.exec_()

    def _toggle_all_result_checkboxes(self, state):
        if getattr(self, '_toggling_all_results', False):
            return
        self._toggling_all_results = True
        checked = (state == Qt.Checked)
        for cb in self.result_checkboxes.values():
            if cb.isEnabled():
                cb.setChecked(checked)
        self._toggling_all_results = False

    def _on_result_checkbox_changed(self, state):
        if getattr(self, '_toggling_all_results', False):
            return
        enabled_boxes = [cb for cb in self.result_checkboxes.values() if cb.isEnabled()]
        if not enabled_boxes:
            return
        self._toggling_all_results = True
        all_checked = all(cb.isChecked() for cb in enabled_boxes)
        all_unchecked = all(not cb.isChecked() for cb in enabled_boxes)
        if all_checked:
            self.chk_all_results.setCheckState(Qt.Checked)
        elif all_unchecked:
            self.chk_all_results.setCheckState(Qt.Unchecked)
        else:
            self.chk_all_results.setCheckState(Qt.PartiallyChecked)
        self._toggling_all_results = False

    def get_selected_keys(self):
        selected = set()
        if hasattr(self, 'result_checkboxes'):
            for key, cb in self.result_checkboxes.items():
                if cb.isEnabled() and cb.isChecked():
                    selected.add(key)
        return selected

    def _active_result_keys(self):
        mode = getattr(self, 'module_mode', 0)
        if mode == 1:
            return self.t_duality_result_keys
        if mode == 2:
            return self.torsion_result_keys
        return self.gr_result_keys

    def _apply_module_result_scope(self):
        if not hasattr(self, 'result_checkboxes'):
            return

        mode = getattr(self, 'module_mode', 0)
        mode_names = ["GR & Curvature", "T-Duality", "Torsion"]
        mode_name = mode_names[mode] if 0 <= mode < len(mode_names) else mode_names[0]
        active_keys = self._active_result_keys()
        self._toggling_all_results = True
        first_active_row = None

        for row in range(self.list_widget.count()):
            item = self.list_widget.item(row)
            key = next((name for name, result_item in self.result_items.items() if result_item is item), None)
            if key is None:
                continue

            cb = self.result_checkboxes[key]
            enabled = key in active_keys
            cb.setEnabled(enabled)
            cb.setChecked(enabled)
            cb.setToolTip("" if enabled else f"Bu çıktı {mode_name} modunda kullanılmaz.")
            if enabled:
                item.setFlags(item.flags() | Qt.ItemIsEnabled)
                if first_active_row is None:
                    first_active_row = row
            else:
                item.setFlags(item.flags() & ~Qt.ItemIsEnabled)

        self.chk_all_results.setCheckState(Qt.Checked)
        self._toggling_all_results = False
        if first_active_row is not None:
            self.list_widget.setCurrentRow(first_active_row)

    def _module_changed(self, index):
        self.module_mode = index
        is_t_duality = (index == 1)
        is_torsion = (index == 2)
        
        if hasattr(self, "t_duality_group"):
            self.t_duality_group.setVisible(is_t_duality)
            if is_t_duality:
                self.t_duality_group.setStyleSheet("QGroupBox { border: 1px solid #3b5873; background-color: #171f28; }")
            else:
                self.t_duality_group.setStyleSheet("")
                
        self.torsion_group.setVisible(is_torsion)
        
        if hasattr(self, "btn_hesapla"):
            if is_t_duality:
                self.btn_hesapla.setText("Run Buscher Transformation")
            elif is_torsion:
                self.btn_hesapla.setText("Torsiyon Hesapla")
            else:
                self.btn_hesapla.setText("Hesapla")
        self._apply_module_result_scope()

    # ── Hazır Şablonlar / Presets ──
    def _get_preset_data(self, index):
        if index == 1: # 4D Minkowski
            return (4, "t, x, y, z", ["-1", "1", "1", "1"])
        elif index == 2: # 4D Schwarzschild
            return (4, "t, r, theta, phi", ["-(1 - 2*M/r)", "1/(1 - 2*M/r)", "r**2", "r**2 * sin(theta)**2"])
        elif index == 3: # 4D de Sitter, flat slicing
            return (4, "t, x, y, z", ["-1", "exp(2*H*t)", "exp(2*H*t)", "exp(2*H*t)"])
        elif index == 4: # 5D Tangherlini black hole
            return (
                5,
                "t, r, chi, theta, phi",
                [
                    "-(1 - mu/r**2)",
                    "1/(1 - mu/r**2)",
                    "r**2",
                    "r**2 * sin(chi)**2",
                    "r**2 * sin(chi)**2 * sin(theta)**2",
                ],
            )
        elif index == 5: # 11D de Sitter, flat slicing
            return (
                11,
                "t, x1, x2, x3, x4, x5, x6, x7, x8, x9, x10",
                ["-1"] + ["exp(2*H*t)"] * 10,
            )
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

    def _fill_matrix(self, diag):
        for i in range(len(diag)):
            if i < len(self.metrik_inputs):
                self.metrik_inputs[i][i].setText(diag[i])

    # ── Matris Oluştur ──
    def matris_olustur(self):
        n = self.spin_boyut.value()
        koordinat_text = self.txt_koordinat.text().strip()
        if not koordinat_text:
            QMessageBox.warning(self, "Uyarı", "Lütfen koordinat isimlerini girin!")
            return

        coords = [c.strip() for c in koordinat_text.split(',')]
        if len(coords) != n:
            QMessageBox.warning(
                self, "Uyarı",
                f"{n} boyut seçtiniz ama {len(coords)} koordinat girdiniz.\n"
                f"Lütfen tam olarak {n} koordinat girin."
            )
            return

        # Önceki grid'i temizle
        while self.metrik_grid.count():
            child = self.metrik_grid.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        self.metrik_inputs.clear()

        # Başlık satırı
        corner = QLabel("")
        corner.setFixedWidth(50)
        self.metrik_grid.addWidget(corner, 0, 0)
        for j, name in enumerate(coords):
            col_label = QLabel(f"  {name}")
            col_label.setStyleSheet("color: #8fb4d8; font-weight: bold; font-size: 13px;")
            col_label.setAlignment(Qt.AlignCenter)
            self.metrik_grid.addWidget(col_label, 0, j + 1)

        # Matris hücreleri
        for i in range(n):
            row_label = QLabel(f" {coords[i]} ")
            row_label.setStyleSheet("color: #8fb4d8; font-weight: bold; font-size: 13px;")
            row_label.setAlignment(Qt.AlignCenter)
            self.metrik_grid.addWidget(row_label, i + 1, 0)

            row_inputs = []
            for j in range(n):
                inp = QLineEdit()
                inp.setAlignment(Qt.AlignCenter)
                inp.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
                inp.setMinimumWidth(60)
                inp.setToolTip("Metrik giriş örneği: a(t)**2, exp(2*H*t), sin(theta)**2. Çarpma için *, üs için ** kullanın.")
                if i == j:
                    inp.setPlaceholderText("1")
                else:
                    inp.setPlaceholderText("0")

                if j < i:
                    # Alt üçgen: devre dışı (simetri)
                    inp.setEnabled(False)
                    inp.setStyleSheet(
                        "background-color: #171b20; color: #66707d; "
                        "border: 1px dashed #2a3038; border-radius: 6px; "
                        "padding: 8px; font-size: 14px;"
                    )
                row_inputs.append(inp)
                self.metrik_grid.addWidget(inp, i + 1, j + 1)

            self.metrik_inputs.append(row_inputs)

        # Üst üçgen değiştiğinde alt üçgeni güncelle
        for i in range(n):
            for j in range(i + 1, n):
                self.metrik_inputs[i][j].textChanged.connect(
                    lambda text, _i=i, _j=j: self._simetri_guncelle(_i, _j, text)
                )
            # Köşegen değiştiğinde de ayna
            self.metrik_inputs[i][i].textChanged.connect(
                lambda text, _i=i: None  # köşegen simetri gerektirmez
            )

        # ── B-Alanı Matrisini Oluştur ──
        while self.bfield_grid.count():
            child = self.bfield_grid.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        self.bfield_inputs.clear()

        # B-field Başlıklar
        corner_b = QLabel("")
        corner_b.setFixedWidth(50)
        self.bfield_grid.addWidget(corner_b, 0, 0)
        for j, name in enumerate(coords):
            lbl = QLabel(f"  {name}")
            lbl.setStyleSheet("color: #8fb4d8; font-weight: bold; font-size: 13px;")
            lbl.setAlignment(Qt.AlignCenter)
            self.bfield_grid.addWidget(lbl, 0, j + 1)

        for i in range(n):
            row_label_b = QLabel(f" {coords[i]} ")
            row_label_b.setStyleSheet("color: #8fb4d8; font-weight: bold; font-size: 13px;")
            row_label_b.setAlignment(Qt.AlignCenter)
            self.bfield_grid.addWidget(row_label_b, i + 1, 0)

            row_inputs_b = []
            for j in range(n):
                inp = QLineEdit()
                inp.setAlignment(Qt.AlignCenter)
                inp.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
                inp.setMinimumWidth(60)
                inp.setPlaceholderText("0")
                inp.setToolTip("B-alanı giriş örneği: B, -B, exp(2*t). Çarpma için *, üs için ** kullanın.")
                
                if i == j:
                    inp.setEnabled(False)
                    inp.setStyleSheet("background-color: #171b20; color: #66707d; border: 1px dashed #2a3038; border-radius: 6px; padding: 8px;")
                elif j < i:
                    inp.setEnabled(False)
                    inp.setStyleSheet("background-color: #171b20; color: #66707d; border: 1px dashed #2a3038; border-radius: 6px; padding: 8px;")
                
                row_inputs_b.append(inp)
                self.bfield_grid.addWidget(inp, i + 1, j + 1)
            self.bfield_inputs.append(row_inputs_b)

        # Antisimetriyi bağla
        for i in range(n):
            for j in range(i + 1, n):
                self.bfield_inputs[i][j].textChanged.connect(
                    lambda text, _i=i, _j=j: [self._antisimetri_guncelle(_i, _j, text), self._validate_bfield()]
                )

        # İzometri seçenekleri
        self.combo_isometry.clear()
        for idx, c in enumerate(coords):
            self.combo_isometry.addItem(f"İzometri: {c}", idx)

        matrix_min_width = max(360, 80 + n * 92)
        matrix_min_height = max(120, 44 + n * 42)
        self.metrik_container.setMinimumSize(matrix_min_width, matrix_min_height)
        self.bfield_container.setMinimumSize(matrix_min_width, matrix_min_height)

    def _simetri_guncelle(self, i, j, text):
        """Üst üçgenden alt üçgene simetrik kopyalama."""
        if j < len(self.metrik_inputs) and i < len(self.metrik_inputs):
            self.metrik_inputs[j][i].setText(text)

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
            self.lbl_b_validation.setStyleSheet("color: #75a67e; font-size: 12px;")
        else:
            self.lbl_b_validation.setText("B-field is not antisymmetric")
            self.lbl_b_validation.setStyleSheet("color: #c97070; font-size: 12px;")

    def _antisimetri_guncelle(self, i, j, text):
        """Üst üçgenden alt üçgene antisimetrik kopyalama (B-alanı için)."""
        if j < len(self.bfield_inputs) and i < len(self.bfield_inputs):
            if text.startswith('-'):
                val = text[1:]
            elif text and text != "0":
                val = "-" + text
            else:
                val = text
            self.bfield_inputs[j][i].setText(val)

    # ── Hesapla ──
    def hesapla(self):
        n = self.spin_boyut.value()
        koordinat_text = self.txt_koordinat.text().strip()

        if not koordinat_text:
            QMessageBox.warning(self, "Uyarı", "Lütfen önce koordinatları girin!")
            return

        coords_str = [c.strip() for c in koordinat_text.split(',')]
        if len(coords_str) != n:
            QMessageBox.warning(self, "Boyut Hatası",
                                f"{n} boyut için {n} koordinat gerekli, {len(coords_str)} girildi.")
            return

        if not self.metrik_inputs:
            QMessageBox.warning(self, "Uyarı", "Lütfen önce 'Matris Oluştur' butonuna basın!")
            return

        # Koordinat sembolleri, assumptions'ı kullanarak üret
        # Böylece sympy daha akıllı davranır ve kök işlemlerini veya e'li üsleri çok güzel sadeleştirir.
        use_assumptions = self.chk_assumptions.isChecked()
        coords = [sp.symbols(c, real=use_assumptions, positive=use_assumptions) for c in coords_str]

        # Metrik tensörü oku
        metric_matrix = sp.Matrix.zeros(n, n)
        
        # 1. Koordinatları isimleriyle eşleştiren bir sözlük oluştur
        yerel_degiskenler = {str(c): c for c in coords}
        
        for i in range(n):
            for j in range(i, n):
                text = self.metrik_inputs[i][j].text().strip()
                if not text:
                    text = "1" if i == j else "0"
                try:
                    val = sp.sympify(text, locals=yerel_degiskenler)
                    metric_matrix[i, j] = val
                    metric_matrix[j, i] = val
                except Exception:
                    QMessageBox.critical(
                        self, "Hata",
                        f"g_{{{coords_str[i]}{coords_str[j]}}} hücresinde geçersiz ifade:\n\"{text}\"\n\n"
                        f"Örnekler: cos(theta), -r**2, 1, sin(theta)**2"
                    )
                    return

        module_mode = getattr(self, 'module_mode', 0)
        isometry_index = self.combo_isometry.currentIndex() if self.combo_isometry.count() > 0 else 0
        connection_str = self.txt_connection.toPlainText() if hasattr(self, 'txt_connection') else ""

        # B-alanını oku
        if module_mode == 1:
            b_ij = sp.Matrix.zeros(n, n)
            if self.bfield_inputs:
                for i in range(n):
                    for j in range(i + 1, n):
                        text = self.bfield_inputs[i][j].text().strip()
                        if not text:
                            text = "0"
                        try:
                            val = sp.sympify(text, locals=yerel_degiskenler)
                            b_ij[i, j] = val
                            b_ij[j, i] = -val
                        except Exception:
                            QMessageBox.critical(
                                self, "Hata",
                                f"B_{{{coords_str[i]}{coords_str[j]}}} hücresinde geçersiz ifade:\n\"{text}\""
                            )
                            return
        else:
            b_ij = None

        selected_keys = self.get_selected_keys()
        current_state_hash = hash(str(metric_matrix) + str(b_ij) + str(coords) + str(isometry_index) + connection_str + str(module_mode) + str(use_assumptions) + str(sorted(selected_keys)))
        if self.last_state_hash == current_state_hash and self.cached_pixmaps:
            self.lbl_durum.setVisible(True)
            self.lbl_durum.setText("Önbellekten Yüklendi! ✓")
            self._sonuc_goster(self.cached_pixmaps, self.cached_raw)
            return
        self.last_state_hash = current_state_hash

        # UI güncelle
        self.btn_hesapla.setEnabled(False)
        self.progress.setVisible(True)
        self.lbl_durum.setVisible(True)
        self.progress.setValue(0)
        self.lbl_durum.setText("Başlıyor... ")
        self.spinner_timer.start(150)

        # Sonuçları temizle
        for label in self.image_labels.values():
            label.clear()
            label.setText("<i>Hesaplanıyor... Lütfen bekleyin.</i>")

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
            hide_zero=hide_zero,
            selected_keys=selected_keys
        )
        self.thread.ilerleme.connect(self._ilerleme_guncelle)
        self.thread.sonuc.connect(self._sonuc_goster)
        self.thread.hata.connect(self._hata_goster)
        self.thread.start()

    def _animate_spinner(self):
        if not hasattr(self, 'current_progress_msg'):
            self.current_progress_msg = "Hesaplanıyor "
        self.spinner_idx = (self.spinner_idx + 1) % len(self.spinner_frames)
        self.lbl_durum.setText(f"{self.current_progress_msg} {self.spinner_frames[self.spinner_idx]}")

    def _ilerleme_guncelle(self, yuzde, mesaj):
        self.progress.setValue(yuzde)
        self.current_progress_msg = mesaj
        self.lbl_durum.setText(f"{mesaj} {self.spinner_frames[self.spinner_idx]}")


    def _sonuc_goster(self, sonuclar_pixmaps, sonuclar_raw):
        self.spinner_timer.stop()
        self.cached_pixmaps = sonuclar_pixmaps
        self.cached_raw = sonuclar_raw
        self.raw_results = sonuclar_raw
        
        # Parse validation and time from raw_sonuclar
        val_msg = sonuclar_raw.get('validation', '')
        if val_msg:
            self.lbl_validation.setText(val_msg)
            if '✓' in val_msg:
                self.lbl_validation.setStyleSheet("color: #75a67e; font-size: 13px; font-weight: bold;")
            else:
                self.lbl_validation.setStyleSheet("color: #c97070; font-size: 13px; font-weight: bold;")
        
        # Display calculation time if passed
        calc_time = sonuclar_raw.get('calc_time_ms', 0)
        if calc_time > 0:
            self.lbl_calc_time.setText(f"⏱ {calc_time:.1f} ms")

        for key, label in self.image_labels.items():

            if key in sonuclar_pixmaps:
                content = sonuclar_pixmaps[key]
                if isinstance(content, QPixmap):
                    label.setPixmap(content)
                else:
                    label.setText(f"<i>{content}</i>")

        self.btn_hesapla.setEnabled(True)
        self.btn_export.setEnabled(True) # Hesap bittiğine göre dışa aktarılabilir
        self.lbl_durum.setText("Hesaplama tamamlandı! ✓")
        self.lbl_durum.setStyleSheet("color: #75a67e; font-size: 13px; font-weight: bold; padding-left: 4px;")
        
        # Eğer T-duality seçiliyse buscher tab'ine geç
        if getattr(self, 'module_mode', 0) == 1:
            item = getattr(self, 'result_items', {}).get('buscher')
            if item:
                self.list_widget.setCurrentItem(item)

    def _hata_goster(self, mesaj):
        self.spinner_timer.stop()
        self.btn_hesapla.setEnabled(True)
        self.btn_export.setEnabled(False)
        self.progress.setVisible(False)
        self.lbl_durum.setVisible(False)
        QMessageBox.critical(self, "Hesaplama Hatası", mesaj)

    # ── Temizle ──
    def temizle(self):
        for label in self.image_labels.values():
            label.clear()
            label.setText("<i>Henüz hesaplanmadı...</i>")
        self.progress.setValue(0)
        self.progress.setVisible(False)
        self.lbl_durum.setText("")
        self.lbl_durum.setVisible(False)
        self.lbl_durum.setStyleSheet("color: #98a3af; font-size: 12px; padding-left: 4px;")
        self.btn_hesapla.setEnabled(True)
        self.btn_export.setEnabled(False)

        # Matris inputlarını da temizle
        for row in self.metrik_inputs:
            for inp in row:
                if inp.isEnabled():
                    inp.clear()
                    
        for row in self.bfield_inputs:
            for inp in row:
                if inp.isEnabled() and inp.text() != "0":
                    if hasattr(inp, 'placeholderText') and inp.placeholderText() != "0":
                        inp.clear()
                    else:
                        inp.setText("0")
        
        if self.txt_connection:
            self.txt_connection.clear()
                    
    # ── LaTeX Dışa Aktar ──
    @staticmethod
    def _is_exportable_result(raw_val):
        if raw_val is None:
            return False
        text = str(raw_val).strip()
        if not text:
            return False
        skipped_prefixes = (
            "Hesaplanmadı.",
            "T-Duality modu aktif edilmedi",
        )
        skipped_values = {
            "Uygulanamaz.",
        }
        return text not in skipped_values and not text.startswith(skipped_prefixes)

    @staticmethod
    def _latex_plain_to_html(raw_val):
        escaped = html.escape(str(raw_val).strip())
        escaped = escaped.replace("\\\\\\\\", "<br>")
        return escaped.replace("\n", "<br>")

    def _build_latex_export(self):
        plain_parts = ["TensorForge Sonuçları"]
        html_sections = []

        for tab_name, (key, _) in self.tab_data.items():
            raw_val = self.raw_results.get(key)
            if not self._is_exportable_result(raw_val):
                continue

            plain_parts.append(f"\n{tab_name}\n{str(raw_val).strip()}")
            html_sections.append(
                "<section style='margin:0 0 18px 0;'>"
                f"<h2 style='margin:0 0 8px 0;color:#8fb4d8;font-size:16px;'>{html.escape(tab_name)}</h2>"
                "<div style='padding:12px 14px;border:1px solid #2a3038;border-radius:6px;"
                "background:#171b20;color:#d7dde5;font-family:Consolas,Menlo,monospace;"
                "font-size:13px;line-height:1.55;'>"
                f"{self._latex_plain_to_html(raw_val)}"
                "</div>"
                "</section>"
            )

        plain_text = "\n".join(plain_parts).strip()
        html_text = (
            "<div style='background:#111418;color:#d7dde5;padding:18px;"
            "font-family:Segoe UI,Arial,sans-serif;'>"
            "<h1 style='margin:0 0 16px 0;color:#eef3f8;font-size:20px;'>TensorForge Sonuçları</h1>"
            f"{''.join(html_sections)}"
            "</div>"
        )
        return plain_text, html_text

    def _export_sections(self):
        sections = []
        pixmaps = self.cached_pixmaps or {}
        for tab_name, (key, _) in self.tab_data.items():
            raw_val = self.raw_results.get(key)
            if not self._is_exportable_result(raw_val):
                continue
            sections.append((tab_name, key, raw_val, pixmaps.get(key)))
        return sections

    def _build_result_image_export(self, sections):
        margin = 28
        section_gap = 22
        title_gap = 10
        content_pad = 14
        max_content_width = 1700

        title_font = QFont("Segoe UI", 15, QFont.Bold)
        text_font = QFont("Consolas", 12)
        title_metrics = QFontMetrics(title_font)
        text_metrics = QFontMetrics(text_font)

        prepared = []
        content_width = 900
        for title, _key, raw_val, rendered in sections:
            pixmap = rendered if isinstance(rendered, QPixmap) and not rendered.isNull() else None
            if pixmap is None and "$" in str(raw_val):
                pixmap = HesaplamaThread.latex_to_pixmap(str(raw_val), dpi=135, text_color="#d7dde5")
                if pixmap is not None and pixmap.isNull():
                    pixmap = None

            if pixmap is not None:
                scale = min(1.0, max_content_width / max(1, pixmap.width()))
                draw_width = int(pixmap.width() * scale) + content_pad * 2
                draw_height = int(pixmap.height() * scale) + content_pad * 2
                prepared.append((title, pixmap, None, draw_width, draw_height))
                content_width = max(content_width, draw_width)
            else:
                text = str(raw_val).strip()
                text_rect = text_metrics.boundingRect(0, 0, max_content_width, 20000, Qt.TextWordWrap, text)
                draw_width = max(520, min(max_content_width, text_rect.width() + content_pad * 2))
                draw_height = max(44, text_rect.height() + content_pad * 2)
                prepared.append((title, None, text, draw_width, draw_height))
                content_width = max(content_width, draw_width)

        image_width = min(max_content_width + margin * 2, content_width + margin * 2)
        image_height = margin + 34
        for title, _pixmap, _text, _draw_width, draw_height in prepared:
            title_height = title_metrics.height()
            image_height += title_height + title_gap + draw_height + section_gap
        image_height = max(image_height + margin, 240)

        image = QImage(image_width, image_height, QImage.Format_ARGB32)
        image.fill(QColor("#111418"))

        painter = QPainter(image)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)

        y = margin
        painter.setFont(QFont("Segoe UI", 18, QFont.Bold))
        painter.setPen(QColor("#eef3f8"))
        painter.drawText(margin, y + 24, "TensorForge Sonuçları")
        y += 50

        for title, pixmap, text, draw_width, draw_height in prepared:
            painter.setFont(title_font)
            painter.setPen(QColor("#8fb4d8"))
            painter.drawText(margin, y + title_metrics.ascent(), title)
            y += title_metrics.height() + title_gap

            painter.setPen(QColor("#2a3038"))
            painter.setBrush(QColor("#171b20"))
            painter.drawRoundedRect(margin, y, image_width - margin * 2, draw_height, 6, 6)

            if pixmap is not None:
                target_x = margin + content_pad
                target_y = y + content_pad
                target_w = min(draw_width, image_width - margin * 2 - content_pad * 2)
                target_h = draw_height - content_pad * 2
                painter.drawPixmap(target_x, target_y, target_w, target_h, pixmap)
            else:
                painter.setFont(text_font)
                painter.setPen(QColor("#d7dde5"))
                painter.drawText(
                    margin + content_pad,
                    y + content_pad,
                    image_width - margin * 2 - content_pad * 2,
                    draw_height - content_pad * 2,
                    Qt.TextWordWrap,
                    text
                )

            y += draw_height + section_gap

        painter.end()
        return image

    def _export_latex(self):
        if not self.raw_results:
            QMessageBox.warning(self, "Hata", "Dışa aktarılacak hesaplanmış tensör yok.")
            return

        plain_text, html_text = self._build_latex_export()
        if plain_text == "TensorForge Sonuçları":
            QMessageBox.warning(self, "Hata", "Kopyalanacak hesaplanmış sonuç bulunamadı.")
            return
        sections = self._export_sections()
        image = self._build_result_image_export(sections)

        mime = QMimeData()
        mime.setImageData(image)
        QApplication.clipboard().setMimeData(mime)
        QMessageBox.information(
            self,
            "Başarılı",
            "Hesaplanan sonuçlar görsel olarak panoya kopyalandı.\nWord'e yapıştırınca formüller render edilmiş halde görünür."
        )

# ─── Uygulama Başlatma ──────────────────────────────────────────────────────

def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(DARK_STYLE)

    # Uygulama genelinde font
    font = QFont("Segoe UI", 13)
    font.setStyleStrategy(QFont.PreferAntialias)
    app.setFont(font)

    pencere = AnaPencere()
    pencere.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
