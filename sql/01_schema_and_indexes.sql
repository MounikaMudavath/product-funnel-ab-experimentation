CREATE SCHEMA IF NOT EXISTS product_analytics;

CREATE INDEX IF NOT EXISTS idx_prod_session_id
    ON product_analytics.funnel_events (session_id);

CREATE INDEX IF NOT EXISTS idx_prod_device_channel
    ON product_analytics.funnel_events (device, channel);

CREATE INDEX IF NOT EXISTS idx_prod_ab_version
    ON product_analytics.ab_experiment (version);
