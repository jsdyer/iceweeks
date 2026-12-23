"""A portal item can list a chart and a separate geographic data product."""
from datetime import date
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from refresh import parse, validate


ROOT = "https://www.polarview.aq/images/ilp/products/22_CIS/"
STEM = ROOT + "2213_CanadaEastCoast_Conc/20261207/WIS57CT_20261207"
PDF = dict(role="product", href=STEM + ".pdf")
ZIP = dict(role="product", href=ROOT + "2215_CanadaEastCoast_SIGRID3/20261207/07122026_CEXPREC.zip")
IMAGE = dict(role="quicklook", href=STEM + ".ql.jpg")


def catalogue(*assets):
    item = dict(issueDate="2026-12-07T00:00:00Z", itemName="20261207", providerShortName="CIS",
                productId="2213", assets=assets)
    payload = json.dumps([1, '"currentPageData":' + json.dumps([item])])
    page = "<script>self.__next_f.push(" + payload + ");</script>"
    return parse(page, date(2026, 12, 1), date(2026, 12, 31))


class SourceTests(unittest.TestCase):
    def test_product_order_does_not_change_the_chart_pdf(self):
        for assets in [(PDF, IMAGE, ZIP), (ZIP, PDF, IMAGE), (IMAGE, PDF)]:
            entry, = catalogue(*assets)
            self.assertEqual(entry["pdf"], PDF["href"])
            self.assertEqual(entry["image"], IMAGE["href"])
            self.assertEqual(entry.get("gis"), ZIP["href"] if ZIP in assets else None)

    def test_gis_must_match_date_role_and_archive(self):
        wrong_date = ZIP["href"].replace("07122026", "14122026")
        for other in [dict(ZIP, href=wrong_date), dict(ZIP, role="thumbnail"),
                      dict(ZIP, href=ZIP["href"].replace("2215", "2213"))]:
            entry, = catalogue(IMAGE, PDF, other)
            self.assertNotIn("gis", entry)
        date = entry["date"]
        with self.assertRaises(ValueError):
            validate(dict(count=1, charts=[dict(entry, gis=wrong_date)], first=date, latest=date, retrieved=date))

    def test_missing_or_wrong_date_pdf_cannot_be_guessed_from_preview(self):
        wrong = dict(PDF, href=PDF["href"].replace("20261207", "20261214"))
        for assets in [(ZIP, IMAGE), (wrong, IMAGE), (PDF,), (PDF, dict(IMAGE, role="thumbnail"))]:
            with self.assertRaises(ValueError):
                catalogue(*assets)

    def test_previously_saved_index_is_checked_before_build(self):
        entry, = catalogue(IMAGE, PDF)
        day = entry["date"]
        doc = dict(count=1, charts=[entry], first=day, latest=day, retrieved=day)
        validate(doc)
        for broken in [dict(doc, charts=[dict(entry, pdf=ZIP["href"])]),
                       dict(doc, latest="2026-12-14"), dict(doc, count=2, charts=[entry, entry])]:
            with self.assertRaises(ValueError):
                validate(broken)
