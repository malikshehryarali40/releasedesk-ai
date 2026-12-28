import os
from pathlib import Path
import sys
import pytest
from fastapi.testclient import TestClient
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from main import app, store

@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("ENABLE_GEMINI","false")
    monkeypatch.delenv("ADMIN_KEY",raising=False)
    with TestClient(app) as c:
        yield c

def test_health(client):
    r=client.get("/health")
    assert r.status_code==200 and r.json()["chunks"]==16 and r.json()["documents"]==4

def test_home(client):
    assert client.get("/").json()["product"]=="ReleaseDesk AI"
    assert client.get("/docs").status_code==200

def test_documents(client):
    assert {d["title"] for d in client.get("/documents").json()}=={"release-policy","incident-policy","security-policy","support-policy"}

@pytest.mark.parametrize("q,section,word", [
    ("When should we roll back a release?","Rollback conditions","2%"),
    ("What is the P1 acknowledgement time?","P1 incident response","15 minutes"),
    ("Where should we store API keys?","Secret handling","secret manager"),
    ("How do we handle scope changes?","Scope change requests","client approval"),
    ("What is the postmortem deadline?","Postmortem deadline","three business days"),
])
def test_grounded(client,q,section,word):
    d=client.post("/ask",json={"question":q}).json()
    assert d["status"]=="answered" and d["sources"][0]["section"]==section
    assert word in d["answer"] and d["answer"]==d["sources"][0]["text"]

@pytest.mark.parametrize("q", ["What is the weather in Lahore?","Tell me the annual salary", "What is the API key itself?"])
def test_abstain(client,q):
    d=client.post("/ask",json={"question":q}).json()
    assert d["status"]=="not_found" and d["sources"]==[]

@pytest.mark.parametrize("body",[{},{"question":"hi"},{"question":"   "},{"question":"123"},{"question":"x"*501},{"question":"valid","top_k":0},{"question":"valid","top_k":6},{"question":"valid","extra":"no"}])
def test_validation(client,body):
    assert client.post("/ask",json=body).status_code==422

def test_public_write_disabled(client):
    assert client.post("/documents",json={"title":"bad","text":"This is not an approved document."}).status_code==403
    assert client.delete("/documents/release-policy").status_code==403

def test_admin_roundtrip(client,monkeypatch):
    monkeypatch.setenv("ADMIN_KEY","test-admin-only")
    data={"title":"warranty","text":"Hardware warranty covers replacement for six months after purchase."}
    assert client.post("/documents",json=data).status_code==401
    h={"X-Admin-Key":"test-admin-only"}
    assert client.post("/documents",json=data,headers=h).status_code==201
    r=client.post("/ask",json={"question":"What does the hardware warranty cover?"})
    assert "six months" in r.json()["answer"]
    assert client.delete("/documents/warranty",headers=h).status_code==200
    assert client.delete("/documents/warranty",headers=h).status_code==404

def test_upload(client,monkeypatch):
    monkeypatch.setenv("ADMIN_KEY","test-admin-only")
    h={"X-Admin-Key":"test-admin-only"}
    assert client.post("/upload",files={"file":("photo.jpg",b"fake")},headers=h).status_code==400
    assert client.post("/upload",files={"file":("invalid.pdf",b"not pdf")},headers=h).status_code==400
    assert client.post("/upload",files={"file":("large.txt",b"x"*2_000_001)},headers=h).status_code==413
    assert client.post("/upload",files={"file":("hours.txt",b"The pickup desk opens at 10 AM Monday to Saturday.")},headers=h).status_code==201

def test_provider_failure(client,monkeypatch):
    monkeypatch.setenv("ENABLE_GEMINI","true")
    monkeypatch.setattr(store,"generate",lambda *_: (_ for _ in ()).throw(RuntimeError("secret debug")))
    r=client.post("/ask",json={"question":"When should we roll back a release?"})
    assert r.status_code==502 and "secret debug" not in r.text

def test_cors(client):
    r=client.options("/ask",headers={"Origin":"https://example.com","Access-Control-Request-Method":"POST","Access-Control-Request-Headers":"content-type"})
    assert r.status_code==200 and r.headers["access-control-allow-origin"]=="*"
