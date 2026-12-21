"""Tourism Recommendation Platform.

Explainable destination recommendations, itinerary building, trip cost
estimation, reviews, bookings, analytics and reporting — standard library only.
"""
from .api import TourismAPI
from .catalog import Catalog
from .models import Destination, Attraction, Hotel, Activity, UserProfile, Review, Booking
from .recommender import recommend, score_destination, Recommendation
from .sample_data import build_sample_catalog, build_sample_users, build_sample_reviews

__version__ = "1.0.0"
__all__ = ["TourismAPI","Catalog","Destination","Attraction","Hotel","Activity",
           "UserProfile","Review","Booking","recommend","score_destination",
           "Recommendation","build_sample_catalog","build_sample_users",
           "build_sample_reviews","__version__"]
