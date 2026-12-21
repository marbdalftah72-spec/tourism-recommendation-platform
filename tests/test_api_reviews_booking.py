import io, json, os, tempfile, unittest
from tourism_platform import TourismAPI
from tourism_platform.cli import main as cli_main
from tourism_platform.reviews import sentiment_score, sentiment_label
from tourism_platform.reporting import destinations_csv
from tourism_platform.analytics import catalog_stats, best_value, rating_distribution, month_popularity

class TestReviewsBooking(unittest.TestCase):
    def setUp(self): self.api=TourismAPI.with_sample_data()
    def test_sentiment(self):
        self.assertGreater(sentiment_score("amazing beautiful great"),0)
        self.assertLess(sentiment_score("dirty crowded expensive"),0)
        self.assertEqual(sentiment_label("a place"),"neutral")
    def test_review_summary(self):
        s=self.api.review_summary("kyoto")["summary"]
        self.assertEqual(s["count"],2); self.assertGreater(s["average"],4)
        empty=self.api.review_summary("tallinn")["summary"]; self.assertEqual(empty["count"],0)
    def test_add_review_and_vote(self):
        self.api.add_review({"id":"rev-x","destination_id":"lisbon","user_id":"amina",
                             "rating":5,"title":"Wonderful","body":"beautiful and friendly"})
        self.assertEqual(self.api.review_summary("lisbon")["summary"]["count"],1)
        self.api.reviews.vote_helpful("rev-x")
        self.assertEqual(self.api.reviews.get("rev-x").helpful_votes,1)
    def test_add_review_unknown_user(self):
        with self.assertRaises(KeyError):
            self.api.add_review({"id":"rev-y","destination_id":"lisbon","user_id":"ghost","rating":5,"title":"Hi"})
    def test_booking_lifecycle(self):
        b=self.api.create_booking("amina","kyoto",hotel_id="kyoto-hotel-standard",start_month=4,nights=4,travelers=2)["booking"]
        self.assertEqual(b["status"],"confirmed"); self.assertGreater(b["total_cost"],0)
        cancelled=self.api.cancel_booking(b["id"])["booking"]; self.assertEqual(cancelled["status"],"cancelled")
        with self.assertRaises(ValueError): self.api.cancel_booking(b["id"])
    def test_booking_complete_and_revenue(self):
        b=self.api.create_booking("lucas","banff",nights=3,travelers=2)["booking"]
        self.api.complete_booking(b["id"])
        summary=self.api.bookings.summary()
        self.assertEqual(summary["by_status"].get("completed"),1)
        self.assertGreater(summary["completed_revenue"],0)
    def test_booking_hotel_mismatch(self):
        with self.assertRaises(ValueError):
            self.api.create_booking("amina","kyoto",hotel_id="bali-hotel-standard")
    def test_booking_capacity(self):
        hotel=self.api.catalog.hotels["kyoto-hotel-budget"]
        with self.assertRaises(ValueError):
            self.api.create_booking("amina","kyoto",hotel_id=hotel.id,travelers=hotel.capacity+1)
    def test_user_favorites_visited(self):
        self.api.add_favorite("amina","lisbon"); self.api.mark_visited("amina","cairo")
        user=self.api.get_user("amina")["user"]
        self.assertIn("lisbon",user["favorites"]); self.assertIn("cairo",user["visited"])

