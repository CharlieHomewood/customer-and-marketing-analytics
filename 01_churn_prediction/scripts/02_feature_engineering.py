
import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

from customer_and_marketing_analytics.churn_prediction.database import create_dummy_columns


load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

categorical_columns = [
    "club_member_status",
    "fashion_news_frequency",
]

with engine.begin() as conn:

    dummy_sql, dummy_params = create_dummy_columns(
        conn,
        categorical_columns
    )

    conn.execute(
        text("DROP TABLE IF EXISTS churn_model_dataset")
    )

    conn.execute(
        text(f"""
            CREATE TABLE churn_model_dataset AS

            WITH snapshots AS (
                SELECT
                    (d - INTERVAL '1 day')::date AS cutoff_date,

                    CASE
                        WHEN d < DATE '2020-01-01'
                            THEN 'train'

                        WHEN d < DATE '2020-02-01'
                            THEN 'validation'

                        ELSE 'test'
                    END AS dataset_split,

                    c.customer_id

                FROM generate_series(
                    DATE '2019-10-01',
                    DATE '2020-03-01',
                    INTERVAL '1 month'
                ) AS g(d)

                CROSS JOIN customers c

                WHERE
                    (d - INTERVAL '1 day')::date
                        + INTERVAL '180 days'
                    <= DATE '2020-09-22'
            ),

            purchase_features AS (
                SELECT
                    s.customer_id,
                    s.cutoff_date,
                    s.dataset_split,

                    COALESCE(
                        SUM(a.items_purchased), 0
                    ) AS items_last_12_months,

                    COALESCE(
                        SUM(a.items_purchased) FILTER (
                            WHERE a.transaction_date >
                                s.cutoff_date - INTERVAL '30 days'
                        ), 0
                    ) AS items_last_30_days,

                    COUNT(a.customer_id) FILTER (
                        WHERE a.transaction_date >
                            s.cutoff_date - INTERVAL '90 days'
                    ) AS purchase_days_last_90_days,

                    COUNT(a.customer_id)
                        AS purchase_days_last_12_months,

                    COALESCE(
                        SUM(a.daily_spend), 0
                    ) AS spend_last_12_months,

                    COALESCE(
                        SUM(a.distinct_articles), 0
                    ) AS article_day_count

                FROM snapshots s

                LEFT JOIN customer_daily_activity a
                    ON a.customer_id = s.customer_id
                    AND a.transaction_date >
                        s.cutoff_date - INTERVAL '12 months'
                    AND a.transaction_date <= s.cutoff_date

                GROUP BY
                    s.customer_id,
                    s.cutoff_date,
                    s.dataset_split
            ),

            purchase_recency AS (
                SELECT
                    s.customer_id,
                    s.cutoff_date,

                    COALESCE(
                        s.cutoff_date - MAX(a.transaction_date),
                        9999
                    ) AS days_since_last_purchase,

                    CASE
                        WHEN MAX(a.transaction_date) IS NULL THEN 1
                        ELSE 0
                    END AS never_purchased

                FROM snapshots s

                LEFT JOIN customer_daily_activity a
                    ON a.customer_id = s.customer_id
                    AND a.transaction_date <= s.cutoff_date

                GROUP BY
                    s.customer_id,
                    s.cutoff_date
            ),

            future_activity AS (
                SELECT
                    s.customer_id,
                    s.cutoff_date,

                    COUNT(a.customer_id) AS future_purchase_days

                FROM snapshots s

                LEFT JOIN customer_daily_activity a
                    ON a.customer_id = s.customer_id
                    AND a.transaction_date > s.cutoff_date
                    AND a.transaction_date <=
                        s.cutoff_date + INTERVAL '180 days'

                GROUP BY
                    s.customer_id,
                    s.cutoff_date
            )

            SELECT
                f.customer_id,
                f.cutoff_date,
                f.dataset_split,

                c.age,

                {dummy_sql},

                f.items_last_12_months,
                f.items_last_30_days,
                f.purchase_days_last_90_days,
                f.purchase_days_last_12_months,
                f.spend_last_12_months,

                r.days_since_last_purchase,
                r.never_purchased,

                f.article_day_count,

                CASE
                    WHEN fa.future_purchase_days = 0 THEN 1
                    ELSE 0
                END AS churned

            FROM purchase_features f

            JOIN purchase_recency r
                ON r.customer_id = f.customer_id
                AND r.cutoff_date = f.cutoff_date

            JOIN future_activity fa
                ON fa.customer_id = f.customer_id
                AND fa.cutoff_date = f.cutoff_date

            JOIN customers c
                ON c.customer_id = f.customer_id;
        """),
        dummy_params
    )

    conn.execute(
        text("""
            CREATE INDEX idx_churn_dataset_split
            ON churn_model_dataset (dataset_split)
        """)
    )

    conn.execute(
        text("ANALYZE churn_model_dataset")
    )