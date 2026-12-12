"""Simulated visit log for Almaty vehicle service centres (spetsCON), Dec 2025 - Feb 2026.
Real anchors are listed in data_note.pdf. All other values are assumptions.
Usage: python generate_data.py   ->  data_raw.csv  (seed fixed, same file every run)
"""
import numpy as np
import pandas as pd

SEED = 2026
REFORM = pd.Timestamp("2026-01-05")        # free choice of plate numbers starts (first working day)
OFFICES = {"SC-A": 17, "SC-B": 12, "SC-C": 10, "SC-D": 9}   # usual open desks (assumed)

# assumed probability that the plate is handed over during the visit
P_ISSUE = {"yes": 0.86, "no": 0.48}
P_SMS = 0.62                               # assumed share of chosen-plate visitors who got an SMS


def one_day(day, rng):
    after = day >= REFORM
    surge = 0.0
    if after:
        surge = max(0.25, 1.0 - (day - REFORM).days / 75)   # rush fades slowly (assumed)
    visits = int(rng.poisson((24 if day.dayofweek < 5 else 14) * (1 + 1.3 * surge)))
    rows = []
    for _ in range(visits):
        office = str(rng.choice(list(OFFICES), p=[.40, .25, .20, .15]))
        last_hour = 13 if day.dayofweek == 5 else 18
        hour = int(rng.integers(9, last_hour))
        desks = int(np.clip(OFFICES[office] + rng.integers(-3, 3), 4, 35))
        p_chosen = 0.45 * surge + 0.05 if after else 0.0
        other = rng.choice(["standard_plate", "re_registration"], p=[.45, .55])
        service = "chosen_plate" if rng.random() < p_chosen else str(other)
        queue = int(rng.poisson((14 + 55 * surge) * (1.25 if hour <= 11 else 1.0) * OFFICES[office] / 12))
        wait = max(3.0, queue * 60 / (desks * 6.5) * rng.lognormal(0, 0.28) + rng.normal(8, 3))
        sms = "not_applicable"
        issued = "yes" if rng.random() < 0.92 else "no"
        if service == "chosen_plate":
            sms = "yes" if rng.random() < P_SMS else "no"
            issued = "yes" if rng.random() < P_ISSUE[sms] else "no"
        express = "yes" if service == "chosen_plate" and rng.random() < 0.22 else "no"
        previous = int(rng.poisson(1.1 if sms == "no" else 0.3))
        rows.append([day.strftime("%Y-%m-%d"), hour, office, day.day_name(), service, sms,
                     express, previous, queue, desks, round(float(wait), 1), issued])
    return rows


def add_mess(df, rng):
    """Typical errors added on purpose so that cleaning is a real step."""
    df = df.astype(object)
    pick = lambda n: rng.choice(df.index, size=n, replace=False)
    for i in pick(260):
        df.at[i, "visit_date"] = pd.Timestamp(df.at[i, "visit_date"]).strftime("%d/%m/%Y")
    for i in pick(190):
        df.at[i, "office"] = str(df.at[i, "office"]).replace("SC-", "спецЦОН ")
    for i in pick(130):
        df.at[i, "sms_received"] = {"yes": "Да", "no": "Нет"}.get(df.at[i, "sms_received"], df.at[i, "sms_received"])
    for i in pick(95):
        df.at[i, "wait_min"] = f"{df.at[i, 'wait_min']} мин"
    for i in pick(45):
        df.at[i, "wait_min"] = None
    for i in pick(18):
        df.at[i, "desks_open"] = 99
    for i in pick(22):
        df.at[i, "queue_ahead"] = -abs(int(df.at[i, "queue_ahead"]))
    dup = df.loc[pick(55)]
    return pd.concat([df, dup]).sample(frac=1, random_state=SEED).reset_index(drop=True)


def main():
    rng = np.random.default_rng(SEED)
    rows = []
    for day in pd.date_range("2025-12-01", "2026-02-28"):
        if day.dayofweek == 6 or day.strftime("%m-%d") in ("12-16", "01-01", "01-02", "01-07"):
            continue                       # Sundays and holidays
        rows += one_day(day, rng)
    cols = ["visit_date", "arrival_hour", "office", "weekday", "service", "sms_received",
            "express_fee_paid", "previous_visits", "queue_ahead", "desks_open", "wait_min", "plate_issued"]
    df = pd.DataFrame(rows, columns=cols)
    df.insert(0, "ticket_id", [f"T{n:05d}" for n in range(1, len(df) + 1)])
    add_mess(df, rng).to_csv("data_raw.csv", index=False)


if __name__ == "__main__":
    main()
