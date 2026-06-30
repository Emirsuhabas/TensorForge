import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENGINE_ROOT = PROJECT_ROOT / "tensor-engine"
if str(ENGINE_ROOT) not in sys.path:
    sys.path.insert(0, str(ENGINE_ROOT))

from core.calculator import calculate_tensor


def test_minkowski_metric_is_flat():
    result = calculate_tensor(
        4,
        ["t", "x", "y", "z"],
        [["-1", "0", "0", "0"], ["0", "1", "0", "0"], ["0", "0", "1", "0"], ["0", "0", "0", "1"]],
        ["christoffel", "ricci", "ricciScalar", "einstein"],
    )

    assert result["status"] == "success"
    assert "zero" in result["results"]["christoffel"].lower()
    assert result["results"]["ricciScalar"] == "$R = 0$"


def test_invalid_dimension_returns_error():
    result = calculate_tensor(3, ["x", "y"], [["1", "0"], ["0", "1"]], ["ricci"])

    assert result["status"] == "error"
    assert "Coordinates" in result["message"]


if __name__ == "__main__":
    test_minkowski_metric_is_flat()
    test_invalid_dimension_returns_error()
    print("Tensor engine tests passed.")
