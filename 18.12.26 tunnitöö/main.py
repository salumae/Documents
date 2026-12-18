from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parent
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
ELERING_NPS_URL = "https://dashboard.elering.ee/api/nps/price"

LATITUDE = 59.437
LONGITUDE = 24.7536
TIMEZONE = "Europe/Tallinn"
DAYS_BACK = 7


def fetch_open_meteo(days_back: int = DAYS_BACK) -> pd.DataFrame:
    """Pärib Open-Meteo API-st tunnipõhise temperatuuri ja tuulekiiruse."""
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "hourly": "temperature_2m,wind_speed_10m",
        "wind_speed_unit": "ms",
        "timezone": TIMEZONE,
        "past_days": days_back,
        "forecast_days": 1,
    }
    response = requests.get(OPEN_METEO_URL, params=params, timeout=30)
    response.raise_for_status()
    payload = response.json()

    hourly = payload.get("hourly")
    if not isinstance(hourly, dict) or "time" not in hourly:
        raise ValueError("Open-Meteo vastuses puuduvad oodatud 'hourly' andmed.")

    df = pd.DataFrame(
        {
            "timestamp_raw": hourly.get("time", []),
            "temperature_c": pd.to_numeric(hourly.get("temperature_2m"), errors="coerce"),
            "wind_speed_ms": pd.to_numeric(hourly.get("wind_speed_10m"), errors="coerce"),
        }
    )
    dt = pd.to_datetime(df["timestamp_raw"], errors="coerce")
    df["timestamp_utc"] = dt.dt.tz_localize(
        TIMEZONE, ambiguous="NaT", nonexistent="shift_forward"
    ).dt.tz_convert("UTC").dt.floor("h")
    df["timestamp_local"] = df["timestamp_utc"].dt.tz_convert(TIMEZONE).dt.strftime("%Y-%m-%d %H:%M")
    return df[["timestamp_utc", "timestamp_local", "temperature_c", "wind_speed_ms"]]


def _extract_elering_records(payload: Any) -> list[dict[str, Any]]:
    """Eraldab Elering API vastusest hinna-kirjed sõltumata täpsest pesastusest."""
    if isinstance(payload, dict):
        data = payload.get("data")
        if isinstance(data, dict):
            for key in ("ee", "EE"):
                if isinstance(data.get(key), list):
                    return data[key]
        if isinstance(data, list):
            return data
    raise ValueError("Elering API vastuses ei leitud Eesti ('ee') hinnakirjeid.")


