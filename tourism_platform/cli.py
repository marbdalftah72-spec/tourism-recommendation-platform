"""Command-line interface.

Examples:
    python -m tourism_platform list
    python -m tourism_platform search beach
    python -m tourism_platform recommend --user amina --month 10
    python -m tourism_platform itinerary kyoto --days 3
    python -m tourism_platform estimate bali --days 7 --travelers 2
    python -m tourism_platform report kyoto
    python -m tourism_platform stats
    python -m tourism_platform demo
"""
from __future__ import annotations
import argparse, json, sys
from .api import TourismAPI
from .reporting import to_json

def build_parser():
    p=argparse.ArgumentParser(prog="tourism-platform",description="Tourism Recommendation Platform")
    p.add_argument("--state",help="JSON state file to load instead of sample data")
    sub=p.add_subparsers(dest="command",required=True)
    q=sub.add_parser("list",help="List destinations"); q.add_argument("--sort",default="rating",choices=["rating","name","cost","safety","crowd"]); q.add_argument("--limit",type=int)
    q=sub.add_parser("search",help="Search destinations"); q.add_argument("query"); q.add_argument("--limit",type=int,default=10)
    q=sub.add_parser("show",help="Show one destination"); q.add_argument("destination")
    q=sub.add_parser("recommend",help="Recommend for a user"); q.add_argument("--user",default="amina"); q.add_argument("--month",type=int,default=6); q.add_argument("--limit",type=int,default=5); q.add_argument("--markdown",action="store_true")
    q=sub.add_parser("itinerary",help="Build an itinerary"); q.add_argument("destination"); q.add_argument("--days",type=int,default=3); q.add_argument("--pace",default="balanced")
    q=sub.add_parser("estimate",help="Estimate trip cost"); q.add_argument("destination"); q.add_argument("--days",type=int,default=5); q.add_argument("--travelers",type=int,default=2); q.add_argument("--month",type=int,default=6); q.add_argument("--tier",default="standard"); q.add_argument("--currency",default="USD")
    q=sub.add_parser("nearby",help="Nearest destinations"); q.add_argument("destination"); q.add_argument("--limit",type=int,default=5)
    q=sub.add_parser("similar",help="Similar destinations"); q.add_argument("destination"); q.add_argument("--limit",type=int,default=5)
    q=sub.add_parser("report",help="Markdown destination report"); q.add_argument("destination")
    sub.add_parser("stats",help="Platform analytics (JSON)")
    sub.add_parser("users",help="List sample users")
    sub.add_parser("demo",help="Run a short demo")
    q=sub.add_parser("save",help="Save state to JSON"); q.add_argument("path")
    return p

def _print_destinations(rows, out=None):
    for d in rows:
        print(f"{d['id']:<14} {d['name']:<14} {d['country']:<16} rating {d['rating']:.1f}  ${d['avg_cost_per_day']:.0f}/day  {', '.join(d['tags'])}", file=out)

def main(argv=None, out=None):
    out=out or sys.stdout
    args=build_parser().parse_args(argv)
    api=TourismAPI.load(args.state) if args.state else TourismAPI.with_sample_data()
    try:
        if args.command=="list":
            _print_destinations(api.list_destinations(sort_by=args.sort,limit=args.limit)["destinations"], out=out)
        elif args.command=="search":
            rows=api.search(args.query,limit=args.limit)["destinations"]
            _print_destinations(rows, out=out) if rows else print("No matches.",file=out)
        elif args.command=="show":
            print(to_json(api.get_destination(args.destination)),file=out)
        elif args.command=="recommend":
            if args.markdown:
                print(api.recommendations_markdown(args.user,month=args.month,limit=args.limit),file=out)
            else:
                for r in api.recommendations(args.user,month=args.month,limit=args.limit)["recommendations"]:
                    d=r["destination"]
                    print(f"{r['score']:5.1f}  {d['name']}, {d['country']} — {'; '.join(r['reasons'][:3])}",file=out)
        elif args.command=="itinerary":
            print(api.itinerary_markdown(args.destination,days=args.days,pace=args.pace),file=out)
        elif args.command=="estimate":
            est=api.estimate(args.destination,days=args.days,travelers=args.travelers,month=args.month,hotel_tier=args.tier,currency=args.currency)["estimate"]
            print(to_json(est),file=out)
        elif args.command=="nearby":
            for row in api.nearby(args.destination,limit=args.limit)["nearby"]:
                print(f"{row['destination']['name']:<16} {row['distance_km']:>9.1f} km  ~{row['flight_hours']}h flight",file=out)
        elif args.command=="similar":
            for row in api.similar(args.destination,limit=args.limit)["similar"]:
                print(f"{row['similarity']:.3f}  {row['destination']['name']}, {row['destination']['country']}",file=out)
        elif args.command=="report":
            print(api.destination_markdown(args.destination),file=out)
        elif args.command=="stats":
            print(to_json(api.analytics()),file=out)
        elif args.command=="users":
            for u in api.list_users()["users"]:
                print(f"{u['id']:<10} {u['name']:<10} interests: {', '.join(u['interests'])}  budget ${u['daily_budget']:.0f}/day",file=out)
        elif args.command=="save":
            print(to_json(api.save(args.path)),file=out)
        elif args.command=="demo":
            print("== Tourism Recommendation Platform demo ==",file=out)
            print(to_json(api.health()),file=out)
            print("\nTop recommendations for amina in October:",file=out)
            for r in api.recommendations("amina",month=10,limit=3)["recommendations"]:
                print(f"  {r['score']:.1f}  {r['destination']['name']}, {r['destination']['country']}",file=out)
            print("\n"+api.itinerary_markdown("kyoto",days=3),file=out)
            print("Estimate, 5 days in Bali for 2:",file=out)
            print(to_json(api.estimate("bali",days=5,travelers=2,month=7)["estimate"]),file=out)
    except (KeyError,ValueError) as exc:
        print(f"error: {exc}",file=sys.stderr); return 2
    return 0

if __name__=="__main__":
    raise SystemExit(main())
