from importlib.util import find_spec

PYTHON_PACKAGES = [
    "psutil",
    "packaging",
    "pydantic",
    "yaml",
    "requests",
    "pytest",
    "pytest_cov",
    "PySide6",
]

def check_python_requirements():
    results = {}

    for package in PYTHON_PACKAGES:
        try:
            results[package] = (
                "installed" if find_spec(package) else "missing"
            )
        except (ImportError, ValueError):
            results[package] = "missing"

    return results

def print_requirements():
    results = check_python_requirements()
    print("\n========== PYTHON REQUIREMENTS ==========")

    for package, status in results.items():
        print(f"{package:15} {status}")

    return results
