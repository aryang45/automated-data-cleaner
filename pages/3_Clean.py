"""Clean page: manual per-column cleaning + optional one-click Auto Clean."""

import numpy as np
import streamlit as st

from src import state, ui
from src.auto_clean import suggest

ui.setup("Clean")

if not state.require_data():
    st.stop()

ui.page_header(
    "Clean",
    "Pick a column, pick a strategy, click Apply. Or use Auto Clean and review the proposed steps.",
)
ui.step_indicator(active=4)


def _is_numeric(s):
    return np.issubdtype(s.dtype, np.number)


def _add(op, params, description):
    st.session_state.pipeline.add(op, params, description)
    st.toast(f"Applied: {description}", icon=":material/check_circle:")
    st.rerun()


tab_manual, tab_auto = st.tabs(["Manual (column by column)", "Auto Clean (optional)"])

with tab_manual:
    df = state.current_df()
    with st.container(border=True):
        st.markdown("**Current dataframe** - first 10 rows")
        st.dataframe(df.head(10), use_container_width=True)
        st.caption(f"{df.shape[0]:,} rows x {df.shape[1]} columns")

    with st.container(border=True):
        op_choice = st.selectbox(
            "What do you want to do?",
            [
                "Fill nulls in a column",
                "Drop a column",
                "Rename a column",
                "Drop duplicate rows",
                "Convert column dtype",
                "Handle outliers",
                "Encode a categorical column",
                "Scale a numeric column",
            ],
        )

        if op_choice == "Fill nulls in a column":
            cols_with_nulls = [c for c in df.columns if df[c].isna().any()]
            if not cols_with_nulls:
                st.success("No nulls in this dataset - nothing to fill.")
            else:
                col = st.selectbox("Column", cols_with_nulls)
                s = df[col]
                n_null = int(s.isna().sum())
                st.caption(f"`{col}` has {n_null} nulls ({100 * n_null / len(s):.1f}%).")
                if _is_numeric(s):
                    strategy = st.selectbox(
                        "Strategy",
                        ["median", "mean", "mode", "constant", "ffill", "drop_row", "drop_column"],
                    )
                else:
                    strategy = st.selectbox(
                        "Strategy",
                        ["mode", "constant", "ffill", "drop_row", "drop_column"],
                    )
                constant = None
                if strategy == "constant":
                    constant = st.text_input("Value to use", value="Unknown")
                if st.button("Apply", type="primary", key="fill_apply"):
                    desc = f"Fill nulls in '{col}' - strategy: {strategy}"
                    if strategy == "constant":
                        desc += f" ('{constant}')"
                    _add(
                        "fill_nulls",
                        {"column": col, "strategy": strategy, "constant": constant},
                        desc,
                    )

        elif op_choice == "Drop a column":
            cols = st.multiselect("Columns to drop", df.columns.tolist())
            if st.button("Apply", type="primary", key="drop_apply") and cols:
                _add("drop_columns", {"columns": cols}, f"Drop columns: {', '.join(cols)}")

        elif op_choice == "Rename a column":
            old = st.selectbox("Column", df.columns.tolist())
            new = st.text_input("New name", value=old)
            if st.button("Apply", type="primary", key="rename_apply") and new and new != old:
                _add("rename_column", {"old": old, "new": new}, f"Rename '{old}' -> '{new}'")

        elif op_choice == "Drop duplicate rows":
            n_dupes = int(df.duplicated().sum())
            st.caption(f"{n_dupes} exact duplicate rows.")
            subset_all = st.checkbox("Match on all columns (exact duplicates)", value=True)
            subset = (
                None if subset_all else st.multiselect("Match on subset", df.columns.tolist())
            )
            if st.button("Apply", type="primary", key="dup_apply"):
                desc = (
                    "Drop exact duplicate rows"
                    if subset_all
                    else f"Drop duplicates on subset: {', '.join(subset or [])}"
                )
                _add("drop_duplicates", {"subset": subset}, desc)

        elif op_choice == "Convert column dtype":
            col = st.selectbox("Column", df.columns.tolist())
            target = st.selectbox(
                "Target type", ["numeric", "datetime", "category", "bool", "string"]
            )
            date_format = None
            if target == "datetime":
                date_format = st.text_input("Date format (optional, e.g. %d/%m/%Y)") or None
            if st.button("Apply", type="primary", key="dtype_apply"):
                _add(
                    "convert_dtype",
                    {"column": col, "target": target, "date_format": date_format},
                    f"Convert '{col}' to {target}",
                )

        elif op_choice == "Handle outliers":
            num_cols = [c for c in df.columns if _is_numeric(df[c])]
            if not num_cols:
                st.info("No numeric columns.")
            else:
                col = st.selectbox("Numeric column", num_cols)
                s = df[col].dropna()
                if len(s) >= 4:
                    q1, q3 = s.quantile(0.25), s.quantile(0.75)
                    iqr = q3 - q1
                    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
                    n_out = int(((s < lower) | (s > upper)).sum())
                    st.caption(
                        f"`{col}`: {n_out} outliers detected. Bounds: [{lower:.3f}, {upper:.3f}]."
                    )
                method = st.selectbox("Method", ["iqr_clip", "iqr_remove"])
                if st.button("Apply", type="primary", key="out_apply"):
                    _add(
                        "handle_outliers",
                        {"column": col, "method": method},
                        f"Outliers in '{col}': {method}",
                    )

        elif op_choice == "Encode a categorical column":
            cat_cols = [c for c in df.columns if not _is_numeric(df[c])]
            if not cat_cols:
                st.info("No categorical columns.")
            else:
                col = st.selectbox("Column", cat_cols)
                n_unique = int(df[col].nunique(dropna=True))
                st.caption(f"`{col}` has {n_unique} unique values.")
                method = st.selectbox("Method", ["label", "onehot"])
                if method == "onehot" and n_unique > 20:
                    st.warning(
                        f"One-hot will add {n_unique} new columns. "
                        "Consider Label encoding instead."
                    )
                if st.button("Apply", type="primary", key="enc_apply"):
                    _add(
                        "encode_categorical",
                        {"column": col, "method": method},
                        f"Encode '{col}' ({method})",
                    )

        elif op_choice == "Scale a numeric column":
            num_cols = [c for c in df.columns if _is_numeric(df[c])]
            if not num_cols:
                st.info("No numeric columns.")
            else:
                col = st.selectbox("Column", num_cols)
                method = st.selectbox("Method", ["standard", "minmax"])
                if st.button("Apply", type="primary", key="scale_apply"):
                    _add(
                        "scale_numeric",
                        {"column": col, "method": method},
                        f"Scale '{col}' ({method})",
                    )

