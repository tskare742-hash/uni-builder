from .environment import scan_environment
from .requirements import check_python_requirements

def generate_repair_report():
    environment = scan_environment()
    python_packages = check_python_requirements()

    recommendations = []

    for name, item in environment.items():
        if item["status"] == "missing":
            recommendations.append(
                f"Install or configure missing tool: {name}"
            )

    for package, status in python_packages.items():
        if status == "missing":
            recommendations.append(
                f"Install missing Python package: {package}"
            )

    return {
        "healthy": not recommendations,
        "recommendations": recommendations,
        "environment": environment,
        "python_packages": python_packages
    }

def print_repair_report():
    report = generate_repair_report()

    print("\n========== UNI-BUILD REPAIR REPORT ==========")

    if report["healthy"]:
        print("All checked dependencies are available.")
    else:
        for recommendation in report["recommendations"]:
            print("[ACTION REQUIRED]", recommendation)

    return report
