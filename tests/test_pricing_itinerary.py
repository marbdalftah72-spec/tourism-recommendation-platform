import unittest
from tourism_platform.sample_data import build_sample_catalog
from tourism_platform.pricing import estimate_trip, convert, group_discount_rate, compare_destinations, budget_fit
from tourism_platform.itinerary import build_itinerary, itinerary_to_markdown

class TestPricing(unittest.TestCase):
    def setUp(self): self.cat=build_sample_catalog(); self.bali=self.cat.get_destination("bali")
    def test_estimate_shape(self):
        est=estimate_trip(self.bali,days=5,travelers=2,month=7)
        for k in ("lodging","food","local_transport","activities","total_usd","per_person_usd"):
            self.assertIn(k,est); self.assertGreater(est[k],0)
        self.assertAlmostEqual(est["per_person_usd"]*2,est["total_usd"],delta=0.05)
    def test_more_days_cost_more(self):
        self.assertGreater(estimate_trip(self.bali,days=10)["total_usd"],
                           estimate_trip(self.bali,days=3)["total_usd"])
    def test_luxury_costs_more(self):
        self.assertGreater(estimate_trip(self.bali,hotel_tier="luxury")["total_usd"],
                           estimate_trip(self.bali,hotel_tier="budget")["total_usd"])
    def test_peak_costs_more(self):
        kyoto=self.cat.get_destination("kyoto")
        self.assertGreater(estimate_trip(kyoto,month=4)["total_usd"],
                           estimate_trip(kyoto,month=1)["total_usd"])
    def test_group_discount(self):
        self.assertEqual(group_discount_rate(2),0); self.assertEqual(group_discount_rate(10),0.15)
        est=estimate_trip(self.bali,travelers=10); self.assertGreater(est["group_discount"],0)
    def test_convert(self):
        self.assertEqual(convert(100,"USD","USD"),100)
        self.assertGreater(convert(100,"USD","JPY"),100)
        with self.assertRaises(ValueError): convert(10,"USD","XXX")
        with self.assertRaises(ValueError): convert(-1,"USD","EUR")
    def test_currency_in_estimate(self):
        est=estimate_trip(self.bali,currency="EUR")
        self.assertEqual(est["currency"],"EUR"); self.assertNotEqual(est["total"],est["total_usd"])
    def test_compare_sorted(self):
        rows=compare_destinations([self.cat.get_destination("reykjavik"),self.bali],days=4)
        self.assertLess(rows[0]["total_usd"],rows[1]["total_usd"])
    def test_budget_fit(self):
        fit=budget_fit(self.bali,daily_budget=500); self.assertTrue(fit["fits"])
    def test_invalid_inputs(self):
        with self.assertRaises(ValueError): estimate_trip(self.bali,days=0)
        with self.assertRaises(ValueError): estimate_trip(self.bali,hotel_tier="palace")
        with self.assertRaises(ValueError): estimate_trip(self.bali,transport="rocket")

class TestItinerary(unittest.TestCase):
    def setUp(self): self.cat=build_sample_catalog()
    def test_build_days(self):
        itin=build_itinerary(self.cat,"kyoto",days=3)
        self.assertEqual(len(itin.days),3); self.assertGreater(itin.item_count,0)
        self.assertTrue(all(d.items for d in itin.days))
    def test_pace_affects_items(self):
        relaxed=build_itinerary(self.cat,"kyoto",days=2,pace="relaxed")
        packed=build_itinerary(self.cat,"kyoto",days=2,pace="packed")
        self.assertGreaterEqual(packed.item_count,relaxed.item_count)
    def test_no_duplicate_items(self):
        itin=build_itinerary(self.cat,"kyoto",days=3)
        ids=[i["id"] for d in itin.days for i in d.items if i["id"]!="free-time"]
        self.assertEqual(len(ids),len(set(ids)))
    def test_free_time_when_exhausted(self):
        itin=build_itinerary(self.cat,"tallinn",days=7,pace="packed")
        self.assertEqual(len(itin.days),7)
    def test_markdown(self):
        md=itinerary_to_markdown(build_itinerary(self.cat,"bali",days=2))
        self.assertIn("Bali",md); self.assertIn("Day 1",md)
    def test_invalid(self):
        with self.assertRaises(ValueError): build_itinerary(self.cat,"kyoto",days=0)
        with self.assertRaises(ValueError): build_itinerary(self.cat,"kyoto",pace="frantic")
        with self.assertRaises(KeyError): build_itinerary(self.cat,"nowhere")
    def test_totals(self):
        itin=build_itinerary(self.cat,"cairo",days=2)
        self.assertGreaterEqual(itin.total_cost,0); self.assertGreater(itin.total_hours,0)
        self.assertIn("days",itin.to_dict())

if __name__=="__main__": unittest.main()
