import unittest
from tourism_platform.models import Destination, Attraction, Hotel, Activity, UserProfile, Review, Booking
from tourism_platform.catalog import Catalog
from tourism_platform.sample_data import build_sample_catalog, build_sample_users
from tourism_platform.validation import validate_rating, validate_month, validate_email

def dest(**kw):
    base=dict(id="test-city",name="Test City",country="Testland",region="Europe",
              latitude=40.0,longitude=10.0,tags=("Culture","Food"),climate="temperate",
              best_months=(6,7),avg_cost_per_day=100,rating=4.5,safety=4.5)
    base.update(kw); return Destination(**base)

class TestModels(unittest.TestCase):
    def test_tags_normalised(self): self.assertEqual(dest().tags,("culture","food"))
    def test_budget_tier(self):
        self.assertEqual(dest(avg_cost_per_day=40).budget_tier,"budget")
        self.assertEqual(dest(avg_cost_per_day=100).budget_tier,"standard")
        self.assertEqual(dest(avg_cost_per_day=300).budget_tier,"luxury")
    def test_invalid_rating(self):
        with self.assertRaises(ValueError): dest(rating=6)
    def test_invalid_latitude(self):
        with self.assertRaises(ValueError): dest(latitude=91)
    def test_invalid_climate(self):
        with self.assertRaises(ValueError): dest(climate="weird")
    def test_invalid_id(self):
        with self.assertRaises(ValueError): dest(id="Bad ID!")
    def test_best_month(self):
        self.assertTrue(dest().is_best_month(6)); self.assertFalse(dest().is_best_month(1))
    def test_roundtrip_dict(self):
        d=dest(); self.assertEqual(Destination.from_dict(d.to_dict()),d)
    def test_user_validation(self):
        with self.assertRaises(ValueError):
            UserProfile(id="x1",name="X",email="not-an-email")
    def test_user_roundtrip(self):
        u=UserProfile(id="u1",name="U",interests=("beach",))
        self.assertEqual(UserProfile.from_dict(u.to_dict()).interests,("beach",))
    def test_review_and_booking_models(self):
        r=Review(id="r1",destination_id="test-city",user_id="u1",rating=5,title="Great")
        self.assertEqual(r.helpful_votes,0)
        b=Booking(id="b1",user_id="u1",destination_id="test-city")
        self.assertEqual(b.status,"confirmed")
        with self.assertRaises(ValueError):
            Booking(id="b2",user_id="u1",destination_id="test-city",status="pending-ish")
    def test_validation_helpers(self):
        self.assertEqual(validate_rating(4),4.0)
        with self.assertRaises(ValueError): validate_month(13)
        self.assertEqual(validate_email("A@Example.COM"),"a@example.com")

class TestCatalog(unittest.TestCase):
    def setUp(self): self.cat=build_sample_catalog()
    def test_sample_size(self):
        counts=self.cat.counts()
        self.assertGreaterEqual(counts["destinations"],12)
        self.assertGreater(counts["hotels"],counts["destinations"])
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError): self.cat.add_destination(self.cat.get_destination("kyoto"))
    def test_unknown_destination(self):
        with self.assertRaises(KeyError): self.cat.get_destination("nowhere")
    def test_child_unknown_destination(self):
        with self.assertRaises(ValueError):
            self.cat.add_hotel(Hotel(id="h-x",destination_id="nowhere",name="H"))
    def test_by_tag_country_region_climate(self):
        self.assertTrue(self.cat.by_tag("beach"))
        self.assertEqual(self.cat.by_country("japan")[0].id,"kyoto")
        self.assertTrue(self.cat.by_region("Europe"))
        self.assertTrue(all(d.climate=="arid" for d in self.cat.by_climate("arid")))
    def test_within_budget_and_top(self):
        self.assertTrue(all(d.avg_cost_per_day<=60 for d in self.cat.within_budget(60)))
        self.assertGreaterEqual(self.cat.top_rated(3)[0].rating,self.cat.top_rated(3)[-1].rating)
        self.assertLessEqual(self.cat.cheapest(1)[0].avg_cost_per_day,50)
    def test_children_for_destination(self):
        self.assertTrue(self.cat.attractions_for("kyoto"))
        self.assertTrue(self.cat.hotels_for("kyoto",tier="budget"))
        self.assertTrue(self.cat.activities_for("kyoto"))
    def test_remove_cascades(self):
        self.cat.remove_destination("kyoto")
        self.assertFalse(self.cat.has_destination("kyoto"))
        self.assertFalse(any(h.destination_id=="kyoto" for h in self.cat.hotels.values()))
    def test_catalog_roundtrip(self):
        clone=Catalog.from_dict(self.cat.to_dict())
        self.assertEqual(clone.counts(),self.cat.counts())
    def test_all_tags_and_places(self):
        self.assertIn("culture",self.cat.all_tags())
        self.assertIn("Japan",self.cat.countries()); self.assertIn("Asia",self.cat.regions())
    def test_sample_users(self):
        users=build_sample_users(); self.assertEqual(len(users.users),3)

if __name__=="__main__": unittest.main()
