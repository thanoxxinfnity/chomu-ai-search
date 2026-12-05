from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from ddgs import DDGS
import httpx
from bs4 import BeautifulSoup

app = FastAPI(title="Chomu AI Browser Search")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"status": "online", "engine": "Chomu AI Search API"}

@app.get("/search")
def web_search(q: str = Query(..., description="Search query"), max_results: int = 5):
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(q, max_results=max_results))
        return {"ok": True, "query": q, "results": results}
    except Exception as e:
        return {"ok": False, "error": str(e)}

@app.get("/read")
async def read_page(url: str = Query(..., description="Webpage URL to extract text")):
    try:
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
            res = await client.get(url, headers={"User-Agent": "Mozilla/5.0"})
            soup = BeautifulSoup(res.text, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header"]):
                tag.decompose()
            text = " ".join(soup.stripped_strings)
            return {"ok": True, "url": url, "content": text[:8000]}
    except Exception as e:
        return {"ok": False, "error": str(e)}
