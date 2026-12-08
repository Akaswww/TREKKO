from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns
import json
import shutil
import subprocess
import platform
import sys
import zipfile
from datetime import datetime

ROOT = Path.cwd()
OUT = ROOT / "REPORT_EVIDENCE"

folders = [
    "01_dataset_analysis",
    "02_model_evaluation",
    "03_model_comparison",
    "04_mesh_simulation",
    "05_ai_guide",
    "06_software_testing",
    "07_hardware_results",
    "08_architecture",
    "09_technical_documentation",
    "10_summary"
]

for folder in folders:
    (OUT / folder).mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 12,
    "axes.titlesize": 15,
    "axes.labelsize": 12,
    "figure.dpi": 150,
    "savefig.dpi": 300
})

EXCLUDE = {
    ".venv", "venv", "node_modules",
    ".git", "REPORT_EVIDENCE",
    "dist", "build", ".gradle",
    "__pycache__", ".pio", "Pods",
    "backups"
}

def allowed(p):
    return not any(x in EXCLUDE for x in p.parts)

def files_with(suffixes):
    return [
        p for p in ROOT.rglob("*")
        if p.is_file()
        and allowed(p.relative_to(ROOT))
        and p.suffix.lower() in suffixes
    ]

def save_plot(path):
    plt.tight_layout()
    plt.savefig(path, bbox_inches="tight")
    plt.close()

summary = {
    "generated_at": datetime.now().isoformat(),
    "platform": platform.platform(),
    "python": sys.version,
    "datasets": [],
    "models": [],
    "tests": []
}

print("=" * 60)
print("TREKKO RESEARCH EVIDENCE GENERATOR")
print("=" * 60)

# ==========================================
# 1. DATASET ANALYSIS
# ==========================================

datasets = files_with({
    ".csv", ".parquet", ".xlsx"
})

for index, path in enumerate(datasets, 1):

    print("Analyzing dataset:", path.name)

    folder = OUT / "01_dataset_analysis" / (
        f"{index:03d}_{path.stem}"
    )
    folder.mkdir(exist_ok=True)

    try:
        if path.suffix == ".csv":
            df = pd.read_csv(path)
        elif path.suffix == ".parquet":
            df = pd.read_parquet(path)
        else:
            df = pd.read_excel(path)

        info = {
            "file": str(path.relative_to(ROOT)),
            "rows": len(df),
            "columns": len(df.columns),
            "duplicates": int(df.duplicated().sum()),
            "missing_values": int(df.isna().sum().sum()),
            "features": list(map(str, df.columns))
        }

        summary["datasets"].append(info)

        (folder / "dataset_info.json").write_text(
            json.dumps(info, indent=2)
        )

        df.dtypes.astype(str).to_csv(
            folder / "data_types.csv"
        )

        df.isna().sum().to_csv(
            folder / "missing_values.csv"
        )

        df.describe(include="all").to_csv(
            folder / "descriptive_statistics.csv"
        )

        numeric = df.select_dtypes(include=np.number)

        if not numeric.empty:

            cols = list(numeric.columns[:20])

            plt.figure(figsize=(13, 10))

            sns.heatmap(
                numeric[cols].corr(),
                cmap="coolwarm",
                center=0,
                annot=len(cols) <= 10,
                fmt=".2f"
            )

            plt.title("Feature Correlation Matrix")

            save_plot(folder / "correlation_heatmap.png")

            for j, col in enumerate(cols):

                values = numeric[col].replace(
                    [np.inf, -np.inf], np.nan
                ).dropna()

                if values.empty:
                    continue

                plt.figure(figsize=(8, 5))

                sns.histplot(
                    values,
                    bins=40,
                    kde=values.nunique() > 1,
                    color="#24578A"
                )

                plt.title(f"Distribution of {col}")
                plt.xlabel(str(col))
                plt.ylabel("Frequency")

                save_plot(
                    folder / f"distribution_{j}.png"
                )

                plt.figure(figsize=(8, 3))

                sns.boxplot(
                    x=values,
                    color="#75AADB"
                )

                plt.title(f"Outlier Analysis: {col}")

                save_plot(
                    folder / f"boxplot_{j}.png"
                )

        for j, col in enumerate(df.columns):

            count = df[col].nunique()

            if 2 <= count <= 15:

                distribution = df[col].value_counts(
                    dropna=False
                )

                distribution.to_csv(
                    folder / f"class_distribution_{j}.csv"
                )

                plt.figure(figsize=(8, 5))

                distribution.plot(
                    kind="bar",
                    color="#24578A"
                )

                plt.title(f"Distribution of {col}")
                plt.ylabel("Number of Records")
                plt.xticks(rotation=35)

                save_plot(
                    folder / f"class_distribution_{j}.png"
                )

    except Exception as e:
        (folder / "error.txt").write_text(str(e))

# ==========================================
# 2. MODEL INVENTORY
# ==========================================

models = files_with({
    ".pkl", ".joblib", ".onnx",
    ".tflite", ".pt", ".pth",
    ".keras", ".h5", ".ubj",
    ".gguf"
})

for path in models:

    info = {
        "name": path.name,
        "path": str(path.relative_to(ROOT)),
        "format": path.suffix,
        "size_mb": round(
            path.stat().st_size / 1024**2, 3
        )
    }

    summary["models"].append(info)

    print("Model found:", path.name)

pd.DataFrame(summary["models"]).to_csv(
    OUT / "02_model_evaluation" / "model_inventory.csv",
    index=False
)

