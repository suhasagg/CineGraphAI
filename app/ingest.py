import os, argparse, time
import httpx
from app.graph import GraphStore

def person(p): return {'id':str(p['id']),'name':p['name']}
def normalize(m):
    c=m.get('belongs_to_collection'); credits=m.get('credits',{})
    return dict(id=str(m['id']),name=m['title'],description=m.get('overview',''),year=int(m['release_date'][:4]) if m.get('release_date') else None,actors=[person(p) for p in credits.get('cast',[])[:20]],directors=[person(p) for p in credits.get('crew',[]) if p['job']=='Director'],genres=[g['name'] for g in m.get('genres',[])],franchises=[person(c)] if c else [])
def demo():
    def p(i,n): return {'id':i,'name':n}
    return [dict(id=i,name=n,description=d,year=y,actors=[p('keanu','Keanu Reeves')],directors=[p('wachowski','Lana Wachowski'),p('lilly','Lilly Wachowski')] if i=='matrix' else [p('chad','Chad Stahelski')],genres=g,franchises=[p(f,f.title())]) for i,n,d,y,g,f in [('matrix','The Matrix','A hacker discovers a simulated reality.',1999,['Science Fiction','Action'],'matrix collection'),('wick','John Wick','A retired assassin returns to the criminal underworld.',2014,['Action','Thriller'],'john wick collection'),('wick2','John Wick: Chapter 2','An assassin confronts an old obligation.',2017,['Action','Thriller'],'john wick collection')]]
def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--demo',action='store_true'); parser.add_argument('--pages',type=int,default=2); args=parser.parse_args()
    store=GraphStore()
    try:
        store.initialize()
        if args.demo: store.ingest(demo()); return
        with httpx.Client(base_url='https://api.themoviedb.org/3',headers={'Authorization':'Bearer '+os.environ['TMDB_TOKEN']},timeout=30) as client:
            def get(path,**params):
                for attempt in range(5):
                    r=client.get(path,params=params)
                    if r.status_code==429 or r.status_code>=500: time.sleep(min(30,2**attempt)); continue
                    r.raise_for_status(); return r.json()
                raise RuntimeError('TMDB retries exhausted')
            for page in range(1,max(1,min(args.pages,500))+1):
                for m in get('/movie/popular',page=page)['results']:
                    store.ingest([normalize(get(f"/movie/{m['id']}",append_to_response='credits'))])
    finally: store.close()
if __name__=='__main__': main()