with tab_auto:
    df = state.current_df()
    st.markdown(
        "Auto Clean inspects your data and proposes safe defaults. "
        "Review the list, untick anything you disagree with, and apply. "
        "Encoding and scaling are deliberately left to you."
    )
    if st.button("Generate suggestions", type="primary", key="auto_gen"):
        st.session_state.auto_suggestions = suggest(df)

    suggestions = st.session_state.get("auto_suggestions")
    if suggestions is not None:
        if not suggestions:
            st.success("Auto Clean has nothing to suggest - your data already looks clean.")
        else:
            st.markdown("##### Suggested steps")
            with st.container(border=True):
                chosen = []
                for i, sug in enumerate(suggestions):
                    checked = st.checkbox(sug["description"], value=True, key=f"sug_{i}")
                    if checked:
                        chosen.append(sug)
            if st.button("Apply selected", type="primary", disabled=not chosen):
                for sug in chosen:
                    st.session_state.pipeline.add(
                        sug["op"], sug["params"], sug["description"]
                    )
                del st.session_state.auto_suggestions
                st.toast(f"Applied {len(chosen)} steps", icon=":material/check_circle:")
                st.rerun()

st.divider()

st.markdown("##### Pipeline so far")
steps = st.session_state.pipeline.steps
with st.container(border=True):
    if not steps:
        st.caption("No steps applied yet.")
    else:
        for i, step in enumerate(steps):
            c1, c2 = st.columns([8, 1])
            c1.markdown(f"**{i + 1}.** {step.description}")
            if c2.button("Undo", key=f"undo_{i}"):
                st.session_state.pipeline.remove(i)
                st.rerun()
        if st.button("Clear all steps"):
            st.session_state.pipeline.clear()
            st.rerun()
