"""Built-in sample catalog so the platform runs out of the box."""
from __future__ import annotations
from .catalog import Catalog
from .models import Destination, Attraction, Hotel, Activity, UserProfile, Review
from .users import UserStore
from .reviews import ReviewStore

DESTINATIONS = [
    # id, name, country, region, lat, lon, tags, climate, best, cost, rating, safety, langs, crowd
    ("kyoto","Kyoto","Japan","Asia",35.01,135.77,("culture","history","food","temples"),"temperate",(3,4,10,11),140,4.8,4.9,("japanese","english"),3.8),
    ("lisbon","Lisbon","Portugal","Europe",38.72,-9.14,("culture","food","coast","history"),"mediterranean",(4,5,6,9,10),95,4.7,4.6,("portuguese","english"),3.2),
    ("marrakech","Marrakech","Morocco","Africa",31.63,-7.99,("culture","food","history","markets"),"arid",(3,4,10,11),55,4.4,3.9,("arabic","french","english"),3.6),
    ("reykjavik","Reykjavik","Iceland","Europe",64.15,-21.94,("nature","adventure","waterfalls","aurora"),"polar",(6,7,8,9),210,4.7,4.9,("icelandic","english"),2.4),
    ("bali","Bali","Indonesia","Asia",-8.41,115.19,("beach","nature","wellness","culture"),"tropical",(4,5,6,7,8,9),50,4.6,4.1,("indonesian","english"),4.0),
    ("cusco","Cusco","Peru","South America",-13.53,-71.97,("history","adventure","mountains","culture"),"temperate",(5,6,7,8,9),60,4.6,3.8,("spanish","english"),3.4),
    ("cape-town","Cape Town","South Africa","Africa",-33.92,18.42,("nature","coast","adventure","food"),"mediterranean",(11,12,1,2,3),85,4.6,3.5,("english","afrikaans"),3.0),
    ("banff","Banff","Canada","North America",51.18,-115.57,("mountains","nature","adventure","wildlife"),"alpine",(6,7,8,12,1,2),180,4.8,4.9,("english","french"),3.1),
    ("petra","Petra","Jordan","Asia",30.33,35.44,("history","culture","desert","adventure"),"arid",(3,4,5,10,11),80,4.7,4.2,("arabic","english"),2.8),
    ("hanoi","Hanoi","Vietnam","Asia",21.03,105.85,("food","culture","history","markets"),"monsoon",(10,11,12,1,2,3),45,4.5,4.0,("vietnamese","english"),4.2),
    ("santorini","Santorini","Greece","Europe",36.39,25.46,("beach","coast","food","romance"),"mediterranean",(5,6,9,10),190,4.6,4.7,("greek","english"),4.5),
    ("queenstown","Queenstown","New Zealand","Oceania",-45.03,168.66,("adventure","mountains","nature","water"),"temperate",(12,1,2,3,6,7,8),170,4.8,4.9,("english",),2.9),
    ("cairo","Cairo","Egypt","Africa",30.04,31.24,("history","culture","food","markets"),"arid",(10,11,12,1,2,3),50,4.3,3.6,("arabic","english"),4.4),
    ("tallinn","Tallinn","Estonia","Europe",59.44,24.75,("history","culture","coast"),"continental",(6,7,8),90,4.6,4.8,("estonian","english"),2.2),
]

