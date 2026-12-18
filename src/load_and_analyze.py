import os
from math import erf, sqrt
import numpy as np
import pandas as pd
from urllib.parse import quote_plus
from sqlalchemy import create_engine, text

def get_postgres_engine():
    user = os.getenv("PG_USER", "postgres")
    password = quote_plus(os.getenv("PG_PASSWORD", "YOUR_PASSWORD"))
    host = os.getenv("PG_HOST", "localhost")
    port = os.getenv("PG_PORT", "5432")
    db = os.getenv("PG_DB", "analytics_portfolio")
    return create_engine(f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}")

def load_product_data_to_postgres(engine, events_df: pd.DataFrame, ab_df: pd.DataFrame, sql_dir: str):
    with engine.begin() as conn:
        conn.execute(text("CREATE SCHEMA IF NOT EXISTS product_analytics;"))
        conn.execute(text("DROP VIEW IF EXISTS product_analytics.vw_funnel_conversion CASCADE;"))
        conn.execute(text("DROP VIEW IF EXISTS product_analytics.vw_ab_experiment_summary CASCADE;"))

    events_df.to_sql("funnel_events", engine, schema="product_analytics", if_exists="replace", index=False)
    ab_df.to_sql("ab_experiment", engine, schema="product_analytics", if_exists="replace", index=False)

    with open(os.path.join(sql_dir, "01_schema_and_indexes.sql"), "r", encoding="utf-8") as f:
        ddl_sql = f.read()
    with open(os.path.join(sql_dir, "02_funnel_and_ab_views.sql"), "r", encoding="utf-8") as f:
        views_sql = f.read()

    with engine.begin() as conn:
        conn.execute(text(ddl_sql))
        conn.execute(text(views_sql))

def compute_ab_statistical_tests(ab_df: pd.DataFrame, seed: int = 42) -> dict:
    """Computes Sample Ratio Mismatch Chi-square, Two-Proportion Z-test, and Bootstrap 95% CI."""
    def norm_cdf(z):
        return 0.5 * (1.0 + erf(z / sqrt(2.0)))

    g30 = ab_df[ab_df["version"] == "gate_30"]
    g40 = ab_df[ab_df["version"] == "gate_40"]
    n1, n2 = len(g30), len(g40)

    expected = (n1 + n2) / 2.0
    srm_chi2 = ((n1 - expected) ** 2) / expected + ((n2 - expected) ** 2) / expected

    r1_30, r1_40 = g30["retention_1"].mean(), g40["retention_1"].mean()
    r7_30, r7_40 = g30["retention_7"].mean(), g40["retention_7"].mean()

    x1, x2 = int(g30["retention_7"].sum()), int(g40["retention_7"].sum())
    p_pool = (x1 + x2) / (n1 + n2)
    se = sqrt(p_pool * (1 - p_pool) * (1 / n1 + 1 / n2))
    z_stat = (r7_30 - r7_40) / se
    p_val = 2 * (1 - norm_cdf(abs(z_stat)))

    rng = np.random.default_rng(seed)
    v30 = g30["retention_7"].to_numpy(dtype=float)
    v40 = g40["retention_7"].to_numpy(dtype=float)
    boot_diffs = [
        rng.choice(v30, size=n1, replace=True).mean() - rng.choice(v40, size=n2, replace=True).mean()
        for _ in range(1000)
    ]
    ci_low, ci_high = np.percentile(boot_diffs, [2.5, 97.5])

    return {
        "total_users": n1 + n2,
        "gate_30_users": n1,
        "gate_40_users": n2,
        "srm_chi2": round(srm_chi2, 3),
        "r1_gate_30_pct": round(r1_30 * 100, 2),
        "r1_gate_40_pct": round(r1_40 * 100, 2),
        "r7_gate_30_pct": round(r7_30 * 100, 2),
        "r7_gate_40_pct": round(r7_40 * 100, 2),
        "r7_lift_pp": round((r7_30 - r7_40) * 100, 2),
        "z_stat": round(z_stat, 3),
        "p_value": round(p_val, 5),
        "ci_95_low_pp": round(ci_low * 100, 2),
        "ci_95_high_pp": round(ci_high * 100, 2),
    }
