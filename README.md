# LagFuse 🔗⏱️

**Output-Observability-Guided Lag-Bin Aggregation without Pair Materialization**

This repository preserves the **original experiment scripts and recorded CSV inputs/results** supplied with the LagFuse research artifact. It is a curated source-and-data subset, **not** a substitute implementation of the native DuckDB operator described in the paper. The original experiment implementation is preserved, with only a few filename literals updated where necessary to match renamed CSV files.

## 🌟 Key contributions

1. **🔍 Output-observability certificate.** A specialized lag-bin aggregation is sound only when each key-local measurement/bin has a contiguous event-partner interval, bound output expressions do not observe individual event identities, and the supported aggregate can process repeated values in constant time.
2. **⚙️ Pair-free aggregation.** Instead of enumerating every matching event–measurement pair, two upper-bound searches determine its multiplicity κ. The certified route updates COUNT(*), SUM and sum of squares using κ, κx and κx² (with SQL null semantics handled separately by the native implementation). Unsupported SQL falls back to the regular DuckDB plan.
3. **📈 Mechanism and route-cost evaluation.** The paper separates semantic legality from performance. It compares the specialized route with stock DuckDB and a matched Seek-Enumerate control, and examines overlap density, group fan-out, bin counts, and workload-dependent route choice. The existing scripts in this archive reproduce the **standalone group/bin mechanism sweep** and **untimed Alibaba structural-work census**; the complete native system is not packaged here.

## 📁 Repository structure

```text
LagFuse/
├── 📖 README.md
├── 🧾 LICENSE_NOTICE.md
├── 🔎 PROVENANCE.json
├── 🐍 requirements.txt
├── 🎨 requirements-visualization.txt
├── 📂 data/
│   ├── 📊 deployment_results.csv                # Archived deployment measurements
│   └── 📊 holdout_results.csv                   # Archived holdout measurements
├── 🧪 experiments/
│   ├── 🔍 structural_census/
│   │   ├── 📂 analysis/
│   │   │   ├── 🐍 run_structural_census.py # Original 84-configuration runner
│   │   │   └── 📊 structural_census.csv  # Recorded structural statistics
│   │   └── 📂 data/
│   │       └── 📊 alibaba_server_usage_normalized.csv
│   ├── ⏱️ multibin_sweep/
│   │   └── 📂 benchmark/
│   │       ├── ⚡ run_multibin_sweep.cpp   # Original C++17 mechanism benchmark
│   │       ├── 🐍 make_multibin_figure.py # Optional plot-generation source
│   │       └── 📊 multibin_sweep.csv    # Archived benchmark results
│   └── 📉 trace_analysis/
│       ├── 📊 container_storage.csv     # Storage holdout records
│       └── 📊 cost_breadth.csv          # Route/scale records
├── 🛠️ scripts/
│   ├── 🐍 rebuild_figure7.py              # Historical plotting utility
│   └── 📂 legacy_figures/
│       ├── 🐍 outline_figure_fonts.py
│       ├── 🐍 r74p38_fig_audit.py
│       ├── 🐍 redraw_targets.py
│       └── 🐍 verify_build.py
└── 📋 docs/
    └── source_manifest.tsv                # Original → current path and SHA-256
```

**Preservation policy:** All **7 original Python source files, 1 original C++ source file, and 7 CSV files** from the supplied archive are retained. The seven CSVs and the C++ source are byte-for-byte identical; five Python scripts have only filename-literal changes required by the new names. No algorithm or experiment implementation was replaced. See [`docs/source_manifest.tsv`](docs/source_manifest.tsv) to verify hashes and locate original paths.

## 🧰 Requirements

- Python **3.9+**, pip
- C++17 compiler (e.g. **g++**) for the standalone multibin benchmark
- `numpy`, `pandas`, `matplotlib` for the structural analysis and figures
- Optional: `PyMuPDF`, `lxml`, Inkscape and Linux Libertine for some historical figure utilities

```bash
# Run in the extracted LagFuse/ repository root.
python -m pip install -r requirements.txt
```

For the optional archived figure utilities:

