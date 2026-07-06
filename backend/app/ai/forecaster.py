import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Any
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.models import Complaint, Forecast, Zone, Category

try:
    from prophet import Prophet
    HAS_PROPHET = True
except ImportError:
    HAS_PROPHET = False


def generate_forecasts(db: Session, forecast_days: int = 14) -> List[Dict[str, Any]]:
    """Generate 14-day volume predictions per category and zone using Prophet (with moving average fallback).
    Saves predictions to Postgres forecasts table.
    """
    now = datetime.utcnow()
    # Delete old predictions to keep table clean
    db.execute(text("DELETE FROM forecasts WHERE forecast_date >= :now;"), {"now": now.strftime("%Y-%m-%d")})
    db.commit()

    # Query historical daily counts per category and zone
    sql = """
        SELECT 
            category, 
            zone_id, 
            DATE(created_at) as c_date, 
            COUNT(*) as daily_count
        FROM complaints
        WHERE created_at >= :start_date AND zone_id IS NOT NULL AND category IS NOT NULL
        GROUP BY category, zone_id, DATE(created_at)
        ORDER BY c_date ASC;
    """
    start_date = now - timedelta(days=90)
    result = db.execute(text(sql), {"start_date": start_date})
    rows = result.fetchall()

    # Organize into series dataframe dicts
    series_map: Dict[tuple, List[dict]] = {}
    for r in rows:
        key = (r[0], r[1])
        series_map.setdefault(key, []).append({"ds": r[2], "y": r[3]})

    generated_forecasts = []
    zones = {z.zone_id: z.name for z in db.query(Zone).all()}

    for (cat, z_id), data_points in series_map.items():
        df = pd.DataFrame(data_points)
        df["ds"] = pd.to_datetime(df["ds"])
        
        predictions = []
        model_name = "prophet-v1"

        if HAS_PROPHET and len(df) >= 7:
            try:
                m = Prophet(daily_seasonality=False, weekly_seasonality=True, yearly_seasonality=False)
                m.fit(df)
                future = m.make_future_dataframe(periods=forecast_days, freq="D")
                forecast_df = m.predict(future)
                
                # Get only the future periods
                future_preds = forecast_df.tail(forecast_days)
                for _, f_row in future_preds.iterrows():
                    pred_val = max(0.0, float(f_row["yhat"]))
                    predictions.append((f_row["ds"].to_pydatetime(), pred_val))
            except Exception as e:
                print(f"Notice: Prophet fit failed for {cat} in Zone {z_id} ({e}). Using moving average.")
                model_name = "moving-avg-v1"

        if not predictions:
            # Fallback moving average
            model_name = "moving-avg-v1"
            avg_val = df["y"].mean() if len(df) > 0 else 1.0
            last_date = df["ds"].max() if len(df) > 0 else now
            for i in range(1, forecast_days + 1):
                f_date = last_date + timedelta(days=i)
                # Add slight wave/jitter for realistic visualization
                jitter = (i % 3 - 1) * 0.3 * avg_val
                pred_val = max(0.0, float(avg_val + jitter))
                predictions.append((f_date.to_pydatetime(), pred_val))

        # Save predictions to DB
        for f_date, pred_val in predictions:
            fc_obj = Forecast(
                category=cat,
                zone_id=z_id,
                forecast_date=f_date,
                predicted_count=round(pred_val, 2),
                actual_count=None,
                model_version=model_name,
                created_at=now
            )
            db.add(fc_obj)
            generated_forecasts.append({
                "category": cat,
                "zone_id": z_id,
                "zone_name": zones.get(z_id, f"Zone {z_id}"),
                "forecast_date": f_date.strftime("%Y-%m-%d"),
                "predicted_count": round(pred_val, 2),
                "model_version": model_name
            })

    db.commit()
    return generated_forecasts
