from __future__ import annotations

import base64
import io
from functools import lru_cache
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "StudentsPerformance.csv"

CORE_SUBJECTS = {
    "math_score": "Math",
    "reading_score": "Reading",
    "writing_score": "Writing",
}

SUBJECTS = {
    "average_score": "Overall",
    **CORE_SUBJECTS,
}

FACTOR_LABELS = {
    "lunch": "Lunch Type",
    "test_preparation_course": "Test Preparation",
    "parental_level_of_education": "Parental Education",
    "gender": "Gender",
}

VALUE_LABELS = {
    "free/reduced": "Free/Reduced Lunch",
    "standard": "Standard Lunch",
    "completed": "Did Test Prep",
    "none": "No Test Prep",
    "female": "Girls",
    "male": "Boys",
    "some college": "Parent: Some College",
    "some high school": "Parent: Some High School",
    "high school": "Parent: High School",
    "associate's degree": "Parent: Associate's Degree",
    "bachelor's degree": "Parent: Bachelor's Degree",
    "master's degree": "Parent: Master's Degree",
}

FACTOR_LABELS_SIMPLE = {
    "lunch": "Lunch Program",
    "test_preparation_course": "Test Preparation",
    "parental_level_of_education": "Parent's Education Level",
    "gender": "Gender",
}

PAIR_PLOT_PALETTE = {
    "completed": "#1d6f5f",
    "none": "#d97b4f",
}

BOX_PLOT_PALETTE = ["#16324f", "#1d6f5f", "#d97b4f", "#c7a267", "#89a6b5", "#8b4f5f"]


def prettify_value(value: str) -> str:
    return VALUE_LABELS.get(value, str(value).title())


def load_dataset() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"{DATA_PATH} does not exist.")

    df = pd.read_csv(DATA_PATH)
    df = df.rename(
        columns={
            "race/ethnicity": "race_ethnicity",
            "parental level of education": "parental_level_of_education",
            "test preparation course": "test_preparation_course",
            "math score": "math_score",
            "reading score": "reading_score",
            "writing score": "writing_score",
        }
    )
    df["average_score"] = df[list(CORE_SUBJECTS)].mean(axis=1)
    return df


def eta_squared(df: pd.DataFrame, factor: str, target: str) -> float:
    overall_mean = df[target].mean()
    ss_between = sum(len(group) * (group[target].mean() - overall_mean) ** 2 for _, group in df.groupby(factor))
    ss_total = ((df[target] - overall_mean) ** 2).sum()
    return float(ss_between / ss_total) if ss_total else 0.0


def cohen_d(sample_a: pd.Series, sample_b: pd.Series) -> float:
    n_a = len(sample_a)
    n_b = len(sample_b)
    if n_a < 2 or n_b < 2:
        return 0.0

    var_a = sample_a.var(ddof=1)
    var_b = sample_b.var(ddof=1)
    pooled = (((n_a - 1) * var_a) + ((n_b - 1) * var_b)) / (n_a + n_b - 2)
    if pooled <= 0:
        return 0.0
    return float((sample_a.mean() - sample_b.mean()) / pooled**0.5)


def effect_size_label(effect: float) -> str:
    absolute = abs(effect)
    if absolute >= 0.8:
        return "Large"
    if absolute >= 0.5:
        return "Medium"
    if absolute >= 0.2:
        return "Small"
    return "Minimal"


def format_p_value(value: float) -> str:
    if value < 0.001:
        return "< 0.001"
    return f"{value:.3f}"


def format_score(value: float) -> str:
    return f"{value:.1f}"


def fig_to_base64(fig: plt.Figure) -> str:
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=180, bbox_inches="tight", facecolor=fig.get_facecolor())
    buffer.seek(0)
    encoded = base64.b64encode(buffer.read()).decode("utf-8")
    plt.close(fig)
    return encoded


