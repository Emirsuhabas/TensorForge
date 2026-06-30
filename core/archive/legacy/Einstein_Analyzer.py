import sys
import os

# ── Türkçe karakter içeren dizin yollarında Qt plugin hatasını düzelt ──
# Qt, yol içindeki "ı" gibi karakterleri çözümleyemiyor, bu yüzden elle ayarlıyoruz.
_pyqt_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)))
_venv_plugins = os.path.join(_pyqt_dir, "venv", "lib", "python3.13", "site-packages", "PyQt5", "Qt5", "plugins")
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

import sympy as sp
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QSpinBox, QGridLayout,
    QGroupBox, QScrollArea, QFrame, QSplitter, QProgressBar, QMessageBox,
    QSizePolicy, QTabWidget, QComboBox, QCheckBox, QListWidget, QStackedWidget,
    QTextEdit
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QFont, QColor, QPalette, QIcon, QLinearGradient, QPainter, QPixmap

import time
import io
import matplotlib
matplotlib.use('Agg') # Render in background without bringing up a window
import matplotlib.pyplot as plt


# ─── Renk Paleti & Stil ──────────────────────────────────────────────────────

DARK_STYLE = """
QMainWindow {
    background-color: #0d1117;
}
QWidget {
    color: #c9d1d9;
    font-family: 'Segoe UI', 'SF Pro Display', 'Helvetica Neue', sans-serif;
    font-size: 13px;
}
QGroupBox {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 12px;
    margin-top: 14px;
    padding: 18px 14px 14px 14px;
    font-weight: bold;
    font-size: 14px;
    color: #58a6ff;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 16px;
    padding: 2px 10px;
    background-color: #161b22;
    border-radius: 4px;
}
QLineEdit {
    background-color: #0d1117;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 8px 12px;
    color: #f0f6fc;
    font-size: 14px;
    selection-background-color: #1f6feb;
}
QLineEdit:focus {
    border: 1px solid #58a6ff;
    background-color: #0d1117;
}
QLineEdit:hover {
    border: 1px solid #484f58;
}
QSpinBox {
    background-color: #0d1117;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 8px 12px;
    color: #f0f6fc;
    font-size: 14px;
}
QSpinBox:focus {
    border: 1px solid #58a6ff;
}
QSpinBox::up-button, QSpinBox::down-button {
    background-color: #21262d;
    border: none;
    border-radius: 4px;
    width: 20px;
}
QSpinBox::up-button:hover, QSpinBox::down-button:hover {
    background-color: #30363d;
}
QPushButton#btnHesapla {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #238636, stop:1 #2ea043);
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 12px 32px;
    font-size: 15px;
    font-weight: bold;
    min-height: 20px;
}
QPushButton#btnHesapla:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #2ea043, stop:1 #3fb950);
}
QPushButton#btnHesapla:pressed {
    background-color: #238636;
}
QPushButton#btnHesapla:disabled {
    background-color: #21262d;
    color: #484f58;
}
QPushButton#btnTemizle {
    background-color: #21262d;
    color: #c9d1d9;
    border: 1px solid #30363d;
    border-radius: 10px;
    padding: 12px 24px;
    font-size: 14px;
    font-weight: bold;
}
QPushButton#btnTemizle:hover {
    background-color: #30363d;
    border-color: #484f58;
}
QPushButton#btnOlustur {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #1f6feb, stop:1 #388bfd);
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    font-size: 13px;
    font-weight: bold;
}
QPushButton#btnOlustur:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #388bfd, stop:1 #58a6ff);
}
QTextEdit {
    background-color: #0d1117;
    border: 1px solid #30363d;
    border-radius: 10px;
    padding: 12px;
    color: #c9d1d9;
    font-family: 'JetBrains Mono', 'Fira Code', 'SF Mono', 'Consolas', monospace;
    font-size: 13px;
    line-height: 1.5;
}
QTabWidget::pane {
    border: 1px solid #30363d;
    border-radius: 10px;
    background-color: #161b22;
    top: -1px;
}
QTabBar::tab {
    background-color: #0d1117;
    color: #8b949e;
    border: 1px solid #30363d;
    border-bottom: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    padding: 10px 20px;
    margin-right: 2px;
    font-weight: bold;
    font-size: 12px;
}
QTabBar::tab:selected {
    background-color: #161b22;
    color: #58a6ff;
    border-bottom: 2px solid #58a6ff;
}
QTabBar::tab:hover {
    color: #c9d1d9;
    background-color: #161b22;
}
QComboBox {
    background-color: #0d1117;
    border: 1px solid #30363d;
    border-radius: 8px;
    padding: 6px 12px;
    color: #f0f6fc;
}
QComboBox::drop-down { border: none; }
QCheckBox {
    color: #8b949e;
    font-size: 13px;
}
QListWidget {
    background-color: #161b22;
    border: 1px solid #30363d;
    border-radius: 10px;
    padding: 4px;
    color: #8b949e;
    font-size: 14px;
    font-weight: bold;
}
QListWidget::item {
    padding: 10px;
    border-radius: 6px;
    margin-bottom: 2px;
}
QListWidget::item:selected {
    background-color: #1f6feb;
    color: white;
}
QListWidget::item:hover:!selected {
    background-color: #30363d;
}
QStackedWidget {
    background-color: #0d1117;
}
QProgressBar {
    background-color: #21262d;
    border: none;
    border-radius: 6px;
    height: 8px;
    text-align: center;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #1f6feb, stop:1 #a371f7);
    border-radius: 6px;
}
QScrollArea {
    border: none;
    background-color: transparent;
}
QScrollBar:vertical {
    background-color: #0d1117;
    width: 10px;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background-color: #30363d;
    border-radius: 5px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover {
    background-color: #484f58;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}
QLabel#titleLabel {
    font-size: 22px;
    font-weight: bold;
    color: #f0f6fc;
}
QLabel#subtitleLabel {
    font-size: 13px;
    color: #8b949e;
}
QLabel#sectionHeader {
    font-size: 13px;
    color: #8b949e;
    font-weight: bold;
}
"""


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
            print("LaTeX render error:", e)
            return None

    def __init__(self, n, coords, g_ij, b_ij=None, isometry_idx=0, connection_str="", module_mode=0, assumptions=False):
        super().__init__()
        self.n = n
        self.coords = coords
        self.g_ij = g_ij
        self.b_ij = b_ij
        self.isometry_idx = isometry_idx
        self.connection_str = connection_str
        self.module_mode = module_mode
        self.assumptions = assumptions

    def run(self):
        try:
            start_time = time.time()
            n = self.n
            coords = self.coords
            g_ij = self.g_ij
            sonuclar = {}
            raw_sonuclar = {}

            # ── T-Duality ──
            if self.module_mode == 1 and getattr(self, 'b_ij', None):
                self.ilerleme.emit(2, "T-Duality (Buscher) katsayıları hesaplanıyor...")
                y = self.isometry_idx
                g_prime = sp.Matrix.zeros(n, n)
                b_prime = sp.Matrix.zeros(n, n)
                gyy = g_ij[y, y]
                if gyy == 0:
                    self.hata.emit(f"İzometri yönündeki metrik bileşeni g_{{{coords[y]}{coords[y]}}} sıfır olamaz!")
                    return
                for i in range(n):
                    for j in range(n):
                        if i == y and j == y:
                            g_prime[i, j] = 1 / gyy
                        elif i == y:
                            g_prime[i, j] = self.b_ij[y, j] / gyy
                            b_prime[i, j] = g_ij[y, j] / gyy
                        elif j == y:
                            g_prime[i, j] = self.b_ij[i, y] / gyy
                            b_prime[i, j] = - g_ij[i, y] / gyy
                        else:
                            g_prime[i, j] = g_ij[i, j] - (g_ij[i, y]*g_ij[y, j] - self.b_ij[i, y]*self.b_ij[y, j]) / gyy
                            b_prime[i, j] = self.b_ij[i, j] - (g_ij[i, y]*self.b_ij[y, j] - self.b_ij[i, y]*g_ij[y, j]) / gyy
                
                # Simplify
                for i in range(n):
                    for j in range(n):
                        g_prime[i, j] = sp.simplify(g_prime[i, j])
                        b_prime[i, j] = sp.simplify(b_prime[i, j])
                
                duality_text = f"\\textbf{{Seçilen İzometri Yönü:}} ${sp.latex(coords[y])}$ \\\\\\\\\n"
                duality_text += f"$g'_{{ij}} = {sp.latex(g_prime)}$ \\\\\\\\\n"
                duality_text += f"$B'_{{ij}} = {sp.latex(b_prime)}$\n"
                raw_sonuclar['buscher'] = duality_text
                sonuclar['buscher'] = self.latex_to_pixmap(duality_text)
            else:
                raw_sonuclar['buscher'] = "T-Duality modu aktif edilmedi veya B-alanı yok."
                sonuclar['buscher'] = "T-Duality modu aktif edilmedi veya B-alanı yok."

            # ── Ters Metrik ──
            self.ilerleme.emit(5, "Ters metrik tensör hesaplanıyor...")
            try:
                g_up = g_ij.inv()
            except Exception:
                self.hata.emit("Metrik tensörün tersi alınamıyor (Determinant sıfır olabilir).")
                return
            
            # Görüntüleme isteğinde geçici olarak matrisleri de güzel gösteriyoruz
            sonuclar['g_up'] = self.latex_to_pixmap(f"$g^{{ij}} = {sp.latex(g_up)}$")

            # ── Christoffel Sembolleri ──
            self.ilerleme.emit(15, "Christoffel sembolleri hesaplanıyor...")
            gamma = [[[0 for _ in range(n)] for _ in range(n)] for _ in range(n)]
            christoffel_text = ""
            for k in range(n):
                for i in range(n):
                    for j in range(i, n):
                        val = 0
                        for m in range(n):
                            term = sp.Rational(1, 2) * g_up[k, m] * (
                                sp.diff(g_ij[j, m], coords[i]) +
                                sp.diff(g_ij[i, m], coords[j]) -
                                sp.diff(g_ij[i, j], coords[m])
                            )
                            val += term
                        res = sp.simplify(val)
                        gamma[k][i][j] = res
                        gamma[k][j][i] = res
                        if res != 0:
                            christoffel_text += f"$\\Gamma^{{{sp.latex(coords[k])}}}_{{{sp.latex(coords[i])}{sp.latex(coords[j])}}} = {sp.latex(res)}$\n"

            if not christoffel_text:
                raw_sonuclar['christoffel'] = "Tüm Levi-Civita sembolleri sıfırdır (düz uzay)."
                sonuclar['christoffel'] = "Tüm Levi-Civita sembolleri sıfırdır (düz uzay)."
            else:
                raw_sonuclar['christoffel'] = christoffel_text
                sonuclar['christoffel'] = self.latex_to_pixmap(christoffel_text)

            # ── Torsiyon İncelemesi ──
            torsion_tensor = [[[0 for _ in range(n)] for _ in range(n)] for _ in range(n)]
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
                            print("Connection parse error:", e)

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

            if not torsion_text:
                raw_sonuclar['torsion'] = "Sıfır torsiyon."
                sonuclar['torsion'] = "Sıfır torsiyon."
            else:
                raw_sonuclar['torsion'] = torsion_text
                sonuclar['torsion'] = self.latex_to_pixmap(torsion_text)

            # Torsiyon İnvariantları
            T_scalars_text = ""
            T_ijk = {}
            for k in range(n):
                for i in range(n):
                    for j in range(n):
                        if torsion_tensor[k][i][j] != 0:
                            val = sum(g_ij[k, m] * torsion_tensor[m][i][j] for m in range(n))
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

            # ── Riemann Tensörü ──
            self.ilerleme.emit(40, "Riemann eğrilik tensörü hesaplanıyor...")
            riemann = {}
            riemann_text = ""
            for l in range(n):
                for i in range(n):
                    for j in range(n):
                        for k in range(j + 1, n):
                            term1 = sp.diff(gamma[l][i][k], coords[j])
                            term2 = sp.diff(gamma[l][i][j], coords[k])
                            term3 = sum(gamma[l][m][j] * gamma[m][i][k] for m in range(n))
                            term4 = sum(gamma[l][m][k] * gamma[m][i][j] for m in range(n))
                            res = sp.simplify(term1 - term2 + term3 - term4)
                            if res != 0:
                                riemann[(l, i, j, k)] = res
                                riemann[(l, i, k, j)] = -res
                                riemann_text += f"$R^{{{sp.latex(coords[l])}}}_{{{sp.latex(coords[i])}{sp.latex(coords[j])}{sp.latex(coords[k])}}} = {sp.latex(res)}$\n"

            if not riemann_text:
                raw_sonuclar['riemann'] = "Tüm Riemann tensör bileşenleri sıfırdır (düz uzay)."
                sonuclar['riemann'] = "Tüm Riemann tensör bileşenleri sıfırdır (düz uzay)."
            else:
                raw_sonuclar['riemann'] = riemann_text
                sonuclar['riemann'] = self.latex_to_pixmap(riemann_text)

            # ── Alt İndisli Riemann ──
            self.ilerleme.emit(55, "Alt indisli Riemann tensörü hesaplanıyor...")
            riemann_low_text = ""
            R_low_dict = {}
            for l in range(n):
                for i in range(l + 1, n):
                    for j in range(n):
                        for k in range(j + 1, n):
                            val_low = sum(g_ij[l, m] * riemann.get((m, i, j, k), 0) for m in range(n))
                            val_low = sp.simplify(val_low)
                            if val_low != 0:
                                R_low_dict[(l, i, j, k)] = val_low
                                R_low_dict[(l, i, k, j)] = -val_low
                                R_low_dict[(i, l, j, k)] = -val_low
                                R_low_dict[(i, l, k, j)] = val_low
                                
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

            # ── Ricci Tensörü ──
            self.ilerleme.emit(70, "Ricci tensörü hesaplanıyor...")
            ricci = sp.Matrix.zeros(n, n)
            ricci_text = ""
            for i in range(n):
                for j in range(n):
                    val = sum(riemann.get((l, i, l, j), 0) for l in range(n))
                    ricci[i, j] = sp.simplify(val)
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

            # ── Ricci Skaleri ──
            self.ilerleme.emit(85, "Ricci skaleri hesaplanıyor...")
            ricci_scalar = sp.simplify(
                sum(g_up[i, j] * ricci[i, j] for i in range(n) for j in range(n))
            )
            raw_sonuclar['ricci_scalar'] = f"$R = {sp.latex(ricci_scalar)}$"
            sonuclar['ricci_scalar'] = self.latex_to_pixmap(raw_sonuclar['ricci_scalar'])

            # ── Einstein Tensörü ──
            self.ilerleme.emit(92, "Einstein tensörü hesaplanıyor...")
            einstein = sp.Matrix.zeros(n, n)
            einstein_text = ""
            for i in range(n):
                for j in range(n):
                    einstein[i, j] = sp.simplify(
                        ricci[i, j] - sp.Rational(1, 2) * ricci_scalar * g_ij[i, j]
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

            # ── Kretschmann Skaleri (K = R_{abcd} R^{abcd}) ──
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

            # ── Schouten Tensörü (P_{ij}) ──
            self.ilerleme.emit(96, "Schouten tensörü hesaplanıyor...")
            schouten = sp.Matrix.zeros(n, n)
            schouten_text = ""
            if n >= 3:
                for i in range(n):
                    for j in range(n):
                        schouten[i, j] = sp.simplify((ricci[i, j] - (ricci_scalar / (2 * (n - 1))) * g_ij[i, j]) / (n - 2))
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
                raw_sonuclar['schouten'] = "Schouten tensörü n>=3 boyut için tanımlıdır."
                sonuclar['schouten'] = "Schouten tensörü n>=3 boyut için tanımlıdır."

            # ── Weyl Tensörü (C_{lijk}) ──
            self.ilerleme.emit(98, "Weyl tensörü hesaplanıyor...")
            weyl_text = ""
            C_low_dict = {}
            if n >= 4:
                for l in range(n):
                    for i in range(n):
                        for j in range(n):
                            for k in range(j + 1, n):
                                R_lijk = R_low_dict.get((l, i, j, k), 0)
                                term1 = g_ij[l, j] * schouten[i, k]
                                term2 = g_ij[l, k] * schouten[i, j]
                                term3 = g_ij[i, k] * schouten[l, j]
                                term4 = g_ij[i, j] * schouten[l, k]
                                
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

            # ── Genel İnvariantlar + Kontraksiyonlar ──
            self.ilerleme.emit(98, "Skaler invariantlar (Ricci, Weyl, Chern-Pontryagin) hesaplanıyor...")
            invariants_text = f"\\textbf{{Kretschmann Skaleri:}} $K = R_{{abcd}} R^{{abcd}} = {sp.latex(kretschmann)}$ \\\\\\\\\n"
            
            # Ricci Contraction
            ricci_sq = 0
            for i in range(n):
                for j in range(n):
                    if ricci[i, j] != 0:
                        term_up = sum(g_up[i, a] * g_up[j, b] * ricci[a, b] for a in range(n) for b in range(n))
                        ricci_sq += ricci[i, j] * term_up
            ricci_sq = sp.simplify(ricci_sq)
            invariants_text += f"\\textbf{{Ricci Kontraksiyonu:}} $R_{{ab}} R^{{ab}} = {sp.latex(ricci_sq)}$ \\\\\\\\\n"

            # Weyl Contraction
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
                invariants_text += f"\\textbf{{Weyl Kontraksiyonu:}} $C_{{abcd}} C^{{abcd}} = {sp.latex(weyl_sq)}$ \\\\\\\\\n"
            else:
                invariants_text += "\\textbf{Weyl Kontraksiyonu:} $n<4$ veya $C_{abcd}=0$ \\\\\\\\\n"
                
            raw_sonuclar['invariants'] = invariants_text
            sonuclar['invariants'] = self.latex_to_pixmap(invariants_text)

            # Chern-Pontryagin
            pontryagin = 0
            pontryagin_text = ""
            if n == 4 and R_low_dict:
                try:
                    sqrt_g = sp.sqrt(sp.simplify(sp.Abs(g_ij.det())))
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
            else:
                raw_sonuclar['pontryagin'] = "Chern-Pontryagin n=4 boyut için geçerlidir."
                sonuclar['pontryagin'] = "Chern-Pontryagin n=4 boyut için geçerlidir."

            # ── Geodezik Denklemleri (d^2x^l / d\tau^2 + ... = 0) ──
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

            end_time = time.time()
            elapsed_ms = (end_time - start_time) * 1000
            
            self.ilerleme.emit(100, f"Hesaplama tamamlandı! ✓ ({elapsed_ms:.1f} ms)")
            self.sonuc.emit(sonuclar, raw_sonuclar)

        except Exception as e:
            self.hata.emit(str(e))


# ─── Ana Pencere ─────────────────────────────────────────────────────────────

class AnaPencere(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("⊗ Eğrilik & Einstein Analizörü")
        self.setMinimumSize(1000, 700)
        self.resize(1100, 800)
        self.metrik_inputs = []
        self.bfield_inputs = []
        self.thread = None
        self._init_ui()

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(20, 16, 20, 16)
        main_layout.setSpacing(12)

        # ── Başlık ──
        header = QWidget()
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(8, 0, 0, 0)
        header_layout.setSpacing(2)

        emoji_title = QLabel("⊗  Eğrilik & Einstein Analizörü")
        emoji_title.setObjectName("titleLabel")
        header_layout.addWidget(emoji_title)

        subtitle = QLabel("Genel Görelilik ─ Metrik tensörden Christoffel, Riemann, Ricci ve Einstein tensörlerini hesaplar")
        subtitle.setObjectName("subtitleLabel")
        header_layout.addWidget(subtitle)
        main_layout.addWidget(header)

        # ── Ana Splitter ──
        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(1)

        # ════════════ MODÜL MENÜSÜ ════════════
        self.modul_menu = QListWidget()
        self.modul_menu.setFixedWidth(200)
        self.modul_menu.addItems([
            "📐  Temel GR & Eğrilik", 
            "🔄  T-Duality (Buscher)", 
            "🌀  Torsiyon & Bağlantı"
        ])
        self.modul_menu.currentRowChanged.connect(self._module_changed)
        splitter.addWidget(self.modul_menu)

        # ════════════ SOL PANEL ════════════
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 6, 0)
        left_layout.setSpacing(10)

        # ── Boyut ve Koordinat ──
        params_group = QGroupBox("🌌  Uzay Parametreleri")
        params_layout = QVBoxLayout(params_group)
        params_layout.setSpacing(10)

        # ── Hazır Şablonlar (Presets) ──
        preset_row = QHBoxLayout()
        preset_label = QLabel("Şablon:")
        preset_label.setStyleSheet("font-weight: bold; color: #c9d1d9;")
        self.combo_presets = QComboBox()
        self.combo_presets.addItems(["Özel / Elle Giriş", "Minkowski (Düz Uzay)", "Schwarzschild Karadeliği", "FLRW (Genişleyen Evren)", "de Sitter Uzayı"])
        self.combo_presets.currentIndexChanged.connect(self._apply_preset)
        preset_row.addWidget(preset_label)
        preset_row.addWidget(self.combo_presets, 1)
        params_layout.addLayout(preset_row)

        # Boyut satırı
        dim_row = QHBoxLayout()
        dim_label = QLabel("Boyut (n):")
        dim_label.setStyleSheet("font-weight: bold; color: #c9d1d9;")
        self.spin_boyut = QSpinBox()
        self.spin_boyut.setRange(2, 6)
        self.spin_boyut.setValue(2)
        self.spin_boyut.setFixedWidth(80)
        dim_row.addWidget(dim_label)
        dim_row.addWidget(self.spin_boyut)
        dim_row.addStretch()
        params_layout.addLayout(dim_row)

        # Koordinat satırı
        coord_row = QHBoxLayout()
        coord_label = QLabel("Koordinatlar:")
        coord_label.setStyleSheet("font-weight: bold; color: #c9d1d9;")
        self.txt_koordinat = QLineEdit()
        self.txt_koordinat.setPlaceholderText("Örn: r, theta  veya  t, r, theta, phi")
        coord_row.addWidget(coord_label)
        coord_row.addWidget(self.txt_koordinat, 1)
        params_layout.addLayout(coord_row)

        left_layout.addWidget(params_group)

        # ── Metrik Tensör ──
        metrik_group = QGroupBox("📐  Tensör Girişleri")
        metrik_inner_layout = QVBoxLayout(metrik_group)
        metrik_inner_layout.setSpacing(8)

        # Oluştur butonu
        btn_row = QHBoxLayout()
        self.btn_olustur = QPushButton("🔄  Matris Oluştur")
        self.btn_olustur.setObjectName("btnOlustur")
        self.btn_olustur.clicked.connect(self.matris_olustur)
        self.btn_olustur.setCursor(Qt.PointingHandCursor)
        btn_row.addWidget(self.btn_olustur)
        
        self.combo_isometry = QComboBox()
        self.combo_isometry.setToolTip("T-Duality için İzometri Koordinatı")
        self.combo_isometry.setVisible(False)
        btn_row.addWidget(self.combo_isometry)
        
        btn_row.addStretch()

        hint = QLabel("Koordinatları girip matris oluşturun")
        hint.setObjectName("sectionHeader")
        btn_row.addWidget(hint)
        metrik_inner_layout.addLayout(btn_row)

        m_b_layout = QHBoxLayout()
        # Metrik
        self.metrik_scroll = QScrollArea()
        self.metrik_scroll.setWidgetResizable(True)
        self.metrik_scroll.setMinimumHeight(120)
        self.metrik_scroll.setMinimumWidth(250)
        self.metrik_container = QWidget()
        self.metrik_grid = QGridLayout(self.metrik_container)
        self.metrik_grid.setSpacing(6)
        self.metrik_scroll.setWidget(self.metrik_container)
        m_b_layout.addWidget(self.metrik_scroll)

        # B-field
        self.bfield_scroll = QScrollArea()
        self.bfield_scroll.setWidgetResizable(True)
        self.bfield_scroll.setMinimumHeight(120)
        self.bfield_scroll.setMinimumWidth(250)
        self.bfield_container = QWidget()
        self.bfield_grid = QGridLayout(self.bfield_container)
        self.bfield_grid.setSpacing(6)
        self.bfield_scroll.setWidget(self.bfield_container)
        self.bfield_scroll.setVisible(False)
        m_b_layout.addWidget(self.bfield_scroll)

        metrik_inner_layout.addLayout(m_b_layout)
        left_layout.addWidget(metrik_group, 1)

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

        self.lbl_durum = QLabel("")
        self.lbl_durum.setStyleSheet("color: #8b949e; font-size: 12px; padding-left: 4px;")
        self.lbl_durum.setVisible(False)
        left_layout.addWidget(self.lbl_durum)

        splitter.addWidget(left_panel)

        # ════════════ SAĞ PANEL (Sonuçlar) ════════════
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(6, 0, 0, 0)
        right_layout.setSpacing(8)

        # ── Dışa Aktar Butonu ──
        top_right_layout = QHBoxLayout()
        top_right_layout.addStretch()
        self.btn_export = QPushButton("📄 LaTeX Kopyala")
        self.btn_export.clicked.connect(self._export_latex)
        self.btn_export.setStyleSheet("background-color: #21262d; color: #c9d1d9; border: 1px solid #30363d; border-radius: 6px; padding: 6px 16px; font-weight: bold;")
        self.btn_export.setCursor(Qt.PointingHandCursor)
        self.btn_export.setEnabled(False) # Sadece hesaplandıktan sonra açılacak
        top_right_layout.addWidget(self.btn_export)
        right_layout.addLayout(top_right_layout)

        # ── Dikey Sekme / Menu Yapısı ──
        tab_container = QWidget()
        tab_layout = QHBoxLayout(tab_container)
        tab_layout.setContentsMargins(0,0,0,0)
        tab_layout.setSpacing(10)
        
        self.list_widget = QListWidget()
        self.list_widget.setFixedWidth(180)
        self.stack_widget = QStackedWidget()
        
        tab_layout.addWidget(self.list_widget)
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

        self.image_labels = {}
        self.raw_results = {} # Dışa aktarma için çiğ metinler
        for tab_name, (key, desc) in self.tab_data.items():
            # Yan menüye isim ekle
            self.list_widget.addItem(tab_name)
            
            # Stack paneline eklenecek içerik sayfası
            page_widget = QWidget()
            page_layout = QVBoxLayout(page_widget)
            page_layout.setContentsMargins(12, 12, 12, 12)

            desc_label = QLabel(desc)
            desc_label.setStyleSheet("color: #a371f7; font-weight: bold; font-size: 15px; margin-bottom: 6px;")
            page_layout.addWidget(desc_label)

            scroll_area = QScrollArea()
            scroll_area.setWidgetResizable(True)
            scroll_area.setStyleSheet("QScrollArea { border: 1px solid #30363d; border-radius: 6px; background-color: #0d1117; }")

            content_label = QLabel()
            content_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
            content_label.setStyleSheet("padding: 10px;")
            content_label.setText("<i>Henüz hesaplanmadı...</i>")
            
            scroll_area.setWidget(content_label)
            page_layout.addWidget(scroll_area)

            self.image_labels[key] = content_label
            self.stack_widget.addWidget(page_widget)

        # İlk seçeneği aktive et
        if self.list_widget.count() > 0:
            self.list_widget.setCurrentRow(0)

        splitter.addWidget(right_panel)

        splitter.setSizes([180, 420, 600])
        main_layout.addWidget(splitter, 1)

        # ── Preset Yükleyici Formatı ──
        self._apply_preset(0)

    # ── Sidebar Modül Seçimi ──
    def _module_changed(self, index):
        self.module_mode = index
        is_t_duality = (index == 1)
        is_torsion = (index == 2)
        
        self.bfield_scroll.setVisible(is_t_duality)
        self.combo_isometry.setVisible(is_t_duality)
        self.torsion_group.setVisible(is_torsion)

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
            self._fill_matrix(["-(1 - 2*G*M/r)", "1/(1 - 2*G*M/r)", "r**2", "r**2 * sin(theta)**2"])
        elif index == 3: # FLRW
            self.spin_boyut.setValue(4)
            self.txt_koordinat.setText("t, r, theta, phi")
            self.matris_olustur()
            self._fill_matrix(["-1", "a**2 / (1 - k*r**2)", "a**2 * r**2", "a**2 * r**2 * sin(theta)**2"])
        elif index == 4: # de Sitter
            self.spin_boyut.setValue(4)
            self.txt_koordinat.setText("t, r, theta, phi")
            self.matris_olustur()
            self._fill_matrix(["-(1 - Lambda*r**2/3)", "1/(1 - Lambda*r**2/3)", "r**2", "r**2 * sin(theta)**2"])
        elif index == 0: # Özel
            self.spin_boyut.setValue(2)
            self.txt_koordinat.setText("r, theta")
            self.matris_olustur()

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
            col_label.setStyleSheet("color: #58a6ff; font-weight: bold; font-size: 13px;")
            col_label.setAlignment(Qt.AlignCenter)
            self.metrik_grid.addWidget(col_label, 0, j + 1)

        # Matris hücreleri
        for i in range(n):
            row_label = QLabel(f" {coords[i]} ")
            row_label.setStyleSheet("color: #58a6ff; font-weight: bold; font-size: 13px;")
            row_label.setAlignment(Qt.AlignCenter)
            self.metrik_grid.addWidget(row_label, i + 1, 0)

            row_inputs = []
            for j in range(n):
                inp = QLineEdit()
                inp.setAlignment(Qt.AlignCenter)
                inp.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
                inp.setMinimumWidth(60)
                if i == j:
                    inp.setPlaceholderText("1")
                else:
                    inp.setPlaceholderText("0")

                if j < i:
                    # Alt üçgen: devre dışı (simetri)
                    inp.setEnabled(False)
                    inp.setStyleSheet(
                        "background-color: #161b22; color: #484f58; "
                        "border: 1px dashed #21262d; border-radius: 8px; "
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
            lbl.setStyleSheet("color: #a371f7; font-weight: bold; font-size: 13px;")
            lbl.setAlignment(Qt.AlignCenter)
            self.bfield_grid.addWidget(lbl, 0, j + 1)

        for i in range(n):
            row_label_b = QLabel(f" {coords[i]} ")
            row_label_b.setStyleSheet("color: #a371f7; font-weight: bold; font-size: 13px;")
            row_label_b.setAlignment(Qt.AlignCenter)
            self.bfield_grid.addWidget(row_label_b, i + 1, 0)

            row_inputs_b = []
            for j in range(n):
                inp = QLineEdit()
                inp.setAlignment(Qt.AlignCenter)
                inp.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
                inp.setMinimumWidth(60)
                inp.setPlaceholderText("0")
                
                if i == j:
                    inp.setEnabled(False)
                    inp.setStyleSheet("background-color: #161b22; color: #484f58; border: 1px dashed #21262d; border-radius: 8px; padding: 8px;")
                elif j < i:
                    inp.setEnabled(False)
                    inp.setStyleSheet("background-color: #161b22; color: #484f58; border: 1px dashed #21262d; border-radius: 8px; padding: 8px;")
                
                row_inputs_b.append(inp)
                self.bfield_grid.addWidget(inp, i + 1, j + 1)
            self.bfield_inputs.append(row_inputs_b)

        # Antisimetriyi bağla
        for i in range(n):
            for j in range(i + 1, n):
                self.bfield_inputs[i][j].textChanged.connect(
                    lambda text, _i=i, _j=j: self._antisimetri_guncelle(_i, _j, text)
                )

        # İzometri seçenekleri
        self.combo_isometry.clear()
        for idx, c in enumerate(coords):
            self.combo_isometry.addItem(f"İzometri: {c}", idx)

    def _simetri_guncelle(self, i, j, text):
        """Üst üçgenden alt üçgene simetrik kopyalama."""
        if j < len(self.metrik_inputs) and i < len(self.metrik_inputs):
            self.metrik_inputs[j][i].setText(text)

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
        g_ij = sp.Matrix.zeros(n, n)
        
        # 1. Koordinatları isimleriyle eşleştiren bir sözlük oluştur
        yerel_degiskenler = {str(c): c for c in coords}
        
        for i in range(n):
            for j in range(i, n):
                text = self.metrik_inputs[i][j].text().strip()
                if not text:
                    text = "1" if i == j else "0"
                try:
                    val = sp.sympify(text, locals=yerel_degiskenler)
                    g_ij[i, j] = val
                    g_ij[j, i] = val
                except Exception:
                    QMessageBox.critical(
                        self, "Hata",
                        f"g_{{{coords_str[i]}{coords_str[j]}}} hücresinde geçersiz ifade:\n\"{text}\"\n\n"
                        f"Örnekler: cos(theta), -r**2, 1, sin(theta)**2"
                    )
                    return

        # B-alanını oku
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
                        
        isometry_index = self.combo_isometry.currentIndex() if self.combo_isometry.count() > 0 else 0
        connection_str = self.txt_connection.toPlainText() if hasattr(self, 'txt_connection') else ""
        module_mode = getattr(self, 'module_mode', 0)

        # UI güncelle
        self.btn_hesapla.setEnabled(False)
        self.progress.setVisible(True)
        self.lbl_durum.setVisible(True)
        self.progress.setValue(0)
        self.lbl_durum.setText("Başlıyor...")

        # Sonuçları temizle
        for label in self.image_labels.values():
            label.clear()
            label.setText("<i>Hesaplanıyor...</i>")

        # Thread başlat
        self.thread = HesaplamaThread(
            n=n, 
            coords=coords, 
            g_ij=g_ij, 
            b_ij=b_ij, 
            isometry_idx=isometry_index, 
            connection_str=connection_str, 
            module_mode=module_mode, 
            assumptions=use_assumptions
        )
        self.thread.ilerleme.connect(self._ilerleme_guncelle)
        self.thread.sonuc.connect(self._sonuc_goster)
        self.thread.hata.connect(self._hata_goster)
        self.thread.start()

    def _ilerleme_guncelle(self, yuzde, mesaj):
        self.progress.setValue(yuzde)
        self.lbl_durum.setText(mesaj)

    def _sonuc_goster(self, sonuclar_pixmaps, sonuclar_raw):
        self.raw_results = sonuclar_raw
        for key, label in self.image_labels.items():
            if key in sonuclar_pixmaps:
                content = sonuclar_pixmaps[key]
                if isinstance(content, QPixmap):
                    label.setPixmap(content)
                else:
                    label.setText(f"<i>{content}</i>")

        self.btn_hesapla.setEnabled(True)
        self.btn_export.setEnabled(True) # Hesap bittiğine göre dışa aktarılabilir
        self.lbl_durum.setText(self.lbl_durum.text()) # Yüzde texti kalsın (son success texti geliyor)
        self.lbl_durum.setStyleSheet("color: #3fb950; font-size: 13px; font-weight: bold; padding-left: 4px;")

    def _hata_goster(self, mesaj):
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
        self.lbl_durum.setStyleSheet("color: #8b949e; font-size: 12px; padding-left: 4px;")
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
    def _export_latex(self):
        if not self.raw_results:
            QMessageBox.warning(self, "Hata", "Dışa aktarılacak hesaplanmış tensör yok.")
            return
            
        clipboard = QApplication.clipboard()
        
        latex_text = "% --- Einstein & Eğrilik Analizörü Sonuçları ---\n\n"
        for tab_name, (key, _) in self.tab_data.items():
            if key in self.raw_results:
                raw_val = self.raw_results[key]
                if "sıfırdır" not in raw_val:
                    latex_text += f"% {tab_name}\n{raw_val}\n\n"
                
        clipboard.setText(latex_text)
        QMessageBox.information(self, "Başarılı", "Tüm formüller LaTeX formatında başarıyla panoya (clipboard) kopyalandı!\nMakalenize ctrl+v ile yapıştırabilirsiniz.")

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