if summary["models"]:

    model_df = pd.DataFrame(summary["models"])

    plt.figure(figsize=(12, 7))

    plt.barh(
        model_df["path"],
        model_df["size_mb"],
        color="#24578A"
    )

    plt.xlabel("Model Size (MB)")
    plt.title("TREKKO Model Storage Requirements")

    save_plot(
        OUT / "03_model_comparison" /
        "model_size_comparison.png"
    )

# ==========================================
# 3. COLLECT EXISTING EVALUATION RESULTS
# ==========================================

keywords = [
    "accuracy", "evaluation", "metrics",
    "confusion", "prediction", "results",
    "report", "validation", "benchmark",
    "comparison", "performance", "shap",
    "importance", "residual", "roc"
]

evidence_files = files_with({
    ".json", ".csv", ".png", ".svg",
    ".jpg", ".jpeg", ".md", ".txt"
})

for path in evidence_files:

    if any(k in path.stem.lower() for k in keywords):

        if path.stat().st_size > 20 * 1024**2:
            continue

        target = (
            OUT / "02_model_evaluation" /
            "existing_results" /
            path.relative_to(ROOT)
        )

        target.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        shutil.copy2(path, target)

# ==========================================
# 4. COLLECT TECHNICAL SOURCE CODE
# ==========================================

source_extensions = {
    ".py", ".ts", ".tsx", ".cpp",
    ".h", ".ino", ".ini", ".java",
    ".kt", ".gradle", ".xml", ".ipynb"
}

source_files = files_with(source_extensions)

inventory = []

for path in source_files:

    relative = path.relative_to(ROOT)

    if any(
        k in path.name.lower()
        for k in ["secret", "credential", "password"]
    ):
        continue

    if path.stat().st_size > 5 * 1024**2:
        continue

    try:
        text = path.read_text(errors="replace")

        inventory.append({
            "file": str(relative),
            "lines": len(text.splitlines()),
            "size_kb": round(
                path.stat().st_size / 1024, 2
            )
        })

        target = (
            OUT / "09_technical_documentation" /
            "source" / relative
        )

        target.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        shutil.copy2(path, target)

    except Exception:
        pass

pd.DataFrame(inventory).to_csv(
    OUT / "09_technical_documentation" /
    "source_inventory.csv",
    index=False
)

# ==========================================
# 5. SOFTWARE TESTING
# ==========================================

def run_test(name, command, cwd):

    print("Running:", name)

    try:
        result = subprocess.run(
            command,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=300
        )

        output = result.stdout + "\n" + result.stderr

        status = (
            "PASS" if result.returncode == 0
            else "FAIL"
        )

    except Exception as e:
        output = str(e)
        status = "NOT COMPLETED"

    (OUT / "06_software_testing" /
     f"{name}.txt").write_text(output)

    summary["tests"].append({
        "test": name,
        "status": status
    })

frontend = ROOT / "frontend_mobile"

if frontend.exists():

    if (frontend / "tsconfig.json").exists():
        run_test(
            "typescript_validation",
            ["npx", "--no-install", "tsc", "--noEmit"],
            frontend
        )

    run_test(
        "production_build",
        ["npm", "run", "build"],
        frontend
    )

    run_test(
        "dependency_audit",
        ["npm", "audit", "--json"],
        frontend
    )

pd.DataFrame(summary["tests"]).to_csv(
    OUT / "06_software_testing" /
    "software_test_results.csv",
    index=False
)

# ==========================================
# 6. APK INFORMATION
# ==========================================

apks = files_with({".apk"})

# Explicitly inspect Android build output
android_output = (
    frontend / "android/app/build/outputs/apk"
)

if android_output.exists():
    apks.extend(android_output.rglob("*.apk"))

apk_info = []

for path in set(apks):

    apk_info.append({
        "name": path.name,
        "size_mb": round(
            path.stat().st_size / 1024**2, 2
        ),
        "path": str(path.relative_to(ROOT))
    })

pd.DataFrame(apk_info).to_csv(
    OUT / "06_software_testing" /
    "apk_information.csv",
    index=False
)

# ==========================================
# 7. PROJECT SUMMARY
# ==========================================

(OUT / "10_summary" / "summary.json").write_text(
    json.dumps(summary, indent=2)
)

lines = [
    "# TREKKO Research Evidence",
    "",
    "## Dataset Inventory",
    "",
    f"Datasets discovered: {len(summary['datasets'])}",
    "",
    "## Model Inventory",
    "",
    f"Model artifacts discovered: {len(summary['models'])}",
    "",
    "## Source Code",
    "",
    f"Source files discovered: {len(inventory)}",
    "",
    "## Software Testing",
    ""
]

for test in summary["tests"]:
    lines.append(
        f"- {test['test']}: {test['status']}"
    )

lines.extend([
    "",
    "## Limitations",
    "",
    "- Model inventory does not establish prediction accuracy.",
    "- Existing evaluation results require provenance review.",
    "- Physical hardware tests require separate evidence.",
    "- No fabricated model metrics are included.",
    "- Mesh simulation results must be labelled as simulated."
])

(OUT / "10_summary" /
 "RESULTS_SUMMARY.md").write_text(
    "\n".join(lines)
)

# ==========================================
# 8. CREATE ZIP
# ==========================================

destination = (
    Path.home() / "Downloads" /
    "TREKKO_REPORT_EVIDENCE.zip"
)

with zipfile.ZipFile(
    destination,
    "w",
    zipfile.ZIP_DEFLATED
) as archive:

    for path in OUT.rglob("*"):

        if path.is_file():
            archive.write(
                path,
                path.relative_to(ROOT)
            )

print("=" * 60)
print("REPORT EVIDENCE GENERATED")
print("Datasets:", len(summary["datasets"]))
print("Model artifacts:", len(summary["models"]))
print("Source files:", len(inventory))
print("ZIP:", destination)
print("=" * 60)
