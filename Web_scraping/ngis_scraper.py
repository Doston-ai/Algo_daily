"""
open.ngis.uz - O'zbekiston Milliy Geoinformatsion tizimi
Ochiq ma'lumotlar portali scraper

Bu skript quyidagi ma'lumotlarni olishga harakat qiladi:
- Dataset katalogi
- GeoServer WMS/WFS xizmat qatlamlari
- API orqali geo-ma'lumotlar
- Statistik ma'lumotlar

Ishlatish:
    pip install requests beautifulsoup4 lxml pandas
    python ngis_scraper.py
"""

import requests
from bs4 import BeautifulSoup
import json
import pandas as pd
import time
import os
from urllib.parse import urljoin, urlparse

BASE_URL = "https://open.ngis.uz"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "uz-UZ,uz;q=0.9,en-US;q=0.8,en;q=0.7,ru;q=0.6",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
}

session = requests.Session()
session.headers.update(HEADERS)


def get_page(url, params=None, retries=3):
    """URL dan HTML/JSON olish"""
    for attempt in range(retries):
        try:
            resp = session.get(url, params=params, timeout=15)
            resp.raise_for_status()
            return resp
        except requests.HTTPError as e:
            print(f"  [!] HTTP xato {e.response.status_code}: {url}")
            return None
        except requests.RequestException as e:
            print(f"  [!] So'rov xatosi (urinish {attempt+1}/{retries}): {e}")
            time.sleep(2 ** attempt)
    return None


# ─────────────────────────────────────────────
# 1. ASOSIY SAHIFA
# ─────────────────────────────────────────────

def scrape_homepage():
    """Asosiy sahifadagi kategoriyalar, statistikalar va linklar"""
    print("\n[1] Asosiy sahifa tekshirilmoqda...")
    resp = get_page(BASE_URL)
    if not resp:
        print("  Asosiy sahifaga kira olmadi")
        return {}

    soup = BeautifulSoup(resp.text, "lxml")
    data = {
        "title": soup.title.string if soup.title else "",
        "categories": [],
        "stats": [],
        "links": [],
    }

    # Navigatsiya linklarini yig'ish
    for a in soup.find_all("a", href=True):
        href = a["href"]
        text = a.get_text(strip=True)
        if href.startswith("/") or BASE_URL in href:
            full = urljoin(BASE_URL, href)
            if text and full not in data["links"]:
                data["links"].append({"text": text, "url": full})

    # Statistika kartochkalari (raqamlar)
    for el in soup.find_all(class_=lambda c: c and any(
            k in c for k in ["stat", "count", "number", "counter"])):
        data["stats"].append(el.get_text(strip=True))

    print(f"  Topildi: {len(data['links'])} link, {len(data['stats'])} statistika")
    return data


# ─────────────────────────────────────────────
# 2. CKAN API (agar portal CKAN asosida bo'lsa)
# ─────────────────────────────────────────────

def scrape_ckan_api():
    """CKAN ochiq ma'lumotlar portali API"""
    print("\n[2] CKAN API tekshirilmoqda...")
    results = {}

    endpoints = {
        "packages": f"{BASE_URL}/api/3/action/package_list",
        "groups": f"{BASE_URL}/api/3/action/group_list",
        "organizations": f"{BASE_URL}/api/3/action/organization_list",
        "tags": f"{BASE_URL}/api/3/action/tag_list",
        "site_stats": f"{BASE_URL}/api/3/action/site_statistics",
    }

    for name, url in endpoints.items():
        resp = get_page(url)
        if resp and resp.headers.get("content-type", "").startswith("application/json"):
            try:
                data = resp.json()
                if data.get("success"):
                    results[name] = data.get("result", [])
                    count = len(results[name]) if isinstance(results[name], list) else "N/A"
                    print(f"  [+] {name}: {count} ta yozuv")
            except json.JSONDecodeError:
                pass

    return results