def fetch_elering_prices(days_back: int = DAYS_BACK) -> pd.DataFrame:
    """Pärib Elering API-st elektri börsihinna (EUR/MWh)."""
    now_utc = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    start_utc = now_utc - timedelta(days=days_back)
    end_utc = now_utc + timedelta(days=1)

    params = {
        "start": start_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "end": end_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    response = requests.get(ELERING_NPS_URL, params=params, timeout=30)
    response.raise_for_status()
    payload = response.json()

    records = _extract_elering_records(payload)
    rows: list[dict[str, Any]] = []
    for item in records:
        if not isinstance(item, dict):
            continue
        ts = item.get("timestamp")
        price = item.get("price")
        if ts is None:
            continue
        dt_utc = pd.to_datetime(ts, unit="s", utc=True, errors="coerce")
        if pd.isna(dt_utc):
            dt_utc = pd.to_datetime(ts, utc=True, errors="coerce")
        rows.append(
            {
                "timestamp_utc": dt_utc.floor("h"),
                "price_eur_mwh": pd.to_numeric(price, errors="coerce"),
            }
        )

    df = pd.DataFrame(rows)
    if df.empty:
        raise ValueError("Elering API-st ei saadud ühtegi kehtivat hinnakirjet.")
    return df.dropna(subset=["timestamp_utc"]).drop_duplicates(subset=["timestamp_utc"])


def combine_datasets(weather_df: pd.DataFrame, price_df: pd.DataFrame) -> pd.DataFrame:
    """Ühendab ilma- ja elektrihinnad ajatempli alusel ning puhastab vigased read."""
    merged = pd.merge(weather_df, price_df, on="timestamp_utc", how="inner")
    merged = merged.dropna(subset=["temperature_c", "wind_speed_ms", "price_eur_mwh"]).copy()
    merged = merged.sort_values("timestamp_utc").reset_index(drop=True)

    merged["hour"] = merged["timestamp_utc"].dt.tz_convert(TIMEZONE).dt.hour
    merged["wind_category"] = merged["wind_speed_ms"].apply(
        lambda w: "Tugev tuul (>= 6 m/s)" if w >= 6.0 else "Nõrk tuul (< 6 m/s)"
    )
    return merged


def analyze_data(df: pd.DataFrame) -> dict[str, Any]:
    """Teeb nõutud sisulised analüüsioperatsioonid (sh mõlemat API-t kaasavad)."""
    if df.empty:
        raise ValueError("Kombineeritud andmestik on tühi; analüüsi ei saa teha.")

    # 1. Kombineeritud analüüs: keskmine elektrihind tugeva ja nõrga tuulega
    wind_summary = df.groupby("wind_category", observed=False)["price_eur_mwh"].agg(
        count="count",
        mean_price="mean",
    )

    # 2. Kombineeritud analüüs: korrelatsioon temperatuuri ja tuulekiirusega
    corr_temp_price = float(df["temperature_c"].corr(df["price_eur_mwh"]))
    corr_wind_price = float(df["wind_speed_ms"].corr(df["price_eur_mwh"]))

    # 3. Elektrihinna äärmused ja protsentuaalne muutus perioodi algusest lõpuni
    min_price = float(df["price_eur_mwh"].min())
    max_price = float(df["price_eur_mwh"].max())
    first_price = float(df["price_eur_mwh"].iloc[0])
    last_price = float(df["price_eur_mwh"].iloc[-1])
    pct_change = ((last_price - first_price) / abs(first_price) * 100.0) if first_price != 0 else 0.0

    # 4. Kõige kallimad tunnid (keskmine hind kellaaja järgi)
    top_hours = (
        df.groupby("hour")["price_eur_mwh"]
        .mean()
        .sort_values(ascending=False)
        .head(3)
    )

    return {
        "rows": len(df),
        "wind_summary": wind_summary,
        "corr_temp_price": corr_temp_price,
        "corr_wind_price": corr_wind_price,
        "min_price": min_price,
        "max_price": max_price,
        "pct_change": pct_change,
        "top_hours": top_hours,
    }


def create_diagrams(df: pd.DataFrame) -> None:
    """Loob nõutud kaks diagrammi: diagram1.png ja diagram2.png."""
    x_dt = pd.to_datetime(df["timestamp_local"])

    # Diagram 1: Elektrihinna ja temperatuuri muutumine ajas
    fig, ax1 = plt.subplots(figsize=(11, 5))
    ax1.plot(x_dt, df["price_eur_mwh"], color="#1f77b4", linewidth=1.8, label="Elektrihind (€/MWh)")
    ax1.set_xlabel("Aeg (Europe/Tallinn)")
    ax1.set_ylabel("Elektrihind (€/MWh)", color="#1f77b4")
    ax1.tick_params(axis="y", labelcolor="#1f77b4")
    ax1.grid(True, linestyle="--", alpha=0.4)

    ax2 = ax1.twinx()
    ax2.plot(x_dt, df["temperature_c"], color="#d62728", linewidth=1.5, linestyle="-.", label="Temperatuur (°C)")
    ax2.set_ylabel("Temperatuur (°C)", color="#d62728")
    ax2.tick_params(axis="y", labelcolor="#d62728")

    plt.title("Elektri börsihinna ja temperatuuri muutumine Eestis")
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(BASE_DIR / "diagram1.png", dpi=150)
    plt.close(fig)

    # Diagram 2: Tuulekiiruse ja elektrihinna hajuvusdiagramm
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.scatter(
        df["wind_speed_ms"],
        df["price_eur_mwh"],
        alpha=0.65,
        color="#2ca02c",
        edgecolors="none",
    )
    ax.set_title("Tuulekiiruse ja elektri börsihinna seos (Eesti)")
    ax.set_xlabel("Tuulekiirus (m/s)")
    ax.set_ylabel("Elektrihind (€/MWh)")
    ax.grid(True, linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(BASE_DIR / "diagram2.png", dpi=150)
    plt.close(fig)


def main() -> None:
    try:
        weather_df = fetch_open_meteo()
        price_df = fetch_elering_prices()
    except requests.RequestException as exc:
        print(f"Võrgu- või API-päring ebaõnnestus: {exc}")
        raise SystemExit(1) from exc
    except ValueError as exc:
        print(f"API vastuse töötlemine ebaõnnestus: {exc}")
        raise SystemExit(1) from exc

    combined_df = combine_datasets(weather_df, price_df)
    output_csv = BASE_DIR / "data.csv"
    combined_df.to_csv(output_csv, index=False)

    results = analyze_data(combined_df)
    create_diagrams(combined_df)

    print(f"Salvestatud {results['rows']} rida faili: {output_csv.name}")
    print(f"Elektrihind: min={results['min_price']:.2f} €/MWh, max={results['max_price']:.2f} €/MWh")
    print(f"Hinna muutus perioodi algusest lõpuni: {results['pct_change']:.2f}%")
    print(f"Korrelatsioon (temperatuur vs hind): {results['corr_temp_price']:.3f}")
    print(f"Korrelatsioon (tuulekiirus vs hind): {results['corr_wind_price']:.3f}")
    print("\nKeskmine elektrihind tuule kategooria järgi:")
    print(results["wind_summary"].to_string())
    print("\nKõige kallimad kellaajad (keskmine €/MWh):")
    for hour, avg_price in results["top_hours"].items():
        print(f"  {int(hour):02d}:00 -> {avg_price:.2f} €/MWh")


if __name__ == "__main__":
    main()
