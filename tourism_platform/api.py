"""API-like facade: every method takes/returns plain JSON-ready dicts.

This mirrors a REST API surface (resources: destinations, users,
recommendations, itineraries, estimates, reviews, bookings, analytics)
without needing a web framework, so it can be wrapped by any HTTP layer.
"""
from __future__ import annotations
from .booking import BookingStore
from .catalog import Catalog
from .itinerary import build_itinerary, itinerary_to_markdown
from .models import Destination, UserProfile, Review
from .pricing import estimate_trip, compare_destinations, convert
from .recommender import recommend, similar_destinations
from .reviews import ReviewStore
from .sample_data import build_sample_catalog, build_sample_users, build_sample_reviews
from .search import search_destinations, filter_destinations, facet_counts
from .storage import save_state, load_state
from .users import UserStore
from .analytics import platform_overview, best_value, value_score
from .geo import nearest_destinations, distance_between_destinations, estimate_flight_hours
from .reporting import destination_report, recommendations_report, analytics_report, destinations_csv

class TourismAPI:
    def __init__(self, catalog=None, users=None, reviews=None, bookings=None):
        self.catalog=catalog or Catalog()
        self.users=users or UserStore()
        self.reviews=reviews or ReviewStore()
        self.bookings=bookings or BookingStore(catalog=self.catalog)

    @classmethod
    def with_sample_data(cls):
        catalog=build_sample_catalog()
        return cls(catalog=catalog, users=build_sample_users(),
                   reviews=build_sample_reviews(), bookings=BookingStore(catalog=catalog))

    # destinations
    def list_destinations(self, sort_by="rating", limit=None):
        rows=self.catalog.list_destinations(sort_by)
        if limit: rows=rows[:limit]
        return {"destinations":[d.to_dict() for d in rows],"count":len(rows)}
    def get_destination(self, destination_id):
        d=self.catalog.get_destination(destination_id)
        return {"destination":d.to_dict(),
                "attractions":[a.to_dict() for a in self.catalog.attractions_for(d.id)],
                "hotels":[h.to_dict() for h in self.catalog.hotels_for(d.id)],
                "activities":[a.to_dict() for a in self.catalog.activities_for(d.id)],
                "reviews":self.reviews.summary(d.id)}
    def create_destination(self, payload):
        dest=Destination.from_dict(payload); self.catalog.add_destination(dest)
        return {"destination":dest.to_dict()}
    def delete_destination(self, destination_id):
        self.catalog.remove_destination(destination_id); return {"deleted":destination_id}
    def search(self, query, limit=10):
        rows=search_destinations(self.catalog.destinations.values(),query,limit=limit)
        return {"query":query,"destinations":[d.to_dict() for d in rows],"count":len(rows)}
    def filter(self, **criteria):
        rows=filter_destinations(self.catalog.destinations.values(),**criteria)
        return {"destinations":[d.to_dict() for d in rows],"count":len(rows)}
    def facets(self, field):
        return {"field":field,"counts":facet_counts(self.catalog.destinations.values(),field)}
    def similar(self, destination_id, limit=5):
        dest=self.catalog.get_destination(destination_id)
        rows=similar_destinations(dest,self.catalog.destinations.values(),limit=limit)
        return {"destination_id":destination_id,
                "similar":[{"destination":d.to_dict(),"similarity":s} for d,s in rows]}
    def nearby(self, destination_id, limit=5):
        dest=self.catalog.get_destination(destination_id)
        rows=nearest_destinations(dest,self.catalog.destinations.values(),limit=limit)
        return {"destination_id":destination_id,
                "nearby":[{"destination":d.to_dict(),"distance_km":km,
                           "flight_hours":estimate_flight_hours(km)} for d,km in rows]}
    def distance(self, a_id, b_id):
        a=self.catalog.get_destination(a_id); b=self.catalog.get_destination(b_id)
        km=distance_between_destinations(a,b)
        return {"from":a_id,"to":b_id,"distance_km":round(km,2),"flight_hours":estimate_flight_hours(km)}

    # users
    def create_user(self, payload):
        user=UserProfile.from_dict(payload); self.users.add(user); return {"user":user.to_dict()}
    def get_user(self, user_id): return {"user":self.users.get(user_id).to_dict()}
    def list_users(self): return {"users":[u.to_dict() for u in self.users.list_users()]}
    def add_favorite(self, user_id, destination_id):
        self.catalog.get_destination(destination_id)
        return {"user":self.users.add_favorite(user_id,destination_id).to_dict()}
    def mark_visited(self, user_id, destination_id):
        self.catalog.get_destination(destination_id)
        return {"user":self.users.mark_visited(user_id,destination_id).to_dict()}

    # recommendations / planning
    def recommendations(self, user_id, month=6, limit=5, **kwargs):
        user=self.users.get(user_id)
        recs=recommend(user,self.catalog.destinations.values(),month=month,limit=limit,**kwargs)
        return {"user_id":user_id,"month":month,
                "recommendations":[r.to_dict() for r in recs]}
    def recommendations_markdown(self, user_id, month=6, limit=5):
        user=self.users.get(user_id)
        recs=recommend(user,self.catalog.destinations.values(),month=month,limit=limit)
        return recommendations_report(user,recs,month=month)
    def itinerary(self, destination_id, days=3, pace="balanced", interests=()):
        itin=build_itinerary(self.catalog,destination_id,days=days,pace=pace,interests=interests)
        return {"itinerary":itin.to_dict()}
    def itinerary_markdown(self, destination_id, days=3, pace="balanced", interests=()):
        itin=build_itinerary(self.catalog,destination_id,days=days,pace=pace,interests=interests)
        return itinerary_to_markdown(itin)
    def estimate(self, destination_id, **kwargs):
        dest=self.catalog.get_destination(destination_id)
        return {"estimate":estimate_trip(dest,**kwargs)}
    def compare_estimates(self, destination_ids, **kwargs):
        dests=[self.catalog.get_destination(d) for d in destination_ids]
        return {"estimates":compare_destinations(dests,**kwargs)}
    def convert_currency(self, amount, from_currency, to_currency):
        return {"amount":amount,"from":from_currency,"to":to_currency,
                "converted":convert(amount,from_currency,to_currency)}
    def best_value(self, limit=5):
        rows=best_value(self.catalog.destinations.values(),limit=limit)
        return {"destinations":[{"destination":d.to_dict(),"value_score":value_score(d)} for d in rows]}

    # reviews / bookings
    def add_review(self, payload):
        review=Review.from_dict(payload)
        self.catalog.get_destination(review.destination_id); self.users.get(review.user_id)
        self.reviews.add(review); return {"review":review.to_dict()}
    def review_summary(self, destination_id):
        self.catalog.get_destination(destination_id)
        return {"summary":self.reviews.summary(destination_id)}
    def create_booking(self, user_id, destination_id, **kwargs):
        self.users.get(user_id)
        booking=self.bookings.create(user_id,destination_id,**kwargs)
        return {"booking":booking.to_dict()}
    def cancel_booking(self, booking_id):
        return {"booking":self.bookings.cancel(booking_id).to_dict()}
    def complete_booking(self, booking_id):
        return {"booking":self.bookings.complete(booking_id).to_dict()}
    def user_bookings(self, user_id, status=None):
        self.users.get(user_id)
        return {"bookings":[b.to_dict() for b in self.bookings.for_user(user_id,status=status)]}

    # reporting / persistence
    def analytics(self):
        return platform_overview(self.catalog,self.users,self.reviews,self.bookings)
    def destination_markdown(self, destination_id):
        return destination_report(self.catalog,destination_id,reviews=self.reviews)
    def analytics_markdown(self): return analytics_report(self.catalog)
    def destinations_csv(self):
        return destinations_csv(self.catalog.list_destinations("name"))
    def save(self, path):
        save_state(path,self.catalog,self.users,self.reviews,self.bookings); return {"saved":path}
    @classmethod
    def load(cls, path):
        catalog,users,reviews,bookings=load_state(path)
        return cls(catalog=catalog,users=users,reviews=reviews,bookings=bookings)
    def health(self):
        return {"status":"ok","counts":self.catalog.counts(),"users":len(self.users.users)}
