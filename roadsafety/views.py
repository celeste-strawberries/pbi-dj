from django.conf import settings
from django.http import Http404
from django.shortcuts import render

from . import queries

MODULES = {
    "bo1": ("Quand et dans quelles conditions", queries.bo1),
    "bo2": ("Régions dangereuses", queries.bo2),
    "bo3": ("Tendances du risque", queries.bo3),
    "bo4": ("Conducteurs et véhicules", queries.bo4),
    "bo5": ("Intervention de la police", queries.bo5),
}


def page(request, module=None):
    if module is None and settings.POWERBI_URL.startswith("https://app.powerbi.com/"):
        return render(request, "powerbi.html", {"url": settings.POWERBI_URL})
    module = module or "bo1"
    if module not in MODULES:
        raise Http404
    title, build = MODULES[module]
    years = queries.years()
    raw = request.GET.get("year", "")
    year = next((y for y in years if str(y) == raw), None)
    kpis, charts = build(year)
    return render(request, "page.html", {
        "modules": [(k, v[0]) for k, v in MODULES.items()], "current": module,
        "title": title, "years": years, "year": year,
        "kpis": kpis, "charts": charts, "demo": settings.DEMO})
