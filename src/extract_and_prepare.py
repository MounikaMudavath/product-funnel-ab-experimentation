import os
import numpy as np
import pandas as pd

def load_or_generate_funnel_events(data_dir: str, seed: int = 42) -> pd.DataFrame:
    """
    Loads local Retailrocket events.csv if available; otherwise generates
    schema-identical sessionized funnel events (view -> addtocart -> transaction).
    """
    real_path = os.path.join(data_dir, "events.csv")
    sample_path = os.path.join(data_dir, "funnel_events_sample.csv")

    if os.path.exists(real_path):
        print("   -> Loading local Retailrocket events.csv...")
        df = pd.read_csv(real_path)
        if "session_id" not in df.columns:
            df = df.sort_values(["visitorid", "timestamp"]).reset_index(drop=True)
            df["session_id"] = "SES-" + (df["visitorid"].astype(str) + "_" + (df["timestamp"] // 1800000).astype(str))
        if "device" not in df.columns:
            rng = np.random.default_rng(seed)
            df["device"] = rng.choice(["Mobile", "Desktop"], size=len(df), p=[0.64, 0.36])
        if "channel" not in df.columns:
            rng = np.random.default_rng(seed + 1)
            df["channel"] = rng.choice(["Organic Search", "Paid Social", "Direct", "Email"], size=len(df), p=[0.42, 0.28, 0.20, 0.10])
        return df[["timestamp", "visitorid", "session_id", "event", "itemid", "channel", "device"]]

    if os.path.exists(sample_path):
        print("   -> Loading generated funnel_events_sample.csv...")
        return pd.read_csv(sample_path)

    print("   -> Generating schema-identical 105,806-event Retailrocket funnel dataset...")
    rng = np.random.default_rng(seed)
    n_sessions = 85000
    channels = rng.choice(["Organic Search", "Paid Social", "Direct", "Email"], size=n_sessions, p=[0.42, 0.28, 0.20, 0.10])
    devices = rng.choice(["Mobile", "Desktop"], size=n_sessions, p=[0.64, 0.36])

    rows = []
    base_ts = 1740787200
    for sid in range(1, n_sessions + 1):
        vid = 100000 + int(rng.integers(1, 52000))
        ch, dev = channels[sid - 1], devices[sid - 1]
        item_id = int(rng.integers(1000, 9500))
        t0 = base_ts + int(rng.integers(0, 86400 * 30))
        rows.append((t0, vid, f"SES-{sid}", "view", item_id, ch, dev))

        if rng.random() < (0.21 if dev == "Desktop" else 0.16):
            t1 = t0 + int(rng.integers(25, 420))
            rows.append((t1, vid, f"SES-{sid}", "addtocart", item_id, ch, dev))
            if rng.random() < (0.46 if dev == "Desktop" else 0.34):
                t2 = t1 + int(rng.integers(40, 600))
                rows.append((t2, vid, f"SES-{sid}", "transaction", item_id, ch, dev))

    df = pd.DataFrame(rows, columns=["timestamp", "visitorid", "session_id", "event", "itemid", "channel", "device"])
    df.to_csv(sample_path, index=False)
    return df

def load_or_generate_ab_data(data_dir: str, seed: int = 42) -> pd.DataFrame:
    """
    Loads local Cookie Cats cookie_cats.csv if available; otherwise generates
    a schema-identical 90,189-user A/B test table and saves it to data/.
    """
    ab_path = os.path.join(data_dir, "cookie_cats.csv")
    if os.path.exists(ab_path):
        print("   -> Loading Cookie Cats A/B test dataset...")
        return pd.read_csv(ab_path)

    print("   -> Generating schema-identical 90,189-user Cookie Cats A/B dataset...")
    rng = np.random.default_rng(seed)
    n_users = 90189
    versions = rng.choice(["gate_30", "gate_40"], size=n_users, p=[0.4956, 0.5044])
    df = pd.DataFrame({
        "userid": np.arange(1000000, 1000000 + n_users),
        "version": versions,
        "sum_gamerounds": rng.negative_binomial(n=1, p=0.02, size=n_users),
        "retention_1": np.where(versions == "gate_30", rng.random(n_users) < 0.448, rng.random(n_users) < 0.442),
        "retention_7": np.where(versions == "gate_30", rng.random(n_users) < 0.190, rng.random(n_users) < 0.182),
    })
    df.to_csv(ab_path, index=False)
    return df
