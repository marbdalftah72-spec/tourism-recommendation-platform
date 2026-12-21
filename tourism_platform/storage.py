"""JSON persistence for the whole platform state."""
from __future__ import annotations
import json, os, tempfile

SCHEMA_VERSION = 1

def state_to_dict(catalog, users, reviews, bookings):
    return {"schema_version":SCHEMA_VERSION,
            "catalog":catalog.to_dict(),"users":users.to_dict(),
            "reviews":reviews.to_dict(),"bookings":bookings.to_dict()}

def save_state(path, catalog, users, reviews, bookings):
    data=state_to_dict(catalog,users,reviews,bookings)
    directory=os.path.dirname(os.path.abspath(path))
    os.makedirs(directory,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=directory,suffix=".tmp")
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as fh:
            json.dump(data,fh,indent=2,ensure_ascii=False,sort_keys=True)
        os.replace(tmp,path)
    except BaseException:
        if os.path.exists(tmp): os.unlink(tmp)
        raise
    return path

def load_state(path):
    from .catalog import Catalog
    from .users import UserStore
    from .reviews import ReviewStore
    from .booking import BookingStore
    with open(path,encoding="utf-8") as fh:
        data=json.load(fh)
    if data.get("schema_version")!=SCHEMA_VERSION:
        raise ValueError(f"unsupported schema_version: {data.get('schema_version')!r}")
    catalog=Catalog.from_dict(data.get("catalog",{}))
    users=UserStore.from_dict(data.get("users",{}))
    reviews=ReviewStore.from_dict(data.get("reviews",{}))
    bookings=BookingStore.from_dict(data.get("bookings",{}),catalog=catalog)
    return catalog,users,reviews,bookings

def export_catalog_json(catalog, path):
    with open(path,"w",encoding="utf-8") as fh:
        json.dump(catalog.to_dict(),fh,indent=2,ensure_ascii=False)
    return path
