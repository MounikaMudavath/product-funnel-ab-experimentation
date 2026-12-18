import os
import pandas as pd
from extract_and_prepare import load_or_generate_funnel_events, load_or_generate_ab_data
from load_and_analyze import get_postgres_engine, load_product_data_to_postgres, compute_ab_statistical_tests

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    sql_dir = os.path.join(base_dir, "sql")
    out_dir = os.path.join(base_dir, "output")
    os.makedirs(out_dir, exist_ok=True)

    print("1. Loading Part A (Funnel Events) & Part B (A/B Experiment Data)...")
    events_df = load_or_generate_funnel_events(data_dir)
    ab_df = load_or_generate_ab_data(data_dir)

    print("2. Loading PostgreSQL [product_analytics] Schema & Views...")
    engine = get_postgres_engine()
    load_product_data_to_postgres(engine, events_df, ab_df, sql_dir)

    funnel_df = pd.read_sql("SELECT * FROM product_analytics.vw_funnel_conversion ORDER BY view_sessions DESC;", engine)
    ab_view_df = pd.read_sql("SELECT * FROM product_analytics.vw_ab_experiment_summary ORDER BY version;", engine)
    stat_res = compute_ab_statistical_tests(ab_df)

    funnel_df.to_csv(os.path.join(out_dir, "funnel_conversion_summary.csv"), index=False)
    ab_view_df.to_csv(os.path.join(out_dir, "ab_retention_summary.csv"), index=False)
    pd.DataFrame([stat_res]).to_csv(os.path.join(out_dir, "ab_statistical_tests.csv"), index=False)

    print(f"\n3. Analysis Complete | Events: {len(events_df):,} | A/B Users: {len(ab_df):,}")
    print("\n   Funnel Conversion by Device & Channel:")
    print(funnel_df.to_string(index=False))
    print("\n   A/B Statistical Test Summary:")
    print(pd.DataFrame([stat_res]).to_string(index=False))
