"""Runnable example: recommendations, itinerary, estimate, booking, analytics.

Run from the project root:  python examples/demo.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tourism_platform import TourismAPI


def main():
    api = TourismAPI.with_sample_data()
    print("Health:", api.health())

    print("\nTop 3 for Amina in October:")
    for rec in api.recommendations("amina", month=10, limit=3)["recommendations"]:
        print(f"  {rec['score']:.1f}  {rec['destination']['name']} — {'; '.join(rec['reasons'][:2])}")

    print("\n" + api.itinerary_markdown("kyoto", days=3))

    estimate = api.estimate("bali", days=7, travelers=2, month=7)["estimate"]
    print(f"Bali, 7 days, 2 travellers: ${estimate['total_usd']:.2f} total, "
          f"${estimate['per_person_usd']:.2f} per person")

    booking = api.create_booking("amina", "lisbon", hotel_id="lisbon-hotel-standard",
                                 start_month=10, nights=4, travelers=2)["booking"]
    print("\nBooking:", booking)

    stats = api.analytics()["catalog"]
    print(f"\nCatalog: {stats['counts']} across {stats['countries']} countries, "
          f"average rating {stats['avg_rating']}/5")


if __name__ == "__main__":
    main()
