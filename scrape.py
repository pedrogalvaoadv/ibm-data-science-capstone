"""Extract launch rows from the archived Wikipedia page, preserving raw cell values."""
from pathlib import Path
import requests
from bs4 import BeautifulSoup
import pandas as pd
URL='https://en.wikipedia.org/w/index.php?title=List_of_Falcon_9_and_Falcon_Heavy_launches&oldid=1027686922'
P=Path(__file__).parent
response=requests.get(URL,headers={'User-Agent':'Capstone study project (educational analysis)'},timeout=45)
response.raise_for_status()
soup=BeautifulSoup(response.text,'html.parser')
print(soup.title)
records=[]
for table in soup.select('table.wikitable'):
 for row in table.find_all('tr'):
  head=row.find('th')
  cells=row.find_all('td')
  if head is None or not head.get_text(strip=True).isdigit() or len(cells)<9:continue
  values=[c.get_text(' ',strip=True) for c in cells[:9]]
  records.append([head.get_text(strip=True)]+values)
if not records:raise ValueError('No historical launch rows extracted.')
df=pd.DataFrame(records,columns=['Flight No.','Date and time','Booster version','Launch site','Payload','Payload mass','Orbit','Customer','Launch outcome','Booster landing'])
df.to_csv(P/'scraped_launch_history.csv',index=False)
print(df.head().to_string(index=False))
