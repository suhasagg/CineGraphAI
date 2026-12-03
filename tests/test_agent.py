from app.agent import tokens, rank, render, build_agent
from app.ingest import demo

def test_tokens(): assert tokens('Movies starring Keanu Reeves')==['keanu','reeves']
def test_rank():
    rows=[{'id':'1','name':'Other','strength':0},{'id':'2','name':'Matrix','strength':1}]
    assert rank(rows,'Matrix')[0]['id']=='2'
def test_empty(): assert 'No matching' in render([])
def test_demo(): assert len(demo())==3
class Fake:
    def search(self,terms): return [{'id':'keanu','kind':'Person','name':'Keanu Reeves'}]
    def expand(self,anchors): return [{'id':'matrix','name':'The Matrix','year':1999,'facts':[],'strength':1}]
def test_workflow(monkeypatch):
    monkeypatch.delenv('OPENAI_API_KEY',raising=False)
    result=build_agent(Fake()).invoke({'question':'Keanu Reeves'})
    assert '[movie:matrix]' in result['answer']
