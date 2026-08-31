"""Diagnose network: which hosts/methods actually work from this machine?"""
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

TESTS = [
    ("images.unsplash.com direct", "https://images.unsplash.com/photo-1524492412937-b28074a5d7da?auto=format&fit=crop&w=1200&q=70"),
    ("unsplash.com search page", "https://unsplash.com/s/photos/agra"),
    ("unsplash napi", "https://unsplash.com/napi/search/photos?query=agra&per_page=1"),
    ("en.wikipedia.org summary", "https://en.wikipedia.org/api/rest_v1/page/summary/Agra"),
    ("commons.wikimedia.org api", "https://commons.wikimedia.org/w/api.php?action=query&format=json&meta=siteinfo"),
    ("upload.wikimedia.org", "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e3/Taj_Mahal%2C_Agra%2C_India_edit3.jpg/640px-Taj_Mahal%2C_Agra%2C_India_edit3.jpg"),
    ("pexels.com page", "https://www.pexels.com/search/agra/"),
    ("pixabay.com page", "https://pixabay.com/images/search/agra/"),
]

for name, url in TESTS:
    try:
        req = urllib.request.Request(url, headers={**UA, "Range": "bytes=0-63"})
        with urllib.request.urlopen(req, timeout=12) as r:
            print(f"OK   {name:<28} {r.status} {r.headers.get('Content-Type','')[:30]}")
    except urllib.error.HTTPError as e:
        print(f"FAIL {name:<28} HTTP {e.code}")
    except Exception as e:
        print(f"FAIL {name:<28} {type(e).__name__}: {str(e)[:60]}")

import urllib.error