class TestAPI(unittest.TestCase):
    def setUp(self): self.api=TourismAPI.with_sample_data()
    def test_health_and_list(self):
        self.assertEqual(self.api.health()["status"],"ok")
        self.assertGreaterEqual(self.api.list_destinations()["count"],12)
    def test_get_destination_bundle(self):
        bundle=self.api.get_destination("kyoto")
        self.assertTrue(bundle["attractions"] and bundle["hotels"] and bundle["activities"])
    def test_create_and_delete_destination(self):
        payload={"id":"testville","name":"Testville","country":"Testland","region":"Europe",
                 "latitude":45,"longitude":9,"tags":["culture"],"climate":"temperate",
                 "best_months":[6],"avg_cost_per_day":80,"rating":4.2,"safety":4.5}
        self.api.create_destination(payload)
        self.assertEqual(self.api.get_destination("testville")["destination"]["name"],"Testville")
        self.api.delete_destination("testville")
        with self.assertRaises(KeyError): self.api.get_destination("testville")
    def test_search_filter_facets(self):
        self.assertTrue(self.api.search("beach")["count"]>=1)
        self.assertTrue(all(d["region"]=="Asia" for d in self.api.filter(region="Asia")["destinations"]))
        self.assertIn("Asia",self.api.facets("region")["counts"])
    def test_recommendations_and_markdown(self):
        recs=self.api.recommendations("mei",month=7,limit=3)["recommendations"]
        self.assertEqual(len(recs),3)
        self.assertIn("Mei",self.api.recommendations_markdown("mei",month=7))
    def test_itinerary_estimate_compare(self):
        self.assertEqual(len(self.api.itinerary("kyoto",days=2)["itinerary"]["days"]),2)
        self.assertIn("Kyoto",self.api.itinerary_markdown("kyoto",days=2))
        self.assertGreater(self.api.estimate("bali",days=5)["estimate"]["total_usd"],0)
        rows=self.api.compare_estimates(["bali","reykjavik"],days=4)["estimates"]
        self.assertLess(rows[0]["total_usd"],rows[1]["total_usd"])
    def test_nearby_similar_distance_value(self):
        self.assertTrue(self.api.nearby("kyoto")["nearby"])
        self.assertTrue(self.api.similar("bali")["similar"])
        self.assertGreater(self.api.distance("kyoto","lisbon")["distance_km"],5000)
        self.assertTrue(self.api.best_value(3)["destinations"])
    def test_analytics_and_reports(self):
        data=self.api.analytics(); self.assertIn("catalog",data); self.assertIn("users",data)
        self.assertIn("Kyoto",self.api.destination_markdown("kyoto"))
        self.assertIn("analytics",self.api.analytics_markdown().lower())
        csv_text=self.api.destinations_csv(); self.assertIn("id,name,country",csv_text)
    def test_analytics_helpers(self):
        stats=catalog_stats(self.api.catalog); self.assertGreater(stats["avg_rating"],4)
        self.assertTrue(best_value(self.api.catalog.destinations.values(),2))
        self.assertEqual(sum(rating_distribution(self.api.catalog.destinations.values()).values()),
                         len(self.api.catalog.destinations))
        self.assertEqual(len(month_popularity(self.api.catalog.destinations.values())),12)
    def test_persistence_roundtrip(self):
        self.api.create_booking("amina","lisbon",nights=2)
        with tempfile.TemporaryDirectory() as tmp:
            path=os.path.join(tmp,"state.json"); self.api.save(path)
            loaded=TourismAPI.load(path)
            self.assertEqual(loaded.health()["counts"],self.api.health()["counts"])
            self.assertEqual(len(loaded.user_bookings("amina")["bookings"]),1)
            with open(path,encoding="utf-8") as fh: self.assertEqual(json.load(fh)["schema_version"],1)
    def test_create_user(self):
        self.api.create_user({"id":"sofia","name":"Sofia","interests":["food","coast"],"daily_budget":130})
        self.assertEqual(self.api.get_user("sofia")["user"]["name"],"Sofia")
        self.assertTrue(self.api.recommendations("sofia",month=6,limit=2)["recommendations"])

class TestCLI(unittest.TestCase):
    def run_cli(self,argv):
        out=io.StringIO(); code=cli_main(argv,out=out); return code,out.getvalue()
    def test_list_and_search(self):
        code,text=self.run_cli(["list","--limit","3"]); self.assertEqual(code,0); self.assertIn("rating",text)
        code,text=self.run_cli(["search","beach"]); self.assertEqual(code,0); self.assertTrue(text.strip())
    def test_recommend_itinerary_estimate(self):
        code,text=self.run_cli(["recommend","--user","amina","--month","10"]); self.assertEqual(code,0); self.assertTrue(text.strip())
        code,text=self.run_cli(["itinerary","kyoto","--days","2"]); self.assertIn("Kyoto",text)
        code,text=self.run_cli(["estimate","bali","--days","5"]); self.assertIn("total_usd",text)
    def test_stats_demo_report_users(self):
        code,text=self.run_cli(["stats"]); self.assertIn("catalog",text)
        code,text=self.run_cli(["demo"]); self.assertIn("demo",text.lower())
        code,text=self.run_cli(["report","kyoto"]); self.assertIn("Kyoto",text)
        code,text=self.run_cli(["users"]); self.assertIn("amina",text)
    def test_cli_error_code(self):
        code,_=self.run_cli(["show","nowhere"]); self.assertEqual(code,2)

if __name__=="__main__": unittest.main()
