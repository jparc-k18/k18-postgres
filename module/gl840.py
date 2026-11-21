import requests
from bs4 import BeautifulSoup

ip=192.168.30.155

r=requests.get(f"http://{ip}/digital.cgi?chg=0")
r.encoding='utf-8'

soup = BeautifulSoup(r.text, "html.parser")
rows=soup.find_all("tr")

data = {}

for row in rows:
  cols=row.find_all("td")
  cols=[c.get_text(strip=True) for c in cols]
