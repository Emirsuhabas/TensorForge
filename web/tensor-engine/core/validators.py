def validate_tensor_input(dimension, coordinates, metric_matrix, selected_outputs):
    errors = []

    if not isinstance(dimension, int) or dimension < 2 or dimension > 6:
        errors.append("Dimension must be an integer between 2 and 6 for web calculations.")

    if not isinstance(coordinates, list) or len(coordinates) != dimension:
        errors.append("Coordinates must be a list and match dimension.")

    if len(set(coordinates or [])) != len(coordinates or []):
        errors.append("Coordinate names must be unique.")

    if not isinstance(metric_matrix, list) or len(metric_matrix) != dimension:
        errors.append("Metric matrix must be square and match dimension.")
    else:
        for row in metric_matrix:
            if not isinstance(row, list) or len(row) != dimension:
                errors.append("Metric matrix must be square and match dimension.")
                break

    if not isinstance(selected_outputs, list) or not selected_outputs:
        errors.append("At least one tensor output must be selected.")

    return errors
