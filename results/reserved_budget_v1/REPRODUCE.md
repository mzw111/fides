# Exact cohort reproduction

This supplements the original REPORT.md. Its generic reproduction example defaults to the 150-file cohort; for the reserved 225-file cohort use this exact command instead. Original generated report and hash inventory are preserved.

```powershell
& "C:\Users\mzwad\AppData\Local\Programs\Python\Python311\python.exe" "C:\Users\mzwad\OneDrive\Desktop\Documents\ChatGPT\Fides\repo_publish\results\reserved_budget_v1\executed_selection_benchmark.py" "--root" "C:\Users\mzwad\OneDrive\Desktop\Documents\ChatGPT\Fides\repo_publish" "--manifest" "C:\Users\mzwad\OneDrive\Desktop\Documents\ChatGPT\Fides\repo_publish\dataset\reserved_author_disjoint\dataset_manifest.csv" "--audio-dir" "C:\Users\mzwad\OneDrive\Desktop\Documents\ChatGPT\Fides\repo_publish\dataset\reserved_author_disjoint\audio" "--metadata-csv" "C:\Users\mzwad\OneDrive\Desktop\Documents\ChatGPT\Fides\repo_publish\dataset\metadata\train_metadata.csv" "--experiment-id" "RESERVED-BUDGET-225-v1" "--output-dir" "C:\Users\mzwad\OneDrive\Desktop\Documents\ChatGPT\Fides\repo_publish\results\reserved_budget_v1_reproduction"
```

The preserved executed source is byte-identical to run_config.json script_sha256. Use the recorded Python/NumPy/SciPy/soundfile versions. The script refuses to overwrite an existing output directory. All manifest audio hashes and metadata labels are rechecked. Each cohort fits its own unlabeled transductive scaling/RBF bandwidth; frozen feature and policy hyperparameters remain unchanged.
