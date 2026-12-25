import pycountry

COUNTRIES = sorted(
    ((c.alpha_2, c.name) for c in pycountry.countries),
    key=lambda c: c[1]
)
NAMES = {name for code, name in COUNTRIES}
def check_country(country):
    return country is None or country in NAMES