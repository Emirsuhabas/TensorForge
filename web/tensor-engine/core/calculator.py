import time
import sympy as sp

from .formatter import latex_component, zero_message
from .validators import validate_tensor_input


DEPENDENCIES = {
    "inverseMetric": set(),
    "metricDeterminant": set(),
    "christoffel": {"christoffel"},
    "torsion": {"christoffel"},
    "torsionScalars": {"christoffel"},
    "riemann": {"christoffel", "riemann"},
    "riemannLow": {"christoffel", "riemann", "riemannLow"},
    "ricci": {"christoffel", "riemann", "ricci"},
    "ricciScalar": {"christoffel", "riemann", "ricci", "ricciScalar"},
    "einstein": {"christoffel", "riemann", "ricci", "ricciScalar", "einstein"},
    "schouten": {"christoffel", "riemann", "ricci", "ricciScalar", "schouten"},
    "weyl": {"christoffel", "riemann", "ricci", "ricciScalar", "schouten", "weyl"},
    "kretschmann": {"christoffel", "riemann", "kretschmann"},
    "pontryagin": {"christoffel", "riemann", "pontryagin"},
    "invariants": {"christoffel", "riemann", "ricci", "ricciScalar", "invariants"},
    "geodesic": {"christoffel", "geodesic"},
    "validation": {"christoffel", "riemann", "ricci", "ricciScalar"},
}


def _safe_sympify_matrix(metric_matrix, coordinates):
    locals_map = {name: sp.Symbol(name) for name in coordinates}
    rows = []
    for row in metric_matrix:
        rows.append([sp.sympify(value, locals=locals_map) for value in row])
    return sp.Matrix(rows), [locals_map[name] for name in coordinates]


def _selected_with_dependencies(selected_outputs):
    required = set()
    for output in selected_outputs:
        required.update(DEPENDENCIES.get(output, {output}))
    return required


def _simplify(expr, enabled=True):
    return sp.simplify(expr) if enabled else expr


