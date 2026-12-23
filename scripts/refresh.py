"""Index published weekly concentration charts in the International Ice Charting Working Group portal."""
from calendar import monthrange
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "web/data/index.json"
PORTAL = "https://www.icelogistics.info/ice-charts"


class ChartScripts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_script = False
        self.data = []

    def handle_starttag(self, tag, attrs):
        self.in_script = tag == "script"

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False

    def handle_data(self, text):
        prefix = "self.__next_f.push("
        if self.in_script and text.startswith(prefix):
            payload = json.loads(text[len(prefix):].rstrip(");"))[1]
            if isinstance(payload, str) and '"currentPageData":' in payload:
                self.data.append(json.JSONDecoder().raw_decode(payload.split('"currentPageData":', 1)[1])[0])


def chart_urls(issued):
    day = issued.strftime("%Y%m%d")
    stem = ("https://www.polarview.aq/images/ilp/products/22_CIS/"
            f"2213_CanadaEastCoast_Conc/{day}/WIS57CT_{day}")
    return stem + ".ql.jpg", stem + ".pdf"


def gis_url(issued):
    return ("https://www.polarview.aq/images/ilp/products/22_CIS/"
            f"2215_CanadaEastCoast_SIGRID3/{issued:%Y%m%d}/{issued:%d%m%Y}_CEXPREC.zip")


def validate(index):
    charts = index["charts"]
    if not charts or index["count"] != len(charts):
        raise ValueError("Incomplete chart index")
    days = [date.fromisoformat(row["date"]) for row in charts]
    if (days != sorted(set(days)) or index["first"] != charts[0]["date"]
            or index["latest"] != charts[-1]["date"] or days[-1] > date.fromisoformat(index["retrieved"])):
        raise ValueError("Inconsistent chart dates")
    for day, row in zip(days, charts):
        if (row["image"], row["pdf"]) != chart_urls(day):
            raise ValueError(f"Expected matching East Coast chart preview and PDF for {day}")
        if "gis" in row and row["gis"] != gis_url(day):
            raise ValueError(f"Unexpected SIGRID3 archive for {day}")


def parse(page, start, end):
    parser = ChartScripts()
    parser.feed(page)
    if len(parser.data) != 1:
        raise ValueError("Unrecognized chart catalogue")
    rows = []
    for item in parser.data[0]:
        issued = date.fromisoformat(item["issueDate"][:10])
        if item["providerShortName"] != "CIS" or str(item["productId"]) != "2213" or not start <= issued <= end:
            raise ValueError("Unexpected provider, series or date")
        # A single issue can list both a 2213 chart PDF and a 2215 GIS
        # archive as "product". Select by role, series, date and format.
        # Both exact URLs must be listed by the portal. Never infer a link.
        assets = {(a["role"], a["href"]) for a in item["assets"]}
        image, pdf = chart_urls(issued)
        if ("quicklook", image) not in assets or ("product", pdf) not in assets:
            raise ValueError(f"Missing concentration chart preview or PDF for {issued}")
        row = dict(date=issued.isoformat(), id=item["itemName"], image=image, pdf=pdf)
        gis = gis_url(issued)
        if ("product", gis) in assets:
            row["gis"] = gis
        rows.append(row)
    return rows


def fetch(window):
    start, end = window
    url = PORTAL + "?" + urlencode(dict(dateRange=f"{start}/{end}", iceChartProductId="2213"))
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers={"User-Agent":"CoolCode Ice Weeks/1.0"}), timeout=35) as res:
                return parse(res.read(4_000_000).decode(), start, end)
        except OSError:
            if attempt == 2:
                raise
            time.sleep(1 + attempt)


def main():
    today = datetime.now(timezone.utc).date()
    windows = []
    for year in range(2023, today.year + 1):
        for month in (12, 1, 2, 3, 4):
            season_year = year if month == 12 else year + 1
            start = date(season_year, month, 1)
            if start <= today:
                windows.append((start, min(today, date(season_year, month, monthrange(season_year, month)[1]))))
    with ThreadPoolExecutor(max_workers=3) as pool:
        charts = sorted((c for batch in pool.map(fetch, windows) for c in batch), key=lambda c:c['date'])
    if len(charts) < 12 or len({x['date'] for x in charts}) != len(charts):
        raise ValueError("Insufficient or duplicate chart dates")
    if INDEX.exists():
        old = json.loads(INDEX.read_text())
        if not {x['date'] for x in old['charts']}.issubset(c['date'] for c in charts):
            raise ValueError("Listings lost prior dates; review the archive before replacing them")
    result = dict(retrieved=str(today), count=len(charts), first=charts[0]['date'], latest=charts[-1]['date'], charts=charts)
    validate(result)
    tmp = INDEX.with_suffix('.tmp')
    tmp.write_text(json.dumps(result, ensure_ascii=False, indent=1) + '\n')
    tmp.replace(INDEX)
    print(len(charts),result['first'],result['latest'])


if __name__ == "__main__":
    main()