def build_summary_cards(df: pd.DataFrame, factor_impacts: list[dict[str, Any]]) -> list[dict[str, str]]:
    subject_means = df[list(CORE_SUBJECTS)].mean().sort_values(ascending=False)
    strongest_factor = factor_impacts[0]
    prep_gap = next(item for item in factor_impacts if item["key"] == "test_preparation_course")

    return [
        {
            "label": "Student Records",
            "value": f"{len(df):,}",
            "note": "Complete scorecards across math, reading, and writing.",
        },
        {
            "label": "Class Average",
            "value": f"{format_score(df['average_score'].mean())} / 100",
            "note": f"{subject_means.index[0].replace('_score', '').title()} posts the highest mean at {format_score(subject_means.iloc[0])}.",
        },
        {
            "label": "Strongest Factor",
            "value": strongest_factor["label"],
            "note": f"Explains {strongest_factor['variance_explained']}% of the variance in overall performance.",
        },
        {
            "label": "Prep Advantage",
            "value": f"+{prep_gap['gap']} pts",
            "note": "Students who complete the prep course score higher across every subject.",
        },
    ]


def build_subject_summary(df: pd.DataFrame) -> list[dict[str, str]]:
    summary = []
    for key, label in CORE_SUBJECTS.items():
        series = df[key]
        summary.append(
            {
                "label": label,
                "mean": format_score(series.mean()),
                "median": format_score(series.median()),
                "std_dev": format_score(series.std()),
                "minimum": f"{int(series.min())}",
                "maximum": f"{int(series.max())}",
            }
        )
    return summary


def build_correlations(df: pd.DataFrame) -> list[dict[str, str]]:
    corr = df[list(CORE_SUBJECTS)].corr()
    pairs = [
        ("Math to Reading", corr.loc["math_score", "reading_score"]),
        ("Math to Writing", corr.loc["math_score", "writing_score"]),
        ("Reading to Writing", corr.loc["reading_score", "writing_score"]),
    ]
    return [{"label": label, "value": f"{value:.2f}"} for label, value in pairs]


def build_factor_impacts(df: pd.DataFrame) -> list[dict[str, Any]]:
    factors = []
    for factor, label in FACTOR_LABELS.items():
        grouped_scores = df.groupby(factor)["average_score"].agg(["mean", "count"]).sort_values("mean", ascending=False)
        top_group = grouped_scores.index[0]
        bottom_group = grouped_scores.index[-1]
        gap = grouped_scores.iloc[0]["mean"] - grouped_scores.iloc[-1]["mean"]
        variance = eta_squared(df, factor, "average_score") * 100
        groups = []
        best_mean = grouped_scores.iloc[0]["mean"]

        for name, row in grouped_scores.iterrows():
            groups.append(
                {
                    "name": prettify_value(name),
                    "mean": format_score(row["mean"]),
                    "count": int(row["count"]),
                    "share_of_best": round((row["mean"] / best_mean) * 100, 1) if best_mean else 0,
                }
            )

        narrative = (
            f"{prettify_value(top_group)} students average {format_score(grouped_scores.iloc[0]['mean'])}, "
            f"while {prettify_value(bottom_group)} students average {format_score(grouped_scores.iloc[-1]['mean'])}."
        )

        factors.append(
            {
                "key": factor,
                "label": label,
                "variance_explained": f"{variance:.1f}",
                "variance_value": variance,
                "gap": format_score(gap),
                "gap_value": float(gap),
                "top_group": prettify_value(top_group),
                "bottom_group": prettify_value(bottom_group),
                "narrative": narrative,
                "groups": groups,
            }
        )

    factors.sort(key=lambda item: item["variance_value"], reverse=True)
    max_variance = factors[0]["variance_value"] if factors else 1
    for item in factors:
        item["impact_index"] = round((item["variance_value"] / max_variance) * 100, 1) if max_variance else 0
    return factors


