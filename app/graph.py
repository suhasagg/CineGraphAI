import os
from neo4j import GraphDatabase

SCHEMA = [f'CREATE CONSTRAINT {label.lower()}_id IF NOT EXISTS FOR (n:{label}) REQUIRE n.id IS UNIQUE' for label in ('Movie','Person','Genre','Franchise')]
SCHEMA += ['CREATE FULLTEXT INDEX entertainment_search IF NOT EXISTS FOR (n:Movie|Person|Genre|Franchise) ON EACH [n.name, n.description]']

class GraphStore:
    def __init__(self):
        self.driver = GraphDatabase.driver(os.getenv('NEO4J_URI','bolt://localhost:7687'), auth=(os.getenv('NEO4J_USER','neo4j'),os.environ['NEO4J_PASSWORD']))
    def query(self, cypher, **params):
        records, _, _ = self.driver.execute_query(cypher, parameters_=params, database_='neo4j')
        return [r.data() for r in records]
    def close(self): self.driver.close()
    def initialize(self):
        for q in SCHEMA: self.query(q)
        self.query('CALL db.awaitIndexes(60)')
    def ingest(self, movies):
        self.query('''UNWIND $movies AS row
        MERGE (m:Movie {id:row.id}) SET m.name=row.name,m.description=row.description,m.year=row.year
        WITH m,row
        OPTIONAL MATCH (m)-[old:ACTED_IN|DIRECTED_BY|HAS_GENRE|PART_OF]->() DELETE old
        WITH DISTINCT m,row
        FOREACH (a IN row.actors | MERGE (p:Person {id:a.id}) SET p.name=a.name MERGE (m)-[:ACTED_IN]->(p))
        FOREACH (a IN row.directors | MERGE (p:Person {id:a.id}) SET p.name=a.name MERGE (m)-[:DIRECTED_BY]->(p))
        FOREACH (g IN row.genres | MERGE (n:Genre {id:g}) SET n.name=g MERGE (m)-[:HAS_GENRE]->(n))
        FOREACH (f IN row.franchises | MERGE (n:Franchise {id:f.id}) SET n.name=f.name MERGE (m)-[:PART_OF]->(n))''',movies=movies)
    def search(self, terms):
        # Only alphanumeric tokens enter Lucene; all Cypher inputs parameterized.
        if not terms: return []
        return self.query('''CALL db.index.fulltext.queryNodes('entertainment_search',$q,{limit:25}) YIELD node,score
        RETURN node.id AS id,node.name AS name,labels(node)[0] AS kind,score ORDER BY score DESC LIMIT 15''',q=' OR '.join(terms))
    def expand(self, anchors):
        return self.query('''UNWIND $anchors AS a MATCH (n) WHERE n.id=a.id AND a.kind IN labels(n)
        MATCH (m:Movie)-[:ACTED_IN|DIRECTED_BY|HAS_GENRE|PART_OF*0..2]-(n)
        WITH m,collect(DISTINCT n.name) AS matches, count(DISTINCT n) AS strength
        ORDER BY strength DESC,m.id LIMIT 40
        OPTIONAL MATCH (m)-[r:ACTED_IN|DIRECTED_BY|HAS_GENRE|PART_OF]->(x)
        RETURN m.id AS id,m.name AS name,m.year AS year,m.description AS description,matches,strength,
        collect(DISTINCT {relation:type(r),name:x.name,id:x.id}) AS facts ORDER BY strength DESC,id''',anchors=anchors)
    def browse(self):
        return self.query('MATCH (m:Movie) RETURN m.id AS id,m.name AS name,m.year AS year,m.description AS description, [] AS matches, 0 AS strength, [] AS facts ORDER BY m.year DESC,m.id LIMIT 20')
