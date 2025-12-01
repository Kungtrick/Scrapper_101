from fastapi import FastAPI
from pydantic import BaseModel
import requests
from bs4 import BeautifulSoup

app = FastAPI()

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

class ScrapeRequest(BaseModel):
    url: str

def get_soup(url):
    res = requests.get(url, headers=HEADERS)
    res.raise_for_status()
    return BeautifulSoup(res.text, "lxml")

def scrape_product_details(product_url):
    soup = get_soup(product_url)

    product_name = soup.select_one("h1.-fs20")
    product_name = product_name.get_text(strip=True) if product_name else None

    brand = soup.select_one("div.-pvxs a._more")
    brand = brand.get_text(strip=True) if brand else None

    category = " > ".join([a.get_text(strip=True) for a in soup.select("div.brcbs a.cbs")])

    image_tag = soup.select_one("a.itm img")
    image_url = image_tag.get("data-src") or image_tag.get("src") if image_tag else None

    tag = soup.select_one("div.-df.-i-ctr.-pts a.bdg")
    tag = tag.get_text(strip=True) if tag else None

    sku = None
    for li in soup.select("li"):
        if "SKU" in li.get_text():
            sku = li.get_text(strip=True).replace("SKU:", "").strip()
            break

    seller = soup.select_one("p.-m.-pbs")
    seller = seller.get_text(strip=True) if seller else None

    return {
        "category_path": category,
        "product_name": product_name,
        "brand": brand,
        "image_url": image_url,
        "tag": tag,
        "sku": sku,
        "seller_name": seller,
    }

@app.post("/scrape")
def scrape_api(request: ScrapeRequest):
    return scrape_product_details(request.url)