def get_ckan_dataset_details(package_names, limit=10):
    """Har bir CKAN dataset haqida batafsil ma'lumot"""
    print(f"\n  Dataset tafsilotlari ({min(limit, len(package_names))} ta)...")
    details = []

    for name in package_names[:limit]:
        url = f"{BASE_URL}/api/3/action/package_show"
        resp = get_page(url, params={"id": name})
        if resp:
            try:
                data = resp.json()
                if data.get("success"):
                    pkg = data["result"]
                    details.append({
                        "id": pkg.get("id"),
                        "name": pkg.get("name"),
                        "title": pkg.get("title"),
                        "notes": pkg.get("notes", "")[:200],
                        "tags": [t["name"] for t in pkg.get("tags", [])],
                        "resources": [
                            {
                                "name": r.get("name"),
                                "format": r.get("format"),
                                "url": r.get("url"),
                            }
                            for r in pkg.get("resources", [])
                        ],
                        "organization": pkg.get("organization", {}).get("title"),
                        "created": pkg.get("metadata_created"),
                        "modified": pkg.get("metadata_modified"),
                    })
                    print(f"    - {pkg.get('title', name)}")
            except json.JSONDecodeError:
                pass
        time.sleep(0.3)

    return details


# ─────────────────────────────────────────────
# 3. GeoServer WMS/WFS (geofazoviy ma'lumotlar)
# ─────────────────────────────────────────────

def scrape_geoserver():
    """GeoServer WMS/WFS xizmatlarini aniqlash"""
    print("\n[3] GeoServer tekshirilmoqda...")
    results = {}

    geoserver_paths = [
        "/geoserver/wms",
        "/geoserver/wfs",
        "/geoserver/ows",
        "/wms",
        "/wfs",
        "/ows",
    ]

    for path in geoserver_paths:
        url = BASE_URL + path
        resp = get_page(url, params={
            "service": "WMS",
            "request": "GetCapabilities",
            "version": "1.3.0",
        })
        if resp and resp.status_code == 200:
            if "WMS_Capabilities" in resp.text or "WMT_MS_Capabilities" in resp.text:
                print(f"  [+] WMS topildi: {url}")
                results["wms_url"] = url
                layers = parse_wms_layers(resp.text)
                results["layers"] = layers
                print(f"      {len(layers)} ta qatlam")
                break

    # WFS
    for path in geoserver_paths:
        url = BASE_URL + path
        resp = get_page(url, params={
            "service": "WFS",
            "request": "GetCapabilities",
            "version": "2.0.0",
        })
        if resp and resp.status_code == 200:
            if "WFS_Capabilities" in resp.text or "FeatureTypeList" in resp.text:
                print(f"  [+] WFS topildi: {url}")
                results["wfs_url"] = url
                break

    return results


def parse_wms_layers(xml_text):
    """WMS GetCapabilities javobidan qatlamlarni ajratish"""
    soup = BeautifulSoup(xml_text, "lxml-xml")
    layers = []
    for layer in soup.find_all("Layer"):
        name = layer.find("Name")
        title = layer.find("Title")
        abstract = layer.find("Abstract")
        if name:
            layers.append({
                "name": name.text,
                "title": title.text if title else "",
                "abstract": abstract.text[:150] if abstract else "",
            })
    return layers


# ─────────────────────────────────────────────
# 4. DATASET SAHIFALARI (HTML scraping)
# ─────────────────────────────────────────────

def scrape_datasets_page():
    """Dataset katalog sahifasini HTML orqali scraping"""
    print("\n[4] Dataset sahifasi tekshirilmoqda...")
    datasets = []

    candidate_urls = [
        f"{BASE_URL}/datasets",
        f"{BASE_URL}/dataset",
        f"{BASE_URL}/data",
        f"{BASE_URL}/catalog",
        f"{BASE_URL}/open-data",
    ]

    for url in candidate_urls:
        resp = get_page(url)
        if not resp or resp.status_code != 200:
            continue

        soup = BeautifulSoup(resp.text, "lxml")
        print(f"  [+] Sahifa ochildi: {url}")

        # Dataset kartochkalarini qidirish
        for card in soup.find_all(
            class_=lambda c: c and any(
                k in c for k in ["dataset", "card", "item", "resource", "package"]
            )
        ):
            title_el = card.find(["h2", "h3", "h4", "a"])
            desc_el = card.find("p")
            link_el = card.find("a", href=True)

            if title_el:
                datasets.append({
                    "title": title_el.get_text(strip=True),
                    "description": desc_el.get_text(strip=True) if desc_el else "",
                    "url": urljoin(BASE_URL, link_el["href"]) if link_el else "",
                })

        if datasets:
            print(f"  {len(datasets)} ta dataset topildi")
            break

    return datasets


# ─────────────────────────────────────────────
# 5. REST API ENDPOINTLAR
# ─────────────────────────────────────────────

