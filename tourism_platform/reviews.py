"""Reviews: storage, aggregation and simple sentiment signals."""
from __future__ import annotations
from collections import Counter
from statistics import mean, median
from .models import Review

POSITIVE={"amazing","beautiful","great","excellent","loved","wonderful","fantastic","clean","friendly","stunning","perfect","recommend"}
NEGATIVE={"bad","dirty","crowded","expensive","rude","terrible","awful","disappointing","unsafe","boring","overpriced"}

def sentiment_score(text):
    words={w.strip(".,!?;:").lower() for w in str(text).split()}
    pos=len(words & POSITIVE); neg=len(words & NEGATIVE)
    if pos==neg==0: return 0.0
    return round((pos-neg)/(pos+neg),3)

def sentiment_label(text):
    s=sentiment_score(text)
    return "positive" if s>0.2 else "negative" if s<-0.2 else "neutral"

class ReviewStore:
    def __init__(self): self.reviews={}
    def add(self, review):
        if review.id in self.reviews: raise ValueError(f"duplicate review id: {review.id}")
        self.reviews[review.id]=review; return review
    def get(self, review_id):
        try: return self.reviews[review_id]
        except KeyError: raise KeyError(f"unknown review: {review_id}") from None
    def for_destination(self, destination_id):
        return sorted([r for r in self.reviews.values() if r.destination_id==destination_id],
                      key=lambda r:(-r.helpful_votes,-r.rating))
    def by_user(self, user_id):
        return [r for r in self.reviews.values() if r.user_id==user_id]
    def vote_helpful(self, review_id):
        r=self.get(review_id); r.helpful_votes+=1; return r
    def summary(self, destination_id):
        rows=self.for_destination(destination_id)
        if not rows:
            return {"destination_id":destination_id,"count":0,"average":0.0,"median":0.0,
                    "distribution":{},"sentiment":"neutral","top_review":None}
        ratings=[r.rating for r in rows]
        dist=Counter(int(round(r)) for r in ratings)
        sentiments=[sentiment_score(r.title+" "+r.body) for r in rows]
        avg_sent=mean(sentiments)
        return {"destination_id":destination_id,"count":len(rows),
                "average":round(mean(ratings),2),"median":round(float(median(ratings)),2),
                "distribution":{str(k):dist.get(k,0) for k in range(1,6)},
                "sentiment":"positive" if avg_sent>0.2 else "negative" if avg_sent<-0.2 else "neutral",
                "top_review":rows[0].to_dict()}
    def best_reviewed(self, limit=5, min_reviews=1):
        dest_ids={r.destination_id for r in self.reviews.values()}
        rows=[self.summary(d) for d in dest_ids]
        rows=[r for r in rows if r["count"]>=min_reviews]
        rows.sort(key=lambda r:(-r["average"],-r["count"]))
        return rows[:limit]
    def to_dict(self): return {"reviews":[r.to_dict() for r in self.reviews.values()]}
    @classmethod
    def from_dict(cls,data):
        store=cls()
        for r in data.get("reviews",[]): store.add(Review.from_dict(r))
        return store
