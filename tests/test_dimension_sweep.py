import os
import sys
import time
from pathlib import Path

import sympy as sp

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from PyQt5.QtWidgets import QApplication, QMessageBox

from src.einstein_analyzer import AnaPencere, HesaplamaThread

QMessageBox.information = lambda *args, **kwargs: QMessageBox.Ok

APP = None


SAFE_KEYS = {"christoffel", "riemann", "ricci", "ricci_scalar", "einstein", "geodezik"}
ALL_KEYS = {
    "christoffel",
    "riemann",
    "riemann_low",
    "ricci",
    "ricci_scalar",
    "einstein",
    "kretschmann",
    "schouten",
    "weyl",
    "invariants",
    "pontryagin",
    "geodezik",
}
TORSION_KEYS = {"christoffel", "torsion", "torsion_scalars"}


def _app():
    global APP
    APP = QApplication.instance() or APP or QApplication(sys.argv)
    return APP


def _wait(window, timeout):
    deadline = time.time() + timeout
    while window.thread and window.thread.isRunning() and time.time() < deadline:
        QApplication.processEvents()
        time.sleep(0.05)

    for _ in range(5):
        QApplication.processEvents()
        time.sleep(0.02)

    if window.thread and window.thread.isRunning():
        raise TimeoutError("Calculation timed out")


def _select_outputs(window, keys):
    for key, checkbox in window.result_checkboxes.items():
        checkbox.setChecked(key in keys)


def _run_case(n, coords, diag, keys=SAFE_KEYS, timeout=30, module_index=0, connection=""):
    app = _app()
    window = AnaPencere()
    window._module_changed(module_index)
    _select_outputs(window, keys)
    window.spin_boyut.setValue(n)
    window.txt_koordinat.setText(coords)
    window.matris_olustur()
    window._fill_matrix(diag)
    if connection:
        window.txt_connection.setPlainText(connection)
    window.hesapla()
    _wait(window, timeout)

    assert window.raw_results["calc_time_ms"] > 0
    for key in keys:
        assert key in window.raw_results
        assert window.raw_results[key] != "Hesaplanmadı. Bu çıktıyı seçip hesaplamayı çalıştırın."
    app.processEvents()
    return window.raw_results


def test_dimensions_2_to_11_safe_outputs():
    cases = [
        (2, "r, theta", ["1", "r**2"]),
        (3, "t, x, y", ["-1", "exp(2*H*t)", "2"]),
        (4, "t, x, y, z", ["-1", "exp(2*H*t)", "exp(2*H*t)", "exp(2*H*t)"]),
        (5, "t, x1, x2, x3, x4", ["-1", "exp(2*H*t)", "2", "3", "4"]),
        (6, "t, x1, x2, x3, x4, x5", ["-1", "exp(2*H*t)", "2", "3", "4", "5"]),
        (7, "t, x1, x2, x3, x4, x5, x6", ["-1", "exp(2*H*t)", "2", "3", "4", "5", "6"]),
        (8, "t, x1, x2, x3, x4, x5, x6, x7", ["-1", "exp(2*H*t)", "2", "3", "4", "5", "6", "7"]),
        (9, "t, x1, x2, x3, x4, x5, x6, x7, x8", ["-1", "exp(2*H*t)", "2", "3", "4", "5", "6", "7", "8"]),
        (10, "t, x1, x2, x3, x4, x5, x6, x7, x8, x9", ["-1", "exp(2*H*t)", "2", "3", "4", "5", "6", "7", "8", "9"]),
        (11, "t, x1, x2, x3, x4, x5, x6, x7, x8, x9, x10", ["-1", "exp(2*H*t)", "2", "3", "4", "5", "6", "7", "8", "9", "10"]),
    ]

    for n, coords, diag in cases:
        results = _run_case(n, coords, diag, SAFE_KEYS, timeout=45)
        assert "ricci_scalar" in results


def test_all_result_categories_complete_on_light_metric():
    results = _run_case(
        2,
        "r, theta",
        ["1", "r**2"],
        ALL_KEYS,
        timeout=30,
    )
    for key in ALL_KEYS:
        assert key in results


def test_torsion_mode_uses_custom_affine_connection():
    results = _run_case(
        2,
        "r, theta",
        ["1", "r**2"],
        TORSION_KEYS,
        timeout=30,
        module_index=2,
        connection="Gamma^0_12 = r\nGamma^0_21 = -r",
    )
    assert "T^" in results["torsion"]
    assert "T_{ijk} T^{ijk}" in results["torsion_scalars"]


def test_buscher_2d_expected_symbolic_result():
    R, B = sp.symbols("R B")
    metric = sp.Matrix([[R**2, 0], [0, 1]])
    bfield = sp.Matrix([[0, B], [-B, 0]])

    g_dual, b_dual = HesaplamaThread.buscher_transform(metric, bfield, 0)

    expected_g = sp.Matrix([[1 / R**2, B / R**2], [B / R**2, 1 + B**2 / R**2]])
    expected_b = sp.Matrix([[0, 0], [0, 0]])

    assert sp.simplify(g_dual - expected_g) == sp.zeros(2)
    assert sp.simplify(b_dual - expected_b) == sp.zeros(2)


def test_buscher_3d_expected_symbolic_result():
    R, S, A, B, C, D = sp.symbols("R S A B C D")
    metric = sp.Matrix([[R**2, A, 0], [A, S**2, 0], [0, 0, 1]])
    bfield = sp.Matrix([[0, B, C], [-B, 0, D], [-C, -D, 0]])

    g_dual, b_dual = HesaplamaThread.buscher_transform(metric, bfield, 0)

    expected_g = sp.Matrix([
        [1 / R**2, B / R**2, C / R**2],
        [B / R**2, S**2 - (A**2 - B**2) / R**2, B * C / R**2],
        [C / R**2, B * C / R**2, 1 + C**2 / R**2],
    ])
    expected_b = sp.Matrix([
        [0, A / R**2, 0],
        [-A / R**2, 0, D - A * C / R**2],
        [0, -D + A * C / R**2, 0],
    ])

    assert sp.simplify(g_dual - expected_g) == sp.zeros(3)
    assert sp.simplify(b_dual - expected_b) == sp.zeros(3)


if __name__ == "__main__":
    test_dimensions_2_to_11_safe_outputs()
    test_all_result_categories_complete_on_light_metric()
    test_buscher_2d_expected_symbolic_result()
    test_buscher_3d_expected_symbolic_result()
    print("Dimension sweep and Buscher tests passed.")
