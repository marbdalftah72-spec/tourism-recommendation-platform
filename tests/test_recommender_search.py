import unittest
from tourism_platform.sample_data import build_sample_catalog, build_sample_users
from tourism_platform.recommender import recommend, score_destination, explain, similar_destinations
from tourism_platform.search import search_destinations, filter_destinations, suggest_tags, facet_counts, tokenize
from tourism_platform.geo import haversine_km, bearing_degrees, compass_point, nearest_destinations, centroid, estimate_flight_hours, within_radius
from tourism_platform.seasonal import seasonal_score, price_multiplier, month_name, season_for_month, is_peak, best_months_ranked

class TestRecommender(unittest.TestCase):
    def setUp(self):
        self.cat=build_sample_catalog(); self.users=build_sample_users()
        self.amina=self.users.get("amina"); self.lucas=self.users.get("lucas")
    def test_recommend_sorted_and_limited(self):
        recs=recommend(self.amina,self.cat.destinations.values(),month=10,limit=5)
        self.assertEqual(len(recs),5)
        self.assertEqual([r.score for r in recs],sorted([r.score for r in recs],reverse=True))
    def test_score_range_and_breakdown(self):
        rec=score_destination(self.amina,self.cat.get_destination("kyoto"),month=4)
        self.assertTrue(0<=rec.score<=100); self.assertIn("interests",rec.breakdown); self.assertTrue(rec.reasons)
    def test_interest_match_helps(self):
        kyoto=score_destination(self.amina,self.cat.get_destination("kyoto"),month=4)
        banff=score_destination(self.amina,self.cat.get_destination("banff"),month=4)
        self.assertGreater(kyoto.breakdown["interests"],banff.breakdown["interests"])
    def test_adventure_user_prefers_mountains(self):
        recs=recommend(self.lucas,self.cat.destinations.values(),month=7,limit=5)
        top_tags=set()
        for r in recs: top_tags.update(r.destination.tags)
        self.assertTrue(top_tags & {"mountains","adventure","nature"})
    def test_exclude_visited(self):
        self.users.mark_visited("amina","kyoto")
        recs=recommend(self.amina,self.cat.destinations.values(),month=4,limit=20,exclude_visited=True)
        self.assertNotIn("kyoto",[r.destination.id for r in recs])
    def test_region_and_cost_filters(self):
        recs=recommend(self.amina,self.cat.destinations.values(),month=6,limit=20,region="Europe")
        self.assertTrue(all(r.destination.region=="Europe" for r in recs))
        recs=recommend(self.amina,self.cat.destinations.values(),month=6,limit=20,max_daily_cost=60)
        self.assertTrue(all(r.destination.avg_cost_per_day<=60 for r in recs))
    def test_custom_weights_validation(self):
        with self.assertRaises(ValueError):
            score_destination(self.amina,self.cat.get_destination("kyoto"),weights={"nope":1})
    def test_explain_text(self):
        text=explain(score_destination(self.amina,self.cat.get_destination("lisbon"),month=5))
        self.assertIn("Lisbon",text); self.assertIn("interests",text)
    def test_similar(self):
        rows=similar_destinations(self.cat.get_destination("bali"),self.cat.destinations.values(),limit=3)
        self.assertEqual(len(rows),3); self.assertNotIn("bali",[d.id for d,_ in rows])
    def test_recommendation_dict(self):
        rec=recommend(self.amina,self.cat.destinations.values(),limit=1)[0].to_dict()
        self.assertIn("destination",rec); self.assertIn("reasons",rec)

class TestSearchGeoSeasonal(unittest.TestCase):
    def setUp(self): self.cat=build_sample_catalog()
    def test_tokenize(self): self.assertEqual(tokenize("Beach, Food!"),["beach","food"])
    def test_search_beach(self):
        rows=search_destinations(self.cat.destinations.values(),"beach")
        self.assertTrue(rows); self.assertTrue(any("beach" in d.tags for d in rows))
    def test_search_empty(self): self.assertEqual(search_destinations(self.cat.destinations.values(),""),[])
    def test_filter(self):
        rows=filter_destinations(self.cat.destinations.values(),region="Europe",max_cost=100)
        self.assertTrue(all(d.region=="Europe" and d.avg_cost_per_day<=100 for d in rows))
        rows=filter_destinations(self.cat.destinations.values(),tags=["history"],min_rating=4.6)
        self.assertTrue(all("history" in d.tags for d in rows))
    def test_suggest_and_facets(self):
        self.assertIn("beach",suggest_tags(self.cat.destinations.values(),"be"))
        self.assertIn("Europe",facet_counts(self.cat.destinations.values(),"region"))
        with self.assertRaises(ValueError): facet_counts(self.cat.destinations.values(),"nope")
    def test_haversine_known(self):
        # London to Paris is roughly 343 km
        km=haversine_km(51.5074,-0.1278,48.8566,2.3522)
        self.assertTrue(320<km<370)
        self.assertEqual(haversine_km(0,0,0,0),0)
    def test_bearing_compass(self):
        self.assertEqual(compass_point(0),"N"); self.assertEqual(compass_point(90),"E")
        self.assertTrue(0<=bearing_degrees(0,0,1,1)<360)
    def test_nearest_centroid_radius(self):
        kyoto=self.cat.get_destination("kyoto")
        rows=nearest_destinations(kyoto,self.cat.destinations.values(),limit=3)
        self.assertEqual(len(rows),3); self.assertLessEqual(rows[0][1],rows[-1][1])
        lat,lon=centroid(self.cat.destinations.values()); self.assertTrue(-90<=lat<=90)
        self.assertTrue(within_radius(35.01,135.77,self.cat.destinations.values(),50))
    def test_flight_hours(self):
        self.assertEqual(estimate_flight_hours(0),0); self.assertGreater(estimate_flight_hours(850),1)
    def test_seasonal(self):
        kyoto=self.cat.get_destination("kyoto")
        self.assertEqual(seasonal_score(kyoto,4),100); self.assertLess(seasonal_score(kyoto,1),100)
        self.assertGreater(price_multiplier(kyoto,4),price_multiplier(kyoto,1))
        self.assertEqual(month_name(1),"January"); self.assertEqual(season_for_month(7),"summer")
        self.assertEqual(season_for_month(7,hemisphere="south"),"winter")
        self.assertTrue(is_peak(kyoto,4)); self.assertIn(best_months_ranked(kyoto)[0],kyoto.best_months)

if __name__=="__main__": unittest.main()