def probe_api_endpoints():
    """Keng tarqalgan API endpointlarni tekshirish"""
    print("\n[5] API endpointlar tekshirilmoqda...")
    working = []

    endpoints = [
        "/api/",
        "/api/v1/",
        "/api/v2/",
        "/api/datasets/",
        "/api/resources/",
        "/api/layers/",
        "/api/maps/",
        "/api/categories/",
        "/api/tags/",
        "/api/regions/",
        "/api/districts/",
        "/api/organizations/",
        "/api/statistics/",
        "/geoapi/",
        "/spatial/api/",
    ]

    for path in endpoints:
        url = BASE_URL + path
        resp = get_page(url)
        if resp and resp.status_code == 200:
            ctype = resp.headers.get("content-type", "")
            if "json" in ctype or "xml" in ctype:
                working.append({
                    "url": url,
                    "content_type": ctype,
                    "size": len(resp.content),
                })
                print(f"  [+] {path} ({ctype[:40]})")

    return working


# ─────────────────────────────────────────────
# 6. NATIJALARNI SAQLASH
# ─────────────────────────────────────────────

def save_results(all_data, output_dir="ngis_data"):
    """Natijalarni JSON va CSV ko'rinishida saqlash"""
    os.makedirs(output_dir, exist_ok=True)

    # Umumiy natija JSON
    with open(f"{output_dir}/results.json", "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)
    print(f"\n  Saqlandi: {output_dir}/results.json")

    # CKAN packagelar CSV
    if all_data.get("ckan", {}).get("packages"):
        pkgs = all_data["ckan"]["packages"]
        if isinstance(pkgs, list) and pkgs:
            df = pd.DataFrame(
                pkgs if isinstance(pkgs[0], dict) else [{"name": p} for p in pkgs]
            )
            df.to_csv(f"{output_dir}/datasets.csv", index=False, encoding="utf-8-sig")
            print(f"  Saqlandi: {output_dir}/datasets.csv")

    # Dataset tafsilotlari CSV
    if all_data.get("ckan_details"):
        rows = []
        for d in all_data["ckan_details"]:
            for r in d.get("resources", [{}]):
                rows.append({
                    "dataset_title": d.get("title"),
                    "dataset_org": d.get("organization"),
                    "dataset_created": d.get("created"),
                    "resource_name": r.get("name"),
                    "resource_format": r.get("format"),
                    "resource_url": r.get("url"),
                })
        if rows:
            pd.DataFrame(rows).to_csv(
                f"{output_dir}/resources.csv", index=False, encoding="utf-8-sig"
            )
            print(f"  Saqlandi: {output_dir}/resources.csv")

    # GeoServer qatlamlari CSV
    if all_data.get("geoserver", {}).get("layers"):
        pd.DataFrame(all_data["geoserver"]["layers"]).to_csv(
            f"{output_dir}/gis_layers.csv", index=False, encoding="utf-8-sig"
        )
        print(f"  Saqlandi: {output_dir}/gis_layers.csv")


# ─────────────────────────────────────────────
# ASOSIY FUNKSIYA
# ─────────────────────────────────────────────

def main():
    print("=" * 60)
    print("  open.ngis.uz - Ma'lumot yig'ish")
    print("=" * 60)

    all_data = {}

    # 1. Asosiy sahifa
    all_data["homepage"] = scrape_homepage()

    # 2. CKAN API
    ckan = scrape_ckan_api()
    all_data["ckan"] = ckan

    if ckan.get("packages"):
        all_data["ckan_details"] = get_ckan_dataset_details(
            ckan["packages"], limit=20
        )

    # 3. GeoServer
    all_data["geoserver"] = scrape_geoserver()

    # 4. HTML dataset sahifasi
    all_data["html_datasets"] = scrape_datasets_page()

    # 5. API endpointlar
    all_data["api_endpoints"] = probe_api_endpoints()

    # 6. Natijalarni saqlash
    print("\n[6] Natijalar saqlanmoqda...")
    save_results(all_data)

    # Xulosa
    print("\n" + "=" * 60)
    print("  XULOSA")
    print("=" * 60)
    print(f"  Homepage linklari  : {len(all_data['homepage'].get('links', []))}")
    print(f"  CKAN datasetlar    : {len(all_data['ckan'].get('packages', []))}")
    print(f"  CKAN tashkilotlar  : {len(all_data['ckan'].get('organizations', []))}")
    print(f"  GeoServer qatlamlari: {len(all_data['geoserver'].get('layers', []))}")
    print(f"  HTML datasetlar    : {len(all_data['html_datasets'])}")
    print(f"  Ishlaydigan APIlar : {len(all_data['api_endpoints'])}")
    print("=" * 60)


if __name__ == "__main__":
    main()
