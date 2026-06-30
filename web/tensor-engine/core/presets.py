PRESETS = {
    "minkowski": {
        "title": "Minkowski Space",
        "dimension": 4,
        "coordinates": ["t", "x", "y", "z"],
        "metricMatrix": [
            ["-1", "0", "0", "0"],
            ["0", "1", "0", "0"],
            ["0", "0", "1", "0"],
            ["0", "0", "0", "1"],
        ],
    },
    "polar2d": {
        "title": "2D Polar Coordinates",
        "dimension": 2,
        "coordinates": ["r", "theta"],
        "metricMatrix": [["1", "0"], ["0", "r**2"]],
    },
    "schwarzschild_simple": {
        "title": "Schwarzschild Metric",
        "dimension": 4,
        "coordinates": ["t", "r", "theta", "phi"],
        "metricMatrix": [
            ["-(1 - 2*M/r)", "0", "0", "0"],
            ["0", "1/(1 - 2*M/r)", "0", "0"],
            ["0", "0", "r**2", "0"],
            ["0", "0", "0", "r**2*sin(theta)**2"],
        ],
    },
}
