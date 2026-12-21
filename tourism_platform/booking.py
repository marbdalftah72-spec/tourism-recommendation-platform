"""Bookings with capacity checks and status transitions."""
from __future__ import annotations
import itertools
from .models import Booking
from .pricing import estimate_trip

class BookingStore:
    def __init__(self, catalog=None):
        self.bookings={}; self.catalog=catalog
        self._counter=itertools.count(1)
    def _next_id(self):
        while True:
            bid=f"bk-{next(self._counter):04d}"
            if bid not in self.bookings: return bid
    def create(self, user_id, destination_id, hotel_id="", start_month=6, nights=3, travelers=2):
        total=0.0
        if self.catalog is not None:
            dest=self.catalog.get_destination(destination_id)
            if hotel_id:
                hotel=self.catalog.hotels.get(hotel_id)
                if hotel is None: raise KeyError(f"unknown hotel: {hotel_id}")
                if hotel.destination_id!=destination_id:
                    raise ValueError("hotel does not belong to destination")
                # capacity: confirmed bookings for same hotel+month
                taken=sum(b.travelers for b in self.bookings.values()
                          if b.hotel_id==hotel_id and b.start_month==start_month and b.status=="confirmed")
                if taken+travelers>hotel.capacity:
                    raise ValueError("hotel capacity exceeded for that month")
            est=estimate_trip(dest,days=nights,travelers=travelers,month=start_month)
            total=est["total_usd"]
        booking=Booking(id=self._next_id(),user_id=user_id,destination_id=destination_id,
                        hotel_id=hotel_id,start_month=start_month,nights=nights,
                        travelers=travelers,total_cost=total,status="confirmed")
        self.bookings[booking.id]=booking; return booking
    def get(self, booking_id):
        try: return self.bookings[booking_id]
        except KeyError: raise KeyError(f"unknown booking: {booking_id}") from None
    def cancel(self, booking_id):
        b=self.get(booking_id)
        if b.status=="cancelled": raise ValueError("booking already cancelled")
        if b.status=="completed": raise ValueError("completed booking cannot be cancelled")
        b.status="cancelled"; return b
    def complete(self, booking_id):
        b=self.get(booking_id)
        if b.status!="confirmed": raise ValueError(f"cannot complete a {b.status} booking")
        b.status="completed"; return b
    def for_user(self, user_id, status=None):
        rows=[b for b in self.bookings.values() if b.user_id==user_id]
        if status: rows=[b for b in rows if b.status==status]
        return rows
    def for_destination(self, destination_id):
        return [b for b in self.bookings.values() if b.destination_id==destination_id]
    def revenue(self, status="confirmed"):
        return round(sum(b.total_cost for b in self.bookings.values() if b.status==status),2)
    def summary(self):
        from collections import Counter
        c=Counter(b.status for b in self.bookings.values())
        return {"total":len(self.bookings),"by_status":dict(c),
                "confirmed_revenue":self.revenue("confirmed"),
                "completed_revenue":self.revenue("completed"),
                "travellers_confirmed":sum(b.travelers for b in self.bookings.values() if b.status=="confirmed")}
    def to_dict(self): return {"bookings":[b.to_dict() for b in self.bookings.values()]}
    @classmethod
    def from_dict(cls,data,catalog=None):
        store=cls(catalog=catalog)
        for b in data.get("bookings",[]):
            booking=Booking.from_dict(b); store.bookings[booking.id]=booking
        return store