```bash
python -m pip install -r requirements-visualization.txt
```

## 🚀 Running the original code

### 🔍 1. Structural-work census (84 configurations)

The original script reads normalized Alibaba `server_usage` telemetry and evaluates seven machine-set limits × six event-sampling strides × two event-key regimes. It reports structural proxy quantities; **these are not DuckDB execution timings**. From the repository root:

```bash
mkdir -p outputs
python experiments/structural_census/analysis/run_structural_census.py \
  --input experiments/structural_census/data/alibaba_server_usage_normalized.csv \
  --csv outputs/structural_census.csv \
  --figure outputs/structural_census.pdf
```

Compare the generated CSV with the archived source data at `experiments/structural_census/analysis/structural_census.csv`. The PDF is created only when running the script and is not included in the repository archive.

### ⏱️ 2. Group × lag-bin C++ benchmark (20 configurations)

The original C++17 runner executes a **standalone**, deterministic mechanism comparison, not the DuckDB 1.5.5 native operator. It uses 4,096 event rows and 4,096 measurement rows per configuration, five group counts (4–1,024) and four lag-bin counts (2–16), checks COUNT/SUM/SUMSQ equality and measures seven repeats per route.

```bash
mkdir -p outputs
g++ -O3 -std=c++17 \
  experiments/multibin_sweep/benchmark/run_multibin_sweep.cpp \
  -o outputs/lagfuse_multibin
./outputs/lagfuse_multibin outputs/multibin_sweep.csv
```

The benchmark returns a nonzero exit status if its equality check fails. Its timing CSV is machine-dependent: **do not expect performance numbers identical to the archived file** (`experiments/multibin_sweep/benchmark/multibin_sweep.csv`).

### 🎨 3. Optional figure-generation scripts

The original multibin plotting script is also preserved. It reads the archived sweep CSV next to it:

```bash
python experiments/multibin_sweep/benchmark/make_multibin_figure.py
```

This produces `multibin_sensitivity.pdf` locally; the output is ignored by Git. Other original scripts under `scripts/` are retained for completeness, but **some rely on excluded manuscript PDFs, LaTeX builds, external fonts, unpublished B/C-paper inputs or absolute paths from the former archive**. They are historical utilities and are not part of a verified standalone reproduction pipeline. No figures or paper assets are distributed in this ZIP.

## 📊 Data and evidence

| File / directory | Meaning |
|---|---|
| `data/deployment_results.csv` | Archived deployment grid timings and metadata |
| `data/holdout_results.csv` | Archived same-provider holdout records |
| `experiments/structural_census/data/` | Normalized Alibaba-derived telemetry used by the census |
| `experiments/structural_census/analysis/structural_census.csv` | Recorded 84-point structural census |
| `experiments/multibin_sweep/benchmark/multibin_sweep.csv` | Recorded group × bin mechanism results |
| `experiments/trace_analysis/` | Previously saved storage and route-cost CSVs; no replay runner for those native experiments is present in the supplied archive |

The Python census and standalone C++ test can be run from the code included here. **The complete DuckDB native optimizer rewrite, physical operator, full 503-case validation harness, and complete DBMS timing/replay infrastructure are not present in the source ZIP**, so those portions of the paper cannot be reproduced solely from this repository. No substitute native implementation has been invented or inserted.

## 🧹 Excluded from this GitHub export

Paper PDFs and manuscript source (`.tex`, `.bib`, `tex_support/`), compiled figure PDFs, paper-build shell utilities, original layout metadata/checksums referencing excluded files, and old paper-specific narrative README files were removed. Original experiment scripts, optional legacy figure-source scripts and CSV records were retained. The [`source_manifest.tsv`](docs/source_manifest.tsv) records original paths, renamed paths, and original/current checksums for every retained source/data item.

## ⚖️ Licensing and publication

See [`LICENSE_NOTICE.md`](LICENSE_NOTICE.md) for the restrictions attached to the supplied archive. In particular, the archive **does not grant an open-source redistribution license**, and upstream telemetry data may have separate terms. Confirm code/data publication rights and any double-blind review requirements before making the repository public. No license has been invented for this export.
