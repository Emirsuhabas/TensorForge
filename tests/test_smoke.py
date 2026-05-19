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
    for key, checkbox in window.result_checkboxes.items():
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


def test_latex_export_keeps_zero_results_and_skips_unselected_outputs():
    _app()
    window = AnaPencere()
    window.raw_results = {
        "christoffel": "Tüm Levi-Civita sembolleri sıfırdır (düz uzay).",
        "riemann": r"$R^{t}_{xtx} = H^{2}$",
        "ricci": "Hesaplanmadı. Bu çıktıyı seçip hesaplamayı çalıştırın.",
        "einstein": "Tüm Einstein tensör bileşenleri sıfırdır (Vakum).",
    }

    plain_text, html_text = window._build_latex_export()

    assert "Christoffel" in plain_text
    assert "Tüm Levi-Civita" in plain_text
    assert "Riemann" in plain_text
    assert "Einstein" in plain_text
    assert "Hesaplanmadı" not in plain_text
    assert "% Christoffel" not in plain_text
    assert "<section" in html_text
    assert "background:#171b20" in html_text


def test_latex_export_builds_rendered_clipboard_image():
    _app()
    window = AnaPencere()
    pixmap = HesaplamaThread.latex_to_pixmap(r"$R = 12 H^{2}$")
    window.raw_results = {
        "ricci_scalar": r"$R = 12 H^{2}$",
        "ricci": "Hesaplanmadı. Bu çıktıyı seçip hesaplamayı çalıştırın.",
    }
    window.cached_pixmaps = {"ricci_scalar": pixmap}

    sections = window._export_sections()
    image = window._build_result_image_export(sections)

    assert len(sections) == 1
    assert not image.isNull()
    assert image.width() > 0
    assert image.height() > 0


def test_spacetime_presets_are_consistent():
    _app()
    window = AnaPencere()
    expected = {
        1: (4, "t, x, y, z", ["-1", "1", "1", "1"]),
        2: (4, "t, r, theta, phi", ["-(1 - 2*M/r)", "1/(1 - 2*M/r)", "r**2", "r**2 * sin(theta)**2"]),
        3: (4, "t, x, y, z", ["-1", "exp(2*H*t)", "exp(2*H*t)", "exp(2*H*t)"]),
        4: (
            5,
            "t, r, chi, theta, phi",
            [
                "-(1 - mu/r**2)",
                "1/(1 - mu/r**2)",
                "r**2",
                "r**2 * sin(chi)**2",
                "r**2 * sin(chi)**2 * sin(theta)**2",
            ],
        ),
        5: (
            11,
            "t, x1, x2, x3, x4, x5, x6, x7, x8, x9, x10",
            ["-1"] + ["exp(2*H*t)"] * 10,
        ),
    }

    for index, preset in expected.items():
        assert window._get_preset_data(index) == preset


if __name__ == "__main__":
    test_latex_renderer_handles_matrices_and_display_math()
    test_minkowski_smoke_validation()
    test_t_duality_smoke()
    test_latex_export_keeps_zero_results_and_skips_unselected_outputs()
    test_latex_export_builds_rendered_clipboard_image()
    test_spacetime_presets_are_consistent()
    print("All smoke tests passed.")