def build_subject_views(df: pd.DataFrame) -> dict[str, dict[str, str]]:
    completed = df[df["test_preparation_course"] == "completed"]
    none = df[df["test_preparation_course"] == "none"]
    views: dict[str, dict[str, str]] = {}

    for subject_key, subject_label in SUBJECTS.items():
        mean_score = df[subject_key].mean()

        factor_snapshots = []
        for factor_key, factor_label in FACTOR_LABELS.items():
            grouped = df.groupby(factor_key)[subject_key].mean().sort_values(ascending=False)
            factor_snapshots.append(
                {
                    "label": factor_label,
                    "variance": eta_squared(df, factor_key, subject_key) * 100,
                    "gap": grouped.iloc[0] - grouped.iloc[-1],
                    "top_group": prettify_value(grouped.index[0]),
                    "bottom_group": prettify_value(grouped.index[-1]),
                }
            )

        strongest_factor = max(factor_snapshots, key=lambda item: item["variance"])
        widest_gap = max(factor_snapshots, key=lambda item: item["gap"])
        prep_uplift = completed[subject_key].mean() - none[subject_key].mean()

        gender_means = df.groupby("gender")[subject_key].mean().sort_values(ascending=False)
        gender_leader = prettify_value(gender_means.index[0])
        gender_gap = gender_means.iloc[0] - gender_means.iloc[-1]

        views[subject_key] = {
            "label": subject_label,
            "average": format_score(mean_score),
            "average_note": f"Dataset mean for {subject_label.lower()} performance.",
            "strongest_factor": strongest_factor["label"],
            "strongest_factor_note": (
                f"{strongest_factor['top_group']} leads {strongest_factor['bottom_group']} by "
                f"{strongest_factor['gap']:.1f} points."
            ),
            "widest_gap": f"{widest_gap['gap']:.1f} pts",
            "widest_gap_note": (
                f"{widest_gap['label']} creates the widest spread, from {widest_gap['top_group']} to "
                f"{widest_gap['bottom_group']}."
            ),
            "prep_lift": f"+{prep_uplift:.1f} pts",
            "prep_lift_note": "Difference between students who completed the prep course and those who did not.",
            "gender_pattern": f"{gender_leader} lead by {gender_gap:.1f} pts",
            "gender_pattern_note": f"{subject_label} is the subject where the current gender split looks like this.",
        }

    return views


def build_factor_subject_breakdown(df: pd.DataFrame) -> dict[str, dict[str, Any]]:
    breakdown: dict[str, dict[str, Any]] = {}

    for factor_key, factor_label in FACTOR_LABELS.items():
        factor_values: dict[str, Any] = {}

        for subject_key, subject_label in SUBJECTS.items():
            grouped = df.groupby(factor_key)[subject_key].agg(["mean", "count"]).sort_values("mean", ascending=False)
            best_mean = grouped["mean"].iloc[0] if not grouped.empty else 0
            groups = []

            for name, row in grouped.iterrows():
                groups.append(
                    {
                        "name": prettify_value(name),
                        "value": format_score(row["mean"]),
                        "count": int(row["count"]),
                        "share_of_best": round((row["mean"] / best_mean) * 100, 1) if best_mean else 0,
                    }
                )

            factor_values[subject_key] = {
                "label": subject_label,
                "groups": groups,
                "top_group": prettify_value(grouped.index[0]) if not grouped.empty else "",
                "bottom_group": prettify_value(grouped.index[-1]) if not grouped.empty else "",
                "top_mean": format_score(grouped["mean"].iloc[0]) if not grouped.empty else "0.0",
                "bottom_mean": format_score(grouped["mean"].iloc[-1]) if not grouped.empty else "0.0",
                "gap": format_score(grouped["mean"].iloc[0] - grouped["mean"].iloc[-1]) if not grouped.empty else "0.0",
                "variance": f"{eta_squared(df, factor_key, subject_key) * 100:.1f}",
            }

        breakdown[factor_key] = factor_values

    return breakdown


