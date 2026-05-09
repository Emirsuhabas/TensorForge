import os
import sys
import time
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from PyQt5.QtWidgets import QApplication

from src.einstein_analyzer import AnaPencere, HesaplamaThread

APP = None


def _app():
    global APP
    APP = QApplication.instance() or APP or QApplication(sys.argv)
    return APP


def _wait_for_thread(window, timeout=20):
    deadline = time.time() + timeout
    while window.thread and window.thread.isRunning() and time.time() < deadline:
        QApplication.processEvents()
        time.sleep(0.05)

    for _ in range(5):
        QApplication.processEvents()
        time.sleep(0.02)

    if window.thread and window.thread.isRunning():
        raise TimeoutError("Calculation did not finish before timeout")


def _select_outputs(window, keys):
    for key, checkbox in window.module_checkboxes.items():
        checkbox.setChecked(key in keys)


def test_latex_renderer_handles_matrices_and_display_math():
    _app()
    matrix_pixmap = HesaplamaThread.latex_to_pixmap(r"$g^{ij} = \begin{bmatrix}1 & 0\\0 & 1\end{bmatrix}$")
    geodesic_pixmap = HesaplamaThread.latex_to_pixmap(r"$$ \ddot{x} = 0 $$")

    assert matrix_pixmap is not None
    assert not matrix_pixmap.isNull()
    assert geodesic_pixmap is not None
    assert not geodesic_pixmap.isNull()


def test_minkowski_smoke_validation():
    _app()
    window = AnaPencere()
    _select_outputs(window, {"christoffel", "riemann", "ricci", "ricci_scalar", "einstein"})
    window._apply_preset(1)
    window.hesapla()
    _wait_for_thread(window)

    assert window.raw_results["validation"].startswith("Validation Passed")
    assert "Minkowski" in window.raw_results["validation"]
    assert window.raw_results["calc_time_ms"] > 0


def test_t_duality_smoke():
    _app()
    window = AnaPencere()
    _select_outputs(window, set())
    window.spin_boyut.setValue(2)
    window.txt_koordinat.setText("x, y")
    window.matris_olustur()
    window._fill_matrix(["R**2", "1"])
    window.bfield_inputs[0][1].setText("B")
    window._enforce_bfield_antisymmetry()
    window._module_changed(1)
    window.combo_isometry.setCurrentIndex(0)
    window.hesapla()
    _wait_for_thread(window)

    assert "g'_{ij}" in window.raw_results["buscher"]
    assert "B'_{ij}" in window.raw_results["buscher"]


if __name__ == "__main__":
    test_latex_renderer_handles_matrices_and_display_math()
    test_minkowski_smoke_validation()
    test_t_duality_smoke()
    print("All smoke tests passed.")