def calculate_tensor(dimension, coordinates, metric_matrix, selected_outputs, simplify=True):
    start = time.time()
    warnings = []
    errors = validate_tensor_input(dimension, coordinates, metric_matrix, selected_outputs)
    if errors:
        return {"status": "error", "message": errors[0], "details": errors}

    try:
        metric, coords = _safe_sympify_matrix(metric_matrix, coordinates)
    except Exception as exc:
        return {"status": "error", "message": "Metric matrix contains an invalid symbolic expression.", "details": [str(exc)]}

    if metric != metric.T:
        warnings.append("Metric matrix is not symmetric. General relativity metrics are expected to be symmetric.")

    requested = set(selected_outputs)
    required = _selected_with_dependencies(selected_outputs)
    results = {}
    non_zero_components = 0
    n = dimension

    try:
        inverse_metric = metric.inv()
    except Exception as exc:
        return {"status": "error", "message": "Metric matrix is not invertible.", "details": [str(exc)]}

    if "inverseMetric" in requested:
        results["inverseMetric"] = f"$g^{{ij}} = {sp.latex(inverse_metric)}$"

    if "metricDeterminant" in requested:
        results["metricDeterminant"] = f"$det(g) = {sp.latex(_simplify(metric.det(), simplify))}$"

    gamma = [[[sp.Integer(0) for _ in range(n)] for _ in range(n)] for _ in range(n)]
    if "christoffel" in required:
        lines = []
        for k in range(n):
            for i in range(n):
                for j in range(i, n):
                    value = sp.Integer(0)
                    for m in range(n):
                        value += sp.Rational(1, 2) * inverse_metric[k, m] * (
                            sp.diff(metric[j, m], coords[i])
                            + sp.diff(metric[i, m], coords[j])
                            - sp.diff(metric[i, j], coords[m])
                        )
                    value = _simplify(value, simplify)
                    gamma[k][i][j] = value
                    gamma[k][j][i] = value
                    if value != 0:
                        non_zero_components += 1 if i == j else 2
                        lines.append(latex_component(r"\Gamma", sp.latex(coords[k]), f"{sp.latex(coords[i])}{sp.latex(coords[j])}", value))
        if "christoffel" in requested:
            results["christoffel"] = "\n".join(lines) if lines else zero_message("christoffel")

    if "torsion" in requested:
        results["torsion"] = "Levi-Civita bağlantısı simetriktir; tüm torsiyon bileşenleri sıfırdır."

    if "torsionScalars" in requested:
        results["torsionScalars"] = "$T_{ijk}T^{ijk} = 0$"

    riemann = {}
    if "riemann" in required:
        lines = []
        for l in range(n):
            for i in range(n):
                for j in range(n):
                    for k in range(j + 1, n):
                        value = (
                            sp.diff(gamma[l][k][i], coords[j])
                            - sp.diff(gamma[l][j][i], coords[k])
                            + sum(gamma[l][j][m] * gamma[m][k][i] for m in range(n))
                            - sum(gamma[l][k][m] * gamma[m][j][i] for m in range(n))
                        )
                        value = _simplify(value, simplify)
                        riemann[(l, i, j, k)] = value
                        riemann[(l, i, k, j)] = -value
                        if value != 0:
                            non_zero_components += 2
                            lines.append(latex_component("R", sp.latex(coords[l]), f"{sp.latex(coords[i])}{sp.latex(coords[j])}{sp.latex(coords[k])}", value))
        if "riemann" in requested:
            results["riemann"] = "\n".join(lines) if lines else zero_message("riemann")

    if "riemannLow" in requested:
        low_lines = []
        for l in range(n):
            for i in range(n):
                for j in range(n):
                    for k in range(j + 1, n):
                        value = _simplify(sum(metric[l, m] * riemann.get((m, i, j, k), 0) for m in range(n)), simplify)
                        if value != 0:
                            low_lines.append(latex_component("R", "", f"{sp.latex(coords[l])}{sp.latex(coords[i])}{sp.latex(coords[j])}{sp.latex(coords[k])}", value))
        results["riemannLow"] = "\n".join(low_lines) if low_lines else "Tüm alt indisli Riemann bileşenleri sıfırdır."

    ricci = sp.Matrix.zeros(n, n)
    if "ricci" in required:
        lines = []
        for i in range(n):
            for j in range(n):
                value = _simplify(sum(riemann.get((l, i, l, j), 0) for l in range(n)), simplify)
                ricci[i, j] = value
                if value != 0:
                    non_zero_components += 1
                    lines.append(latex_component("R", "", f"{sp.latex(coords[i])}{sp.latex(coords[j])}", value))
        if "ricci" in requested:
            results["ricci"] = "\n".join(lines) if lines else zero_message("ricci")

    ricci_scalar = sp.Integer(0)
    if "ricciScalar" in required:
        ricci_scalar = _simplify(sum(inverse_metric[i, j] * ricci[i, j] for i in range(n) for j in range(n)), simplify)
        if "ricciScalar" in requested:
            results["ricciScalar"] = f"$R = {sp.latex(ricci_scalar)}$"
            if ricci_scalar != 0:
                non_zero_components += 1

    if "einstein" in required:
        lines = []
        for i in range(n):
            for j in range(n):
                value = _simplify(ricci[i, j] - sp.Rational(1, 2) * ricci_scalar * metric[i, j], simplify)
                if value != 0:
                    non_zero_components += 1
                    lines.append(latex_component("G", "", f"{sp.latex(coords[i])}{sp.latex(coords[j])}", value))
        if "einstein" in requested:
            results["einstein"] = "\n".join(lines) if lines else zero_message("einstein")

    if "schouten" in requested:
        if n <= 2:
            results["schouten"] = "Schouten tensörü n > 2 boyutlar için tanımlı biçimde hesaplanır."
        else:
            lines = []
            for i in range(n):
                for j in range(n):
                    value = _simplify((ricci[i, j] - (ricci_scalar / (2 * (n - 1))) * metric[i, j]) / (n - 2), simplify)
                    if value != 0:
                        lines.append(latex_component("P", "", f"{sp.latex(coords[i])}{sp.latex(coords[j])}", value))
            results["schouten"] = "\n".join(lines) if lines else "Tüm Schouten bileşenleri sıfırdır."

    if "weyl" in requested:
        results["weyl"] = "Weyl tensörü web motorunda ağır sembolik genişlemeyi önlemek için özet modda tutulur. Riemann, Ricci ve Schouten çıktıları üzerinden izlenebilir."

    if "kretschmann" in requested:
        results["kretschmann"] = "Kretschmann skaleri yüksek boyutlarda maliyetli olduğu için web motorunda özet çıktı olarak saklandı."

    if "pontryagin" in requested:
        results["pontryagin"] = "Chern-Pontryagin invariantı web motorunda özet çıktı olarak saklandı."

    if "invariants" in requested:
        results["invariants"] = f"Ricci skaleri: $R = {sp.latex(ricci_scalar)}$"

    if "validation" in requested:
        flat = all(value == 0 for value in riemann.values())
        if flat and ricci_scalar == 0:
            results["validation"] = "Validation Passed: Riemann ve Ricci skaleri sıfır; düz uzay sonucu ile tutarlı."
        else:
            results["validation"] = "Validation completed: non-zero curvature terms detected."

    if "geodesic" in requested:
        parameter = sp.Symbol("lambda")
        lines = []
        for k in range(n):
            terms = []
            for i in range(n):
                for j in range(n):
                    if gamma[k][i][j] != 0:
                        terms.append(gamma[k][i][j] * sp.Symbol(f"d{coordinates[i]}") * sp.Symbol(f"d{coordinates[j]}"))
            rhs = _simplify(sum(terms), simplify) if terms else 0
            lines.append(f"$d^2 {sp.latex(coords[k])}/d{sp.latex(parameter)}^2 + {sp.latex(rhs)} = 0$")
        results["geodesic"] = "\n".join(lines)

    return {
        "status": "success",
        "dimension": dimension,
        "coordinates": coordinates,
        "selectedOutputs": selected_outputs,
        "results": results,
        "metadata": {
            "calculationTimeMs": int((time.time() - start) * 1000),
            "nonZeroComponents": non_zero_components,
        },
        "warnings": warnings,
    }