def build_hypothesis_tests(df: pd.DataFrame) -> list[dict[str, str]]:
    completed = df[df["test_preparation_course"] == "completed"]
    none = df[df["test_preparation_course"] == "none"]
    tests = []

    for subject_key, subject_label in SUBJECTS.items():
        sample_a = completed[subject_key]
        sample_b = none[subject_key]
        t_result = stats.ttest_ind(sample_a, sample_b, equal_var=False)
        effect = cohen_d(sample_a, sample_b)
        tests.append(
            {
                "subject": subject_label,
                "completed_mean": format_score(sample_a.mean()),
                "none_mean": format_score(sample_b.mean()),
                "lift": f"+{sample_a.mean() - sample_b.mean():.1f}",
                "cohen_d": f"{effect:.2f}",
                "effect_label": effect_size_label(effect),
                "p_value": format_p_value(float(t_result.pvalue)),
                "verdict": "Significant" if t_result.pvalue < 0.05 else "Not Significant",
            }
        )

    return tests


def build_takeaways(df: pd.DataFrame, factor_impacts: list[dict[str, Any]]) -> list[str]:
    prep = next(item for item in factor_impacts if item["key"] == "test_preparation_course")
    lunch = next(item for item in factor_impacts if item["key"] == "lunch")
    parental = next(item for item in factor_impacts if item["key"] == "parental_level_of_education")

    gender_scores = df.groupby("gender")[list(CORE_SUBJECTS)].mean()
    male_math_edge = gender_scores.loc["male", "math_score"] - gender_scores.loc["female", "math_score"]
    female_reading_edge = gender_scores.loc["female", "reading_score"] - gender_scores.loc["male", "reading_score"]
    female_writing_edge = gender_scores.loc["female", "writing_score"] - gender_scores.loc["male", "writing_score"]

    return [
        f"📌 <b>Lunch Program Impact:</b> Students with standard lunch score {lunch['gap']} points higher on average than students with free/reduced lunch. This is one of the biggest factors affecting performance.",
        f"📌 <b>Test Prep Works!</b> Students who did test prep scored {prep['gap']} points higher, on average, compared to students who didn't. This shows test prep really helps!",
        f"📌 <b>Parent's Education Matters:</b> Students whose parents have more education tend to score higher. The difference between the highest and lowest group is about {parental['gap']} points.",
        (
            f"📌 <b>Gender & Subject Differences:</b> In math, boys average {male_math_edge:.1f} points higher. In reading and writing, girls score about {female_reading_edge:.1f} and {female_writing_edge:.1f} points higher."
        ),
    ]


def build_simple_insight(df: pd.DataFrame, factor_key: str, subject_key: str, group_name: str) -> dict[str, str]:
    """Build a simple, teacher-friendly insight for a selected group."""
    subject_label = SUBJECTS.get(subject_key, subject_key)
    factor_label = FACTOR_LABELS.get(factor_key, factor_key)
    
    factor_data = df[df[factor_key].apply(lambda x: prettify_value(x) == group_name)]
    if factor_data.empty:
        return {"headline": "No data", "description": "Please select a valid group."}
    
    group_mean = factor_data[subject_key].mean()
    overall_mean = df[subject_key].mean()
    difference = group_mean - overall_mean
    group_count = len(factor_data)
    
    # Simple explanations
    if difference > 5:
        comparison = f"This group scored <b>{difference:.1f} points higher</b> than the overall average. Great performance!"
    elif difference > 0:
        comparison = f"This group scored about <b>{difference:.1f} points higher</b> than the overall average."
    elif difference > -5:
        comparison = f"This group scored about <b>{abs(difference):.1f} points lower</b> than the overall average."
    else:
        comparison = f"This group scored <b>{abs(difference):.1f} points lower</b> than the overall average. They may need more support."
    
    return {
        "headline": f"{group_name} - {subject_label} Performance",
        "description": f"<b>Average Score:</b> {group_mean:.1f} / 100<br><b>Overall Average:</b> {overall_mean:.1f} / 100<br><b>Comparison:</b> {comparison}<br><b>Number of Students:</b> {group_count}",
    }


