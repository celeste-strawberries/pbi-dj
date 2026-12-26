"""Requêtes sur l'entrepôt DW_RoadSafety (SQL compatible SQL Server et SQLite)."""
from django.db import connection

FATAL = "LTRIM(RTRIM(s.severity_code))='1'"
CAS_KSI = f"SUM(CASE WHEN {FATAL} THEN f.casualty_count ELSE f.casualty_adjusted_severity_serious END)"
RATE = f"100.0*{CAS_KSI}/NULLIF(SUM(f.casualty_count),0)"
VEH_RATE = "100.0*SUM(CASE WHEN LTRIM(RTRIM(s.severity_code)) IN ('1','2') THEN 1 ELSE 0 END)/COUNT(*)"
ATT = "100.0*SUM(CASE WHEN f.police_attended=1 THEN f.collision_count ELSE 0 END)/NULLIF(SUM(f.collision_count),0)"

FORCES = dict(zip(
    [1,3,4,5,6,7,10,11,12,13,14,16,17,20,21,22,23,30,31,32,33,34,35,36,37,40,41,42,43,44,45,46,47,48,50,52,53,54,55,60,61,62,63,99],
    "Metropolitan,Cumbria,Lancashire,Merseyside,Greater Manchester,Cheshire,Northumbria,Durham,North Yorkshire,West Yorkshire,South Yorkshire,Humberside,Cleveland,West Midlands,Staffordshire,West Mercia,Warwickshire,Derbyshire,Nottinghamshire,Lincolnshire,Leicestershire,Northamptonshire,Cambridgeshire,Norfolk,Suffolk,Bedfordshire,Hertfordshire,Essex,Thames Valley,Hampshire,Surrey,Kent,Sussex,City of London,Devon and Cornwall,Avon and Somerset,Gloucestershire,Wiltshire,Dorset,North Wales,Gwent,South Wales,Dyfed-Powys,Scotland".split(",")))
LABELS = {
    "area": {1: "Urbain", 2: "Rural"},
    "light": {1: "Jour", 4: "Nuit éclairée", 5: "Nuit, éclairage éteint", 6: "Nuit sans éclairage", 7: "Nuit, inconnu"},
    "force": FORCES,
}


def run(fact, select, year, group=None, order="1", join=""):
    sql = (f"SELECT {group + ', ' if group else ''}{select} FROM {fact} f "
           "JOIN Dim_Time t ON t.time_key=f.time_key JOIN Dim_Date d ON d.date_key=t.date_key "
           f"JOIN Dim_Severity s ON s.severity_key=f.severity_key {join}")
    clauses = ["f.police_attended IS NOT NULL"] if fact == "Fact_Collision" and "police" in select else []
    params = []
    if year:
        clauses.append("d.year=%s")
        params.append(year)
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    if group:
        sql += f" GROUP BY {group} ORDER BY {order}"
    with connection.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def label(kind, value):
    if kind not in LABELS:
        return str(value)
    try:
        return LABELS[kind].get(int(value), "Inconnu")
    except (TypeError, ValueError):
        return "Inconnu"


def chart(title, rows, kind=None, type="bar"):
    return {"title": title, "type": type,
            "labels": [label(kind, r[0]) for r in rows],
            "values": [round(float(r[1] or 0), 1) for r in rows]}


def fmt(v, pct=False):
    if v is None:
        return "–"
    return f"{float(v):.1f} %" if pct else f"{float(v):,.0f}".replace(",", " ")


def years():
    with connection.cursor() as cur:
        cur.execute("SELECT DISTINCT year FROM Dim_Date ORDER BY year")
        return [r[0] for r in cur.fetchall()]


LOC = "JOIN Dim_Location l ON l.location_key=f.location_key"
COND = "JOIN Dim_Conditions c ON c.conditions_key=f.conditions_key"
VEH = "JOIN Dim_Vehicle v ON v.vehicle_key=f.vehicle_key"


def bo1(y):
    k = run("Fact_Casualty", f"SUM(f.casualty_count), {CAS_KSI}, {RATE}", y)[0]
    return ([("Victimes", fmt(k[0])), ("Tués ou blessés graves", fmt(k[1])), ("Taux de gravité", fmt(k[2], True))],
            [chart("Tués et blessés graves par heure", run("Fact_Casualty", CAS_KSI, y, "t.hour")),
             chart("Tués et blessés graves par mois", run("Fact_Casualty", CAS_KSI, y, "d.month")),
             chart("Taux de gravité par luminosité (%)", run("Fact_Casualty", RATE, y, "c.light_conditions", join=COND), "light")])


def bo2(y):
    area = run("Fact_Casualty", RATE, y, "l.urban_or_rural_area", join=LOC)
    top = run("Fact_Casualty", CAS_KSI, y, "l.police_force", "2 DESC", LOC)
    return ([("Forces de police", fmt(len(top))), ("Zone la plus touchée", label("force", top[0][0]) if top else "–")],
            [chart("10 secteurs de police les plus touchés", top[:10], "force"),
             chart("Taux de gravité urbain et rural (%)", area, "area")])


def bo3(y):
    month = "d.year*100+d.month"
    col = run("Fact_Collision", "SUM(f.collision_count)", y, month)
    ksi = run("Fact_Casualty", CAS_KSI, y, month)
    return ([("Collisions", fmt(sum(r[1] for r in col))), ("Tués ou blessés graves", fmt(sum(r[1] for r in ksi)))],
            [chart("Collisions par mois", col, type="line"),
             chart("Tués et blessés graves par mois", ksi, type="line")])


def bo4(y):
    k = run("Fact_Vehicle", f"COUNT(*), {VEH_RATE}", y)[0]
    age = ("CASE WHEN f.age_of_driver<16 THEN '0-15' WHEN f.age_of_driver<26 THEN '16-25' "
           "WHEN f.age_of_driver<46 THEN '26-45' WHEN f.age_of_driver<66 THEN '46-65' ELSE '66+' END")
    ages = run("Fact_Vehicle", VEH_RATE, y, age,
               join="JOIN Dim_Driver dr ON dr.driver_key=f.driver_key AND f.age_of_driver>=0")
    types = run("Fact_Vehicle", VEH_RATE, y, "v.vehicle_type", "2 DESC", VEH)
    return ([("Véhicules impliqués", fmt(k[0])), ("Taux de gravité", fmt(k[1], True))],
            [chart("Taux de gravité par âge du conducteur (%)", ages),
             chart("Taux de gravité par code de véhicule STATS19 (%)", types[:10])])


def bo5(y):
    k = run("Fact_Collision", f"{ATT}, SUM(f.collision_count)", y)[0]
    forces = run("Fact_Collision", ATT, y, "l.police_force", "2", LOC)
    return ([("Taux de présence policière", fmt(k[0], True)), ("Collisions signalées sur place", fmt(k[1]))],
            [chart("Présence par heure (%)", run("Fact_Collision", ATT, y, "t.hour"), type="line"),
             chart("Présence urbain et rural (%)", run("Fact_Collision", ATT, y, "l.urban_or_rural_area", join=LOC), "area"),
             chart("15 forces avec la plus faible présence (%)", forces[:15], "force")])