def build_sample_catalog():
    cat = Catalog()
    for row in DESTINATIONS:
        did,name,country,region,lat,lon,tags,climate,best,cost,rating,safety,langs,crowd = row
        cat.add_destination(Destination(
            id=did,name=name,country=country,region=region,latitude=lat,longitude=lon,
            tags=tags,climate=climate,best_months=best,avg_cost_per_day=cost,rating=rating,
            safety=safety,languages=langs,crowd_level=crowd,
            description=f"{name} in {country}: known for {', '.join(tags)}."))
    extras = {
        "kyoto": [("Fushimi Inari Shrine","culture",4.9,3,0),("Arashiyama Bamboo Grove","nature",4.7,2,0),("Nijo Castle","history",4.6,2,8)],
        "lisbon": [("Belem Tower","history",4.6,1.5,10),("Alfama Old Town","culture",4.7,3,0),("Tram 28 Ride","culture",4.4,1,4)],
        "bali": [("Uluwatu Temple","culture",4.7,2,5),("Tegallalang Terraces","nature",4.6,2,3),("Seminyak Beach","water",4.5,3,0)],
        "cairo": [("Pyramids of Giza","history",4.9,4,25),("Egyptian Museum","history",4.7,3,12),("Khan el-Khalili","culture",4.5,2,0)],
        "banff": [("Lake Louise","nature",4.9,3,0),("Banff Gondola","adventure",4.7,2,45),("Moraine Lake","nature",4.9,2,0)],
        "petra": [("The Treasury","history",4.9,3,70),("Monastery Trail","adventure",4.8,4,0),("Siq Canyon Walk","nature",4.8,1.5,0)],
    }
    for dest_id, items in extras.items():
        for i,(name,catg,rating,hours,cost) in enumerate(items,1):
            cat.add_attraction(Attraction(id=f"{dest_id}-attr-{i}",destination_id=dest_id,name=name,
                category=catg,rating=rating,duration_hours=hours,ticket_cost=cost,tags=(catg,)))
            cat.add_activity(Activity(id=f"{dest_id}-act-{i}",destination_id=dest_id,
                name=f"Guided visit: {name}",category=catg,duration_hours=hours+0.5,
                cost=cost+20,rating=min(5.0,rating),tags=(catg,"guided")))
    # generic hotel + activity for every destination
    for d in list(cat.destinations.values()):
        cat.add_hotel(Hotel(id=f"{d.id}-hotel-standard",destination_id=d.id,name=f"{d.name} Central Hotel",
            tier="standard",nightly_rate=round(d.avg_cost_per_day*0.8,2),rating=4.3,capacity=40,
            amenities=("wifi","breakfast"),distance_km_center=0.8))
        cat.add_hotel(Hotel(id=f"{d.id}-hotel-budget",destination_id=d.id,name=f"{d.name} Budget Stay",
            tier="budget",nightly_rate=round(d.avg_cost_per_day*0.4,2),rating=3.9,capacity=60,
            amenities=("wifi",),distance_km_center=2.5))
        if not cat.activities_for(d.id):
            cat.add_activity(Activity(id=f"{d.id}-act-1",destination_id=d.id,name=f"{d.name} Highlights Tour",
                category="culture",duration_hours=4,cost=35,rating=4.5,tags=("culture","guided")))
            cat.add_attraction(Attraction(id=f"{d.id}-attr-1",destination_id=d.id,name=f"{d.name} Old Town",
                category="history",rating=4.5,duration_hours=2,ticket_cost=0,tags=("history",)))
    return cat

def build_sample_users():
    store = UserStore()
    store.add(UserProfile(id="amina",name="Amina",email="amina@example.com",home_country="Egypt",
        interests=("history","culture","food"),preferred_climates=("mediterranean","arid"),
        languages=("arabic","english"),travel_style="cultural",daily_budget=120,max_crowd=4.0,min_safety=3.5))
    store.add(UserProfile(id="lucas",name="Lucas",email="lucas@example.com",home_country="Brazil",
        interests=("adventure","mountains","nature"),preferred_climates=("alpine","temperate"),
        languages=("portuguese","english"),travel_style="adventure",daily_budget=220,max_crowd=3.0,min_safety=4.0))
    store.add(UserProfile(id="mei",name="Mei",email="mei@example.com",home_country="Singapore",
        interests=("beach","wellness","food"),preferred_climates=("tropical",),
        languages=("english",),travel_style="relaxed",daily_budget=90,max_crowd=3.5,min_safety=3.8))
    return store

def build_sample_reviews():
    store = ReviewStore()
    rows=[
        ("rev-1","kyoto","amina",5,"Beautiful temples","Amazing and beautiful, friendly people, loved the food",24,4),
        ("rev-2","kyoto","lucas",4,"Great but crowded","Great culture but crowded in peak weeks",9,4),
        ("rev-3","bali","mei",5,"Perfect beach break","Stunning beach, wonderful wellness, clean and friendly",18,7),
        ("rev-4","cairo","amina",4,"Incredible history","Amazing history, markets are great, a bit crowded",12,11),
        ("rev-5","banff","lucas",5,"Stunning mountains","Excellent trails, beautiful lakes, perfect adventure",21,7),
        ("rev-6","santorini","mei",3,"Pretty but expensive","Beautiful views but expensive and crowded",7,8),
    ]
    for rid,dest,user,rating,title,body,votes,month in rows:
        store.add(Review(id=rid,destination_id=dest,user_id=user,rating=rating,title=title,body=body,helpful_votes=votes,month_visited=month))
    return store
