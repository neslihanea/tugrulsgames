import requests
from bs4 import BeautifulSoup
import json
import re

teams = {
    "Inter Miami CF": "https://www.transfermarkt.com/inter-miami-cf/kader/verein/69261",
    "Chicago Fire FC": "https://www.transfermarkt.com/chicago-fire-fc/kader/verein/432",
    "Orlando City SC": "https://www.transfermarkt.com/orlando-city-sc/kader/verein/45604",
    "New York Red Bulls": "https://www.transfermarkt.com/new-york-red-bulls/kader/verein/623",
    "Los Angeles Galaxy": "https://www.transfermarkt.com/los-angeles-galaxy/kader/verein/1061",
    "Los Angeles FC": "https://www.transfermarkt.com/los-angeles-fc/kader/verein/51828",
    "Austin FC": "https://www.transfermarkt.com/austin-fc/kader/verein/73707",
    "FC Dallas": "https://www.transfermarkt.com/fc-dallas/kader/verein/8816",
    "Real Salt Lake": "https://www.transfermarkt.com/real-salt-lake-city/kader/verein/6643"
}

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def parse_market_value(mv_str):
    if not mv_str or mv_str == '-': return 0
    mv_str = mv_str.replace('€', '').strip()
    multiplier = 1
    if 'm' in mv_str:
        multiplier = 1000000
        mv_str = mv_str.replace('m', '')
    elif 'k' in mv_str:
        multiplier = 1000
        mv_str = mv_str.replace('k', '')
    try:
        return int(float(mv_str) * multiplier)
    except:
        return 0

all_teams_data = {}

for team_name, url in teams.items():
    print(f"Fetching {team_name}...")
    try:
        res = requests.get(url, headers=headers)
        if res.status_code != 200:
            print(f"Failed to fetch {team_name}, status code: {res.status_code}")
            continue
            
        soup = BeautifulSoup(res.text, 'html.parser')
        players_data = []
        
        table = soup.select_one('table.items')
        if not table:
            print(f"No table found for {team_name}")
            continue
            
        rows = table.select('tbody > tr')
        for row in rows:
            tds = row.find_all('td')
            if len(tds) < 6: continue
            
            # Name and Photo
            img_tag = row.select_one('img.bilderrahmen-fixed')
            if not img_tag:
                continue
                
            name = img_tag.get('alt', img_tag.get('title', '')).strip()
            photo = img_tag.get('data-src', img_tag.get('src', ''))
            
            # Age
            age_text = tds[2].text.strip()
            age_match = re.search(r'\((\d+)\)', age_text)
            age = int(age_match.group(1)) if age_match else 0
            
            # Country
            nat_img = tds[3].select_one('img.flaggenrahmen')
            country = nat_img.get('title', '') if nat_img else ''
            
            # Market Value
            mv_td = row.select_one('td.hauptlink.rechts, td.rechts.hauptlink')
            if not mv_td:
                mv_td = row.find('td', class_='rechts hauptlink')
            
            mv_text = mv_td.text.strip() if mv_td else ''
            mv = parse_market_value(mv_text)
            
            # Position
            pos = "Unknown"
            inline_table = row.select_one('table.inline-table')
            if inline_table:
                trs = inline_table.find_all('tr')
                if len(trs) > 1:
                    pos = trs[1].text.strip()
            
            players_data.append({
                "name": name,
                "photo": photo,
                "age": age,
                "country": country,
                "marketValue": mv,
                "position": pos
            })
            
        all_teams_data[team_name] = players_data
        print(f"Found {len(players_data)} players for {team_name}")
        
    except Exception as e:
        print(f"Error on {team_name}: {e}")

with open('mls_players.json', 'w', encoding='utf-8') as f:
    json.dump(all_teams_data, f, ensure_ascii=False, indent=2)

print("Done. Saved to mls_players.json")
