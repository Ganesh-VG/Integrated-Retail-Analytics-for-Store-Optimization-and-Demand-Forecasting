# Integrated Retail Analytics: guided project

Start with **[notebooks/Retail_Analytics_Guided.ipynb](notebooks/Retail_Analytics_Guided.ipynb)**. It is the single learning and presentation path. Read each explanation, run its code, and discuss its result before moving to the next section.

The notebook is arranged as small numbered steps, with clickable chapter links at the beginning. Each code cell has at most 15 lines, with an explanation of its purpose and guidance on inspecting the result. A short Python/pandas glossary introduces common commands. Each section ends with a “Pause and explain” prompt. The one-week and thirteen-week forecast walkthroughs show preparation, training, prediction, selection, and scoring separately.

The project follows [Project Description.md](Project%20Description.md) and [Evaluation Criteria of Project.md](Evaluation%20Criteria%20of%20Project.md). It analyzes the supplied sample CSV files. The original notebook remains available as reference.

## Project layout

```text
.
├── README.md
├── requirements.txt
├── Project Description.md
├── Evaluation Criteria of Project.md
├── Integrated Retail Analytics for Store Optimization.ipynb  # original work
├── data/                                                    # original CSV inputs
├── notebooks/
│   └── Retail_Analytics_Guided.ipynb                         # start here
├── docs/
│   ├── PROJECT_ROADMAP.md                                   # order and scope
│   ├── EVALUATION_CHECKLIST.md                              # requirements → evidence
│   ├── DATA_DICTIONARY.md                                   # fields and assumptions
│   └── EXPLANATION_GUIDE.md                                 # explain the methods
├── reports/
│   └── Project_Report.md                                   # generated findings
├── outputs/
│   ├── tables/                                              # metrics and evidence
│   ├── figures/                                             # report charts
│   └── models/                                              # fitted artifacts
└── scripts/
    ├── run_notebook.py                                      # optional full run
    ├── verify_project.py                                    # evidence checks
    ├── write_report.py                                      # format saved results
    └── build_guided_notebook.py                             # notebook maintenance
```

## Run the project

Python **3.12** is the verified environment. A project environment has been prepared at `.venv/`, using the analysis packages already installed for Python 3.12 on this machine.

In **VS Code**:

1. Open this project folder and the guided notebook.
2. Click **Select Kernel** in the notebook's top-right corner.
3. Choose **Python Environments**, then **.venv (Python 3.12)**. It may appear as **Retail Analytics (.venv, Python 3.12)**. Its path ends in `.venv\Scripts\python.exe`.
4. Restart the kernel and select **Run All**. The first code cell now prints the active interpreter and checks all analysis packages before importing them.

VS Code remembers a notebook's selected kernel separately from its terminal interpreter. The workspace default points to `.venv`; an already-open notebook may still need the one-time selection above.

To check the environment and load the raw data without retraining models, run from the project root:

```powershell
.venv\Scripts\python.exe scripts/run_notebook.py --check-setup
```

To run the full project:

```powershell
.venv\Scripts\python.exe scripts/run_notebook.py
```

After the run, `py -3.12 scripts/verify_project.py` checks the saved results against the raw data, recomputes forecast errors, checks forecast dates, and verifies that the original inputs are unchanged. This check is for this supplied sample dataset.

The optional runner uses the project `.venv` when it is present, including when launched using `py -3.12 scripts/run_notebook.py`.

For a new environment:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m ipykernel install --sys-prefix --name retail-analytics --display-name "Retail Analytics (.venv, Python 3.12)"
.venv\Scripts\python.exe scripts/run_notebook.py
```

The full run writes notebook outputs, the report, evidence tables, charts, and fitted model artifacts. It may take several minutes. Rerunning replaces those generated files. For interactive editing, open the notebook using VS Code's Jupyter extension or your existing Jupyter installation.

## What this project covers

1. Data understanding, validated joins, missing values, and feature engineering.
2. Trends, seasonality, holidays, and store/department anomalies.
3. Store segmentation with measured quality and segment trends.
4. Department association rules with an explicit market basket limitation.
5. One-week and 13-week forecasting with validation and test periods, plus a simple 52-week seasonal planning projection and historical check.
6. External-factor comparisons and predictive sensitivity.
7. Future forecasts, segment strategies, inventory review priorities, and a report.

Read [the roadmap](docs/PROJECT_ROADMAP.md), [the evaluation checklist](docs/EVALUATION_CHECKLIST.md), and [the explanation guide](docs/EXPLANATION_GUIDE.md) alongside the notebook. The generated [report](reports/Project_Report.md) contains the actual measured findings.

The project uses store segments because customer IDs are absent. Department co-surges are possible association signals, rather than actual customer shopping baskets. Monetary sales are a proxy for demand; unit orders and financial benefits require additional data. Annual planning repeats seasonal sales patterns and has only one historical 52-week check; multi-year accuracy is not established.

`scripts/build_guided_notebook.py` is a maintenance helper, not a second analysis entry point. Regenerating the notebook clears its displayed results; run the notebook again afterward. Edit the helper if maintaining generated notebook source, or edit the notebook directly and avoid regenerating it.

`scripts/write_report.py` reads saved analysis results and formats the final report. The notebook keeps all data preparation, association calculations, modeling, evaluation, and strategy decisions visible. Steps that only save files or format the report are marked as supporting steps.
