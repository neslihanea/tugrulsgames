import json

def format_val(v):
    if v == 0: return "€0"
    if v >= 1000000:
        return f"€{v/1000000:.2f}M".replace('.00M', 'M')
    return f"€{v/1000:.0f}K"

with open('mls_players.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

js_output = ""

for team, players in data.items():
    js_output += f"    {{\n"
    js_output += f"        name: \"{team}\",\n"
    js_output += f"        squad: [\n"
    
    for p in players:
        # Determine basic pos based on position string or default to MF
        pos_str = p.get('position', '').lower()
        pos = 'MF'
        if 'goalkeeper' in pos_str: pos = 'GK'
        elif 'back' in pos_str or 'defender' in pos_str: pos = 'DF'
        elif 'forward' in pos_str or 'winger' in pos_str or 'striker' in pos_str: pos = 'FW'
            
        name = p['name'].replace('"', '\\"')
        photo = p['photo']
        age = p['age']
        nat = p['country'] # We might need emojis, but names are fine for now
        val = format_val(p['marketValue'])
        
        js_output += f"            {{ name: \"{name}\", pos: \"{pos}\", rating: 75, age: {age}, morale: 90, stamina: 90, nat: \"{nat}\", val: \"{val}\", photo: \"{photo}\" }},\n"
        
    js_output += f"        ]\n"
    js_output += f"    }},\n"

with open('mls_formatted.js', 'w', encoding='utf-8') as f:
    f.write(js_output)
    
print("Formatted JS ready")
