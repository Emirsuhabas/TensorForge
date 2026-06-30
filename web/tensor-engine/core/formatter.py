import sympy as sp


OUTPUT_LABELS = {
    "christoffel": "Christoffel symbols",
    "riemann": "Riemann tensor",
    "ricci": "Ricci tensor",
    "ricciScalar": "Ricci scalar",
    "einstein": "Einstein tensor",
    "geodesic": "Geodesic equations",
}


def latex_component(symbol, upper, lower, value):
    upper_part = f"^{{{upper}}}" if upper else ""
    lower_part = f"_{{{lower}}}" if lower else ""
    return f"${symbol}{upper_part}{lower_part} = {sp.latex(value)}$"


def zero_message(name):
    messages = {
        "christoffel": "All Levi-Civita connection coefficients are zero.",
        "riemann": "All Riemann tensor components are zero; the metric is flat for this calculation.",
        "ricci": "All Ricci tensor components are zero.",
        "einstein": "All Einstein tensor components are zero.",
    }
    return messages.get(name, "No non-zero components found.")