def build_dataset_info(df: pd.DataFrame) -> dict[str, str]:
    return {
        "students": f"{len(df):,}",
        "missing_values": f"{int(df.isna().sum().sum())}",
        "subjects": f"{len(CORE_SUBJECTS)} core exams",
        "file_name": DATA_PATH.name,
    }


def render_pair_plot(df: pd.DataFrame) -> str:
    sns.set_theme(style="whitegrid", context="notebook")
    chart_df = df.rename(
        columns={
            "math_score": "Math",
            "reading_score": "Reading",
            "writing_score": "Writing",
            "test_preparation_course": "Test Prep",
        }
    )[["Math", "Reading", "Writing", "Test Prep"]]

    pair_grid = sns.pairplot(
        chart_df,
        vars=["Math", "Reading", "Writing"],
        hue="Test Prep",
        diag_kind="hist",
        palette={"completed": "#1d6f5f", "none": "#d97b4f"},
        corner=False,
        plot_kws={"alpha": 0.58, "s": 32, "edgecolor": "none"},
        diag_kws={"bins": 18, "alpha": 0.7},
    )
    pair_grid.fig.set_size_inches(8.6, 8.1)
    pair_grid.fig.patch.set_facecolor("#fffaf1")
    pair_grid.fig.suptitle("How Scores Connect: Students With vs Without Test Prep", fontsize=12, fontweight="bold", y=1.02)
    if pair_grid._legend is not None:
        pair_grid._legend.set_title("Test Prep")
        legend_labels = ["Did Test Prep", "No Test Prep"]
        for text, label in zip(pair_grid._legend.get_texts(), legend_labels):
            text.set_text(label)
    return fig_to_base64(pair_grid.fig)


def render_box_plot_panel(df: pd.DataFrame) -> str:
    sns.set_theme(style="whitegrid", context="notebook")
    fig, axes = plt.subplots(2, 2, figsize=(14, 10.5), constrained_layout=True)
    fig.patch.set_facecolor("#fffaf1")

    for axis, (factor_key, label) in zip(axes.flat, FACTOR_LABELS.items()):
        grouped = df.groupby(factor_key)["average_score"].mean().sort_values(ascending=False)
        sns.boxplot(
            data=df,
            x=factor_key,
            y="average_score",
            hue=factor_key,
            order=grouped.index,
            ax=axis,
            palette=BOX_PLOT_PALETTE[: len(grouped.index)],
            dodge=False,
            legend=False,
            linewidth=1.2,
            fliersize=2,
        )
        axis.set_title(label, fontsize=13, fontweight="bold", color="#16324f")
        axis.set_xlabel("")
        axis.set_ylabel("Average Score")
        axis.tick_params(axis="x", rotation=18)
        axis.set_facecolor("#fffef8")
        axis.set_xticks(axis.get_xticks(), [prettify_value(str(item)) for item in grouped.index])

    fig.suptitle("Score Distribution by Different Student Groups", fontsize=14, fontweight="bold", color="#16324f")
    return fig_to_base64(fig)


@lru_cache(maxsize=1)
def build_report_card() -> dict[str, Any]:
    df = load_dataset()
    factor_impacts = build_factor_impacts(df)

    return {
        "dataset": build_dataset_info(df),
        "summary_cards": build_summary_cards(df, factor_impacts),
        "subject_summary": build_subject_summary(df),
        "correlations": build_correlations(df),
        "factor_impacts": factor_impacts,
        "subject_views": build_subject_views(df),
        "factor_subject_breakdown": build_factor_subject_breakdown(df),
        "initial_subject_key": "average_score",
        "hypothesis_tests": build_hypothesis_tests(df),
        "takeaways": build_takeaways(df, factor_impacts),
        "charts": {
            "pairplot": render_pair_plot(df),
            "boxplot": render_box_plot_panel(df),
        },
        "df": df,
    }
