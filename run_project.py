from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
steps = [
    ROOT / "src" / "generate_data.py",
    ROOT / "src" / "clean_sales.py",
    ROOT / "src" / "build_database.py",
    ROOT / "src" / "make_charts.py",
]

for step in steps:
    print(f"\\n{'=' * 65}\\nRunning: {step.name}\\n{'=' * 65}")
    subprocess.run([sys.executable, str(step)], cwd=ROOT, check=True)

print("\\nProject completed successfully.")
print("See the reports/ and charts/ folders for generated outputs.")
