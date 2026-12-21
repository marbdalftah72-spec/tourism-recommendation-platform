"""Traveller profiles, preferences, favourites and visit history."""
from __future__ import annotations
from .models import UserProfile
from .validation import validate_tags

class UserStore:
    def __init__(self): self.users = {}
    def add(self, user):
        if user.id in self.users: raise ValueError(f"duplicate user id: {user.id}")
        self.users[user.id]=user; return user
    def get(self, user_id):
        try: return self.users[user_id]
        except KeyError: raise KeyError(f"unknown user: {user_id}") from None
    def remove(self, user_id):
        self.get(user_id); del self.users[user_id]
    def list_users(self): return sorted(self.users.values(), key=lambda u:u.name.lower())
    def add_favorite(self, user_id, destination_id):
        u=self.get(user_id)
        if destination_id not in u.favorites:
            u.favorites = u.favorites + (destination_id,)
        return u
    def remove_favorite(self, user_id, destination_id):
        u=self.get(user_id)
        u.favorites = tuple(f for f in u.favorites if f != destination_id)
        return u
    def mark_visited(self, user_id, destination_id):
        u=self.get(user_id)
        if destination_id not in u.visited:
            u.visited = u.visited + (destination_id,)
        return u
    def update_interests(self, user_id, interests):
        u=self.get(user_id); u.interests=validate_tags(interests,"interests"); return u
    def update_budget(self, user_id, daily_budget):
        u=self.get(user_id)
        if daily_budget <= 0: raise ValueError("daily_budget must be > 0")
        u.daily_budget=float(daily_budget); return u
    def similar_users(self, user_id, limit=5):
        me=self.get(user_id); mine=set(me.interests)
        scored=[]
        for other in self.users.values():
            if other.id==user_id: continue
            overlap=len(mine & set(other.interests))
            union=len(mine | set(other.interests)) or 1
            scored.append((overlap/union, other))
        scored.sort(key=lambda x:-x[0])
        return [(u, round(s,3)) for s,u in scored[:limit]]
    def interest_frequency(self):
        from collections import Counter
        c=Counter()
        for u in self.users.values(): c.update(u.interests)
        return dict(c.most_common())
    def to_dict(self): return {"users":[u.to_dict() for u in self.users.values()]}
    @classmethod
    def from_dict(cls, data):
        store=cls()
        for u in data.get("users",[]): store.add(UserProfile.from_dict(u))
        return store
