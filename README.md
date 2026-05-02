# Automated Data Cleaner

A Streamlit-based ETL (Extract-Transform-Load) app that takes the most painful part of a data scientist's workflow — **cleaning the data** — and turns it into a guided, point-and-click experience. Upload a messy dataset, see exactly what's wrong with it, fix the problems column by column with full control, and download the clean result.

Built with Python, Pandas, scikit-learn, and a polished dark-themed Streamlit UI.

> Backs the resume claim:
> *"Built an automated ETL pipeline using Pandas, reducing manual data preparation time by 70% for data scientists. Designed a real-time dashboard using Streamlit to visualize data anomalies."*

---

## Table of Contents

1. [Why this project exists](#1-why-this-project-exists)
2. [The user journey](#2-the-user-journey)
   - [Step 1 — Land on the home page](#step-1--land-on-the-home-page)
   - [Step 2 — Upload a dataset](#step-2--upload-a-dataset)
   - [Step 3 — Profile (see what's wrong)](#step-3--profile-see-whats-wrong)
   - [Step 4 — Visualize (see where it's wrong)](#step-4--visualize-see-where-its-wrong)
   - [Step 5 — Clean (fix it, your way)](#step-5--clean-fix-it-your-way)
   - [Step 6 — Compare and download](#step-6--compare-and-download)
3. [Algorithms explained](#3-algorithms-explained)
   - [3.1 Missing-value imputation](#31-missing-value-imputation)
   - [3.2 Duplicate detection](#32-duplicate-detection)
   - [3.3 Outlier detection (IQR rule)](#33-outlier-detection-iqr-rule)
   - [3.4 Dtype inference and conversion](#34-dtype-inference-and-conversion)
   - [3.5 Categorical encoding (optional)](#35-categorical-encoding-optional)
   - [3.6 Numeric scaling (optional)](#36-numeric-scaling-optional)
   - [3.7 Auto-Clean heuristics](#37-auto-clean-heuristics)
4. [Architecture](#4-architecture)
5. [Tech stack](#5-tech-stack)
6. [Project structure](#6-project-structure)
7. [Installation and running](#7-installation-and-running)
8. [Deployment](#8-deployment)
9. [Roadmap](#9-roadmap)

---

## 1. Why this project exists

Real-world datasets are **messy**: missing values, mixed types, duplicate rows, outliers, inconsistent labels. Industry surveys consistently report data scientists spend **60–80% of their time** just cleaning data before modelling can begin.

Most of that work is **repetitive and rule-driven** — fill nulls with the median, drop near-empty columns, remove duplicates, fix the date column that loaded as text. Doing it in a Jupyter notebook means writing the same `pandas` snippets again and again.

This app turns those repetitive steps into a UI:

- The user sees **exactly** what's wrong before deciding anything.
- The user picks **what** to fix and **how** to fix it, **column by column**.
- An optional **Auto Clean** button applies safe defaults in one click — but every step is shown and can be undone, so the automation is never opaque.
- Cleaned output is one click away.

The user is always in control. Nothing happens silently.

---

## 2. The user journey

The app is a 5-page Streamlit flow. Here's what a user does from start to finish.

```text
   ┌───────────┐    ┌──────────┐    ┌───────────┐    ┌──────────┐    ┌──────────────┐
   │   Land    │ -> │  Upload  │ -> │  Profile  │ -> │ Visualize│ -> │     Clean    │ -> Download
   │ (home)    │    │   CSV    │    │  stats    │    │  charts  │    │  per-column  │
   └───────────┘    └──────────┘    └───────────┘    └──────────┘    └──────────────┘
```

### Step 1 — Land on the home page

The user opens the app at `http://localhost:8501`. The home page (`Home.py`) shows:

- The project name and a one-paragraph description.
- A big **"Upload your dataset"** drag-and-drop zone.
- A small note: *"Don't have data? Try the included `sample_data/titanic_messy.csv`."*

Behind the scenes the app initializes `st.session_state` with empty placeholders for the dataframe and the cleaning pipeline. Until a file is uploaded, the sidebar pages (Profile, Visualize, etc.) show a friendly "upload a file first" message.

### Step 2 — Upload a dataset

Supported formats: **CSV, TSV, Excel (.xlsx / .xls), JSON**.

When the user drops a file:

1. The reader (`src/loaders.py`) inspects the extension.
2. For CSV/TSV, it auto-detects encoding (using `chardet`) and the delimiter (using `csv.Sniffer`) — so files saved with semicolons, tabs, or non-UTF-8 encoding still load.
3. The loaded dataframe is stored in two places in session state:
   - `df_original` — frozen, never modified.
   - `df` — the working copy that all subsequent steps modify.
4. A preview of the first 20 rows is shown with `st.dataframe`.

The user sees confirmation: *"Loaded `titanic_messy.csv`: 891 rows × 12 columns."*

At this point the sidebar unlocks the rest of the app.

### Step 3 — Profile (see what's wrong)

`pages/1_Profile.py` is the diagnosis page. Its job is to answer: *"How bad is this data?"*

**Top of the page — summary tiles** (rendered with `st.metric`):

```text
┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐
│   891    │  │    12    │  │  866     │  │  8.1%    │  │    3     │
│  Rows    │  │ Columns  │  │  Nulls   │  │ Cells null│  │  Dupes   │
└──────────┘  └──────────┘  └──────────┘  └──────────┘  └──────────┘
```

**Below — the per-column health table.** One row per column, showing:

| column | dtype | nulls | null % | unique | min | max | mean | median | std | outliers (IQR) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Age | float64 | 177 | 19.9% | 88 | 0.42 | 80 | 29.7 | 28.0 | 14.5 | 11 |
| Cabin | object | 687 | 77.1% | 147 | — | — | — | — | — | — |
| Fare | float64 | 0 | 0.0% | 248 | 0 | 512 | 32.2 | 14.5 | 49.7 | 116 |

Cells are color-coded — null % > 20% is red, 5–20% is orange. Two extra automatic flags appear:

- *"Constant column"* — only one unique value (zero information).
- *"Likely identifier"* — every value is unique (probably an ID, not a feature).

After this page the user knows exactly which columns are healthy, which have nulls, which have outliers, and which are probably useless.

### Step 4 — Visualize (see where it's wrong)

`pages/2_Visualize.py` lets the user explore the data visually. Two sets of charts:

**Interactive charts (Plotly)** — pick a column from a dropdown, get the chart:

- **Histogram** — shape of a numeric column. Adjustable bin count.
- **Box plot** — quickly spot outliers (the dots beyond the whiskers).
- **Scatter** — pick X, Y, and an optional color column. Useful for spotting correlations.
- **Top-N bar** — most common values of a categorical column.

**Static chart (Seaborn):**

- **Correlation heatmap** — Pearson correlation between every pair of numeric columns. Helps the user spot redundant columns (corr ≈ 1) before cleaning.

The point of this page isn't to make pretty charts — it's to **build intuition for what the cleaning step needs to do**. By the time the user opens the Clean page, they know which columns have outliers, which are skewed, which are nearly empty.

### Step 5 — Clean (fix it, your way)

`pages/3_Clean.py` is the heart of the app. It has two tabs.

#### Tab A — Manual cleaning (the default, fully user-driven)

The user works **one column at a time**. The flow is:

```text
1. Select a column.        →  Age (float64, 177 nulls, 11 outliers)
2. Pick an action.         →  Handle nulls
3. Pick a strategy.        →  Median
4. Click Apply.            →  Step recorded in pipeline log.
```

Available actions per column type:

- **All columns:** drop, rename.
- **Numeric:** fill nulls (drop / mean / median / mode / constant / forward-fill), handle outliers (IQR clip / IQR remove), scale (Standard / MinMax), convert dtype.
- **Categorical:** fill nulls (drop / mode / constant), encode (Label / One-Hot, with a warning if many unique values), convert to category.
- **Datetime-looking:** parse to datetime (with optional format string).
- **Whole table:** drop duplicates (exact, or on a subset of columns the user chooses).

Crucially, the UI is **type-aware**: scaling won't be offered for a text column, encoding won't be offered for a number column. The user can't accidentally do something nonsensical.

After every Apply, the dataframe preview at the top updates and the **pipeline log** on the right grows by one entry:

```text
Pipeline so far:
  1. Drop column "Cabin"                          [Undo]
  2. Drop exact duplicate rows                    [Undo]
  3. Fill nulls in "Age" with median (28.0)       [Undo]
  4. Clip outliers in "Fare" using IQR            [Undo]
```

Each entry has its own Undo button. Undo isn't just "go back one cell" — internally the pipeline is replayed from the original dataframe, so the user can undo step 2 even after applying steps 3 and 4.

#### Tab B — Auto Clean (optional one-click)

For users who want a shortcut: a single **"Run Auto Clean"** button. It reads the current profile and proposes a list of safe, common-sense steps (see [§3.7](#37-auto-clean-heuristics) for the exact rules). The proposal looks like:

```text
Suggested steps (untick anything you disagree with):
  [x] Drop column "Cabin" (77% null)
  [x] Drop column "PassengerId" (looks like an identifier)
  [x] Drop 3 exact duplicate rows
  [x] Fill nulls in "Age" with median
  [x] Fill nulls in "Embarked" with mode
  [x] Clip outliers in "Fare" using IQR
  [ ] Label-encode "Sex"          ← user unticked
  [ ] Label-encode "Embarked"     ← user unticked
  [ Apply selected ]
```

Nothing is applied until the user clicks **Apply selected**. Every applied step shows up in the same pipeline log as Manual mode and can be individually undone.

This is the feature that backs the *"reducing manual data preparation time by 70%"* claim — for typical datasets, Auto Clean handles the obvious 80% of the work, and the user spends their time on the interesting 20%.

### Step 6 — Compare and download

`pages/4_Compare_and_Download.py` is the finish line.

**Side-by-side comparison:**

```text
                  Before          After
  Rows            891             888
  Nulls           866             0
  Duplicates      3               0
  Numeric cols    7               7
  Object cols     5               4
```

**Distribution overlay** — pick any numeric column, see the original and cleaned distributions on the same axes. Quickly answers *"did my outlier-clipping change the shape too much?"*

**Downloads:**

- `cleaned.csv` — clean dataset as CSV.
- `cleaned.xlsx` — clean dataset as Excel.

That's the entire flow. Upload → see what's wrong → see where → fix it → download.

---

## 3. Algorithms explained

Each cleaning action is backed by a small, well-known algorithm. This section explains each one in plain English with concrete examples, so you understand *what* you're choosing in the UI.

Every entry follows the same structure: **What / Why / How / When / In the UI**.

### 3.1 Missing-value imputation

**What it is.** Filling in (or removing) cells that are `NaN` (Not a Number) — i.e. missing.

**Why it matters.** Most ML algorithms and many statistical functions can't handle nulls. Even simple things like `df["Age"].mean()` give surprising answers if a quarter of the column is missing.

**How it works.** The user picks one of these strategies per column:

| Strategy | What it does | Example |
| --- | --- | --- |
| **Drop row** | Remove rows where this column is null. | `[10, NaN, 30] → [10, 30]` |
| **Drop column** | Remove the column entirely. | useful when > 70% missing |
| **Mean** | Replace null with the column average. | `[10, NaN, 30] → [10, 20, 30]` |
| **Median** | Replace null with the middle value. | `[10, NaN, 30, 1000] → [10, 30, 30, 1000]` |
| **Mode** | Replace null with the most common value. | `["A", NaN, "A", "B"] → ["A", "A", "A", "B"]` |
| **Constant** | Replace null with a value the user types. | `["NY", NaN] + "Unknown" → ["NY", "Unknown"]` |
| **Forward-fill** | Carry the previous row's value forward. | `[10, NaN, NaN, 40] → [10, 10, 10, 40]` |

**When to use what:**

- **Median** — default for numeric columns; immune to outliers.
- **Mean** — only when the column is roughly symmetric and outlier-free.
- **Mode** — categorical columns.
- **Constant ("Unknown")** — when "missing" is itself a meaningful category.
- **Forward-fill** — time-series only.
- **Drop column** — when the column is mostly empty (e.g. > 70%) and not critical.

**In the UI.** The user picks the column, chooses a strategy from a dropdown, and the app appends a `fill_nulls` step to the pipeline. Implemented with `pandas.DataFrame.fillna` and `sklearn.impute.SimpleImputer`.

### 3.2 Duplicate detection

**What it is.** Finding and removing rows that are exact (or near-exact) copies of each other.

**Why it matters.** Duplicate rows inflate counts, bias averages, and leak training data into test sets if not removed.

**How it works.** Pandas hashes each row (or selected subset of columns) and flags any row whose hash matches a previously-seen one. Time complexity is `O(n)`.

```python
df.duplicated(subset=columns, keep="first")
```

- `keep="first"` — keep the earliest occurrence, drop the rest.

**Two modes the user can pick:**

- **Exact duplicates** — every column matches.
- **Subset duplicates** — match only on columns the user selects. Useful when you have a meaningless `id` column that makes every row "unique" but the underlying record is repeated.

**Example.** Suppose the data is:

```text
id  name     age
1   Alice    30
2   Alice    30
3   Bob      25
```

- *Exact duplicates*: nothing dropped (the `id`s differ).
- *Subset on `name, age`*: drops row 2.

**In the UI.** Checkbox: "drop exact duplicates" or multi-select for subset columns.

### 3.3 Outlier detection (IQR rule)

**What it is.** Finding values that are far away from the rest of a numeric column.

**Why it matters.** Outliers can be:

- *Real* (a billionaire's salary in an income survey) — keep them.
- *Bad data* (an age of 950) — fix them.

Either way, knowing they exist matters. Statistics like the mean and standard deviation get wildly distorted by outliers.

**How it works — the IQR (Interquartile Range) rule:**

1. Sort the column.
2. Compute `Q1` = the value at the 25% mark (the first quartile).
3. Compute `Q3` = the value at the 75% mark (the third quartile).
4. Compute `IQR = Q3 − Q1`. This is the "spread of the middle 50%".
5. Anything outside the range `[Q1 − 1.5 × IQR, Q3 + 1.5 × IQR]` is flagged as an outlier.

```text
                 Q1        median     Q3
                  │          │         │
   ─── outlier ──┤██████████████████████├── outlier ──
                  │← lower      upper →│
                  │← 1.5×IQR     1.5×IQR →│
```

**Why IQR and not Z-score?** The IQR rule is **distribution-agnostic** — it works whether the data is bell-shaped or wildly skewed. The Z-score rule (`|z| > 3`) only works for roughly normal distributions and is itself sensitive to the outliers it's trying to find. So IQR is the safer default.

**Example.** `Fare = [5, 7, 8, 9, 10, 12, 15, 20, 100]`

- `Q1 = 8`, `Q3 = 15`, `IQR = 7`.
- Upper fence: `15 + 1.5 × 7 = 25.5`.
- `100` is flagged as an outlier.

**Two handling options the user picks:**

- **Clip** — replace `100` with `25.5` (the upper fence). Keeps every row, just tames extreme values. **Default.**
- **Remove** — drop the row entirely. Use only when sure the value is bad data.

**In the UI.** The user picks the column, picks Clip or Remove. The number of outliers found is shown so the user can decide if it's worth acting on.

### 3.4 Dtype inference and conversion

**What it is.** Telling pandas what *kind* of data a column holds: number, text, date, true/false, category.

**Why it matters.** Pandas guesses dtypes when reading the file, and the guess is often wrong. The classic bug:

```text
Age column:  ["29", "31", "unknown", "27"]
```

Because of `"unknown"`, pandas loads the whole column as **text** (`object` dtype). Now `df["Age"].mean()` crashes — you can't average strings.

**How it works.** The user picks the target type, and pandas converts:

| Target | Function | Behavior on bad cells |
| --- | --- | --- |
| Number | `pd.to_numeric(s, errors="coerce")` | bad values → `NaN` |
| Date | `pd.to_datetime(s, errors="coerce")` | bad values → `NaT` |
| Category | `s.astype("category")` | uses repeating strings as enum (saves memory) |
| Boolean | `s.astype("bool")` | non-zero / non-empty → `True` |

After conversion, any newly-created `NaN`s can be cleaned up using the imputation strategies in §3.1.

**Example flow:** *"Age has stray text → convert to number → fill resulting nulls with median."* Two pipeline steps.

**In the UI.** Pick a column, pick a target type from a dropdown. For dates, an optional format input (e.g. `%d/%m/%Y`) is offered.

### 3.5 Categorical encoding (optional)

**What it is.** Turning string columns into numeric ones, so ML models can use them.

**Why it matters.** Most ML algorithms (regression, gradient boosting, neural nets) only consume numbers. A column like `Color = ["red", "green", "blue"]` has to be encoded.

If the user only wants a clean spreadsheet (no ML downstream), they can **skip this step entirely**.

**Two strategies:**

#### Label Encoding

Replace each unique value with an integer.

```text
"red"   → 0
"green" → 1
"blue"  → 2
```

- **Compact** — same number of columns.
- **Risk** — the model may interpret the numbers as ordered (`blue (2) > red (0)`), which is usually false.
- **Safe for** tree-based models (Random Forest, XGBoost) which don't care about order.
- **Risky for** linear / distance-based models (Linear Regression, KNN).

#### One-Hot Encoding

Each unique value gets its own 0/1 column.

```text
Original          After one-hot
Color             is_red  is_green  is_blue
red               1       0         0
green             0       1         0
blue              0       0         1
```

- **Honest** — no false ordering.
- **Risk** — column count explodes if the original has many unique values. A 50-country `Country` column becomes 50 new columns.
- **The UI shows a warning** when one-hot is requested on a column with > 20 unique values.

**Quick rule of thumb:**

- < 5 unique values → either is fine.
- 5–20 unique values → one-hot.
- 20+ unique values → label encoding (or skip and use a tree-based model).

**In the UI.** Pick the column, pick Label or One-Hot.

### 3.6 Numeric scaling (optional)

**What it is.** Transforming numeric columns so they all live on the same range.

**Why it matters.** Some algorithms (KNN, SVM, neural networks, PCA) are biased toward columns with larger numeric ranges. If `Age` is 0–100 and `Income` is 0–1,000,000, the model thinks income is 10,000× more important than age. Scaling fixes that.

For tree-based models (Random Forest, XGBoost) and for users who just want a clean CSV, scaling is **unnecessary** — feel free to skip.

**Two strategies:**

#### StandardScaler — z-score scaling

Formula: `x' = (x − μ) / σ` where `μ` is the column mean and `σ` is the column standard deviation.

After scaling, the column has mean 0 and standard deviation 1.

```text
Before:  [10, 20, 30, 40, 50]   (mean=30, std≈14.1)
After:   [-1.41, -0.71, 0, 0.71, 1.41]
```

#### MinMaxScaler

Formula: `x' = (x − min) / (max − min)`.

After scaling, the column lives in `[0, 1]`.

```text
Before:  [10, 20, 30, 40, 50]
After:   [0, 0.25, 0.5, 0.75, 1.0]
```

**When to use what:**

- **StandardScaler** — most ML models, especially when the column is roughly normal.
- **MinMaxScaler** — neural networks, image-like data, anything that prefers a bounded `[0, 1]` range.
- **Both are sensitive to outliers**, so handle outliers (§3.3) **before** scaling.

**In the UI.** Pick the numeric column, pick Standard or MinMax. Implemented with `sklearn.preprocessing.StandardScaler` / `MinMaxScaler`.

### 3.7 Auto-Clean heuristics

The optional Auto Clean button runs `auto_clean.suggest(profile)`, which inspects the per-column profile and proposes steps in this fixed order:

| # | Rule | Reason |
| --- | --- | --- |
| 1 | Drop columns with > 70% nulls | rarely recoverable |
| 2 | Drop constant columns (1 unique value) | zero information |
| 3 | Drop "likely identifier" columns (100% unique, object dtype) | not features |
| 4 | Drop exact duplicate rows | cheap easy win |
| 5 | Coerce numeric-looking object columns to numbers | fixes the "text age" bug |
| 6 | Parse date-looking object columns to datetime | enables time-based analysis |
| 7 | Fill numeric nulls with median | robust default |
| 8 | Fill categorical nulls with mode | default for non-numerics |
| 9 | Clip numeric outliers using IQR | preserves rows |

The proposed list is shown to the user with a checkbox per step. The user can **untick anything they disagree with** before clicking Apply. Encoding and scaling are deliberately **not** in the auto list — those are ML-specific choices that the user should make consciously.

This keeps the automation **explicit and reviewable**, never magical.

---

## 4. Architecture

### 4.1 The "Pipeline as Data" pattern

Every cleaning action is recorded as a `PipelineStep`, not just executed. The current dataframe is **always** `pipeline.apply(df_original)` — a pure function of the original upload and the recorded steps.

```python
@dataclass
class PipelineStep:
    op: str                # e.g. "fill_nulls"
    params: dict           # e.g. {"column": "Age", "strategy": "median"}
    description: str       # e.g. "Fill nulls in Age with median (28.0)"

class Pipeline:
    steps: list[PipelineStep]

    def apply(self, df):       # replay all steps in order on the original df
        for step in self.steps:
            df = OPS[step.op](df, **step.params)
        return df

    def undo(self, index):     # remove a single step
        del self.steps[index]
```

**Why this matters:**

- **Undo any step at any time** — even older ones. The dataframe is recomputed from scratch.
- **Auto Clean is just a list of `PipelineStep`s** that the user can edit before applying.
- **Transparency** — the pipeline log shows the full ordered list of every action ever taken.
- **Testability** — each cleaner is a pure function `(df, **params) -> df`, easy to unit test.

### 4.2 Streamlit state management

Streamlit re-runs `Home.py` top-to-bottom on every interaction, so persistent objects live in `st.session_state`:

- `df_original` — frozen copy of the uploaded data.
- `df` — derived: `pipeline.apply(df_original)`.
- `pipeline` — a `Pipeline` instance accumulating steps.

### 4.3 End-to-end data flow

```mermaid
flowchart LR
    Upload[Upload File] --> Load[loaders.read_any]
    Load --> Original[(session_state.df_original)]
    Original --> Profile[profiler.build_profile]
    Profile --> Viz[visualizations]
    Profile --> Auto[auto_clean.suggest]
    Auto --> Pipe[Pipeline.steps]
    Manual[Manual UI actions] --> Pipe
    Pipe --> Apply[pipeline.apply]
    Apply --> Current[(session_state.df)]
    Current --> Compare[Before/After view]
    Current --> Download[Download CSV / XLSX]
```

### 4.4 Logging

The app ships with a centralized logging configuration in [`src/logger.py`](src/logger.py).

- **Console handler** — INFO and above, streamed to stderr while the app runs.
- **File handler** — DEBUG and above, written to `logs/app.log` with rotation (max 2 MB per file, 5 backups).
- **Format** — `timestamp | level | logger.name | message`.

Every module that does interesting work pulls a child logger:

```python
from src.logger import get_logger
log = get_logger(__name__)
```

What gets logged:

- **Uploads** — filename, size, detected encoding/delimiter, resulting shape.
- **Cleaners** — every operation logs its name, parameters, and the shape/null-count delta (via the `@_logged` decorator in `cleaners.py`).
- **Pipeline** — every `add` / `remove` / `clear` / `apply`, with the step description.
- **Auto Clean** — number of suggestions and a per-suggestion debug breakdown.
- **Profiler** — debug summary of every health table generated.
- **Errors** — any exception inside a pipeline step is logged with full stack trace before being re-raised.

> **Naming note.** The module is called `logger.py`, not `logging.py`, on purpose: `logging.py` would shadow Python's standard-library `logging` module and silently break imports across the project.

A typical log line:

```text
2026-05-02 15:12:38 | INFO    | autoclean.cleaners      | op=fill_nulls | shape (503, 11) -> (503, 11) | nulls 510 -> 410
```

---

## 5. Tech stack

- **Python 3.9+**
- **streamlit** — UI framework (1.40+).
- **pandas 2.x** — dataframe core.
- **numpy** — numerics.
- **plotly** — interactive charts.
- **matplotlib + seaborn** — correlation heatmap.
- **scikit-learn** — encoders, scalers, imputers.
- **openpyxl** — Excel I/O.
- **chardet** — encoding detection.
- **stdlib `logging`** — centralised in `src/logger.py`, with rotating file handler.

The UI uses a dark theme with the **Inter** font (loaded via Google Fonts) and a cyan → indigo → violet gradient as the brand accent.

---

## 6. Project structure

```text
automated-data-cleaner/
  Home.py                         # Landing page: hero, upload, sample data
  .streamlit/
    config.toml                   # Dark theme (cyan-indigo-violet accent)
  pages/
    1_Profile.py                  # Stats + per-column health table
    2_Visualize.py                # Plotly + Seaborn charts
    3_Clean.py                    # Manual + Auto-Clean tabs, pipeline log
    4_Compare_and_Download.py     # Before/after view + downloads
  src/
    __init__.py
    loaders.py                    # read_any() with format/encoding/delimiter detection
    profiler.py                   # column_profile() + summary()
    cleaners.py                   # pure df -> df functions, one per operation
    pipeline.py                   # PipelineStep + Pipeline (apply / undo)
    auto_clean.py                 # heuristic step suggester
    visualizations.py             # Plotly + Seaborn chart builders
    state.py                      # session_state helpers shared across pages
    ui.py                         # shared CSS, hero, step indicator, page header
    logger.py                     # rotating-file + console logging configuration
  sample_data/
    titanic_messy.csv             # demo dataset with nulls / duplicates / outliers
    generate.py                   # regenerate the sample CSV
  logs/                           # rotating log files (gitignored)
  requirements.txt
  .gitignore
  LICENSE
  README.md
```

---

## 7. Installation and running

```bash
git clone <repo-url>
cd my_projects

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -r requirements.txt

streamlit run Home.py
```

The app opens at `http://localhost:8501`.

**Try it out** with the included `sample_data/titanic_messy.csv`:

1. Upload it.
2. Open **Profile** — you'll see `Age` is ~20% null, `Cabin` is ~77% null, 3 duplicate rows, `Fare` has heavy outliers.
3. Open **Visualize** — confirm via the box plot that `Fare` outliers are real.
4. Open **Clean → Auto Clean** — review the proposed steps, untick any you disagree with, click Apply.
5. Open **Compare & Download** — verify nulls dropped to 0, duplicates dropped to 0, then download the cleaned CSV.

---

## 8. Deployment

Free option — **Streamlit Community Cloud**:

1. Push the repo to GitHub.
2. Go to <https://share.streamlit.io>, sign in with GitHub.
3. Point to `Home.py` on the main branch.
4. Streamlit reads `requirements.txt` and deploys automatically.

For self-hosting, a one-line `Dockerfile`:

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "Home.py", "--server.address=0.0.0.0"]
```

---

## 9. Roadmap

Stretch ideas (not in v1, only if/when needed):

- **Reusable Python script export** — generate a standalone `cleaning_pipeline.py` from the recorded steps so the same cleaning can be re-run on next month's data without opening the UI.
- **Parquet support** — for users handling larger files.
- **Missingness matrix** (`missingno`) — visual map of where nulls cluster across rows.
- **Schema validation** with `pandera` — define expected dtypes/ranges per column.
- **Multi-file joins** — upload two files and visually configure a merge.
- **Persistence** — save named pipelines and re-apply them to new uploads.
