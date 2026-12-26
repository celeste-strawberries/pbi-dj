"""Crée demo.sqlite3 avec des données FICTIVES pour essayer l'application."""
import random, sqlite3
from pathlib import Path

path = Path(__file__).with_name("demo.sqlite3")
path.unlink(missing_ok=True)
db = sqlite3.connect(path)
R = random.randint
def table(name, cols, rows):
    db.execute(f"CREATE TABLE {name} ({cols})")
    db.executemany(f"INSERT INTO {name} VALUES ({','.join('?' * len(rows[0]))})", rows)

months = [(y, m) for y in range(2020, 2025) for m in range(1, 13)]
table("Dim_Date", "date_key,year,month", [(i, y, m) for i, (y, m) in enumerate(months)])
table("Dim_Time", "time_key,date_key,hour", [(d * 24 + h, d, h) for d in range(60) for h in range(24)])
table("Dim_Severity", "severity_key,severity_code", [(1, "1"), (2, "2"), (3, "3")])
table("Dim_Location", "location_key,police_force,urban_or_rural_area", [(i, random.choice([1,4,6,10,13,20,43,62,99]), R(1, 2)) for i in range(80)])
table("Dim_Conditions", "conditions_key,light_conditions", [(i, i) for i in (1, 4, 5, 6, 7)])
table("Dim_Vehicle", "vehicle_key,vehicle_type", [(i, i) for i in (1, 3, 5, 9, 11, 19)])
table("Dim_Driver", "driver_key", [(1,)])
col, cas, veh = [], [], []
for _ in range(8000):
    sev = random.choices([1, 2, 3], [2, 20, 78])[0]
    t, loc = R(0, 1439), R(0, 79)
    ksi = 1 if sev == 2 else 0
    col.append((t, loc, sev, 1, int(random.random() < .69)))
    cas.append((t, loc, sev, random.choice([1, 4, 5, 6, 7]), 1, ksi))
    veh.append((t, sev, random.choice([1, 3, 5, 9, 9, 9, 11, 19]), 1, R(17, 85)))
table("Fact_Collision", "time_key,location_key,severity_key,collision_count,police_attended", col)
table("Fact_Casualty", "time_key,location_key,severity_key,conditions_key,casualty_count,casualty_adjusted_severity_serious", cas)
table("Fact_Vehicle", "time_key,severity_key,vehicle_key,driver_key,age_of_driver", veh)
db.commit()
print("Base de démo créée :", path.name)
