import json

def format_val(v):
    if v == 0: return "€0"
    if v >= 1000000:
        return f"€{v/1000000:.2f}M".replace('.00M', 'M')
    return f"€{v/1000:.0f}K"

with open('mls_players.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

js_output = "\n\n// --- MLS TEAMS ---\n"

team_consts = []

for team, players in data.items():
    const_name = team.upper().replace(' ', '_').replace('FC', '').replace('SC', '').replace('CF', '').replace('__', '_').strip('_') + "_TEAM"
    team_consts.append(const_name)
    
    js_output += "const " + const_name + " = {\n"
    js_output += f"    id: \"{team.lower().replace(' ', '')}\",\n"
    js_output += f"    name: \"{team}\",\n"
    js_output += f"    shortName: \"MLS\",\n"
    js_output += f"    badge: \"🇺🇸\",\n"
    js_output += f"    logo: \"https://img.a.transfermarkt.technology/wappen/head/mls.png?lm=4711\",\n"
    js_output += f"    target: 1,\n"
    js_output += f"    budget: 50.0,\n"
    js_output += f"    color: \"#1a202c\",\n"
    js_output += "    theme: {\n"
    js_output += f"        primary: \"#1a202c\",\n"
    js_output += f"        secondary: \"#a0aec0\",\n"
    js_output += f"        primaryGlow: \"rgba(26, 32, 44, 0.45)\",\n"
    js_output += f"        secondaryGlow: \"rgba(160, 174, 192, 0.45)\",\n"
    js_output += f"        gradient: \"linear-gradient(135deg, #1a202c 0%, #4a5568 100%)\",\n"
    js_output += f"        headerGlow: \"rgba(26, 32, 44, 0.2)\",\n"
    js_output += f"        bgMesh: \"radial-gradient(circle at 12% 15%, rgba(26, 32, 44, 0.16) 0%, transparent 45%)\"\n"
    js_output += "    },\n"
    js_output += "    tactic: { formation: \"4-3-3\", style: \"Dengeli\", pressure: 75, mentality: 75, tempo: 75, tackling: \"Normal\" },\n"
    js_output += "    squad: [\n"
    
    for p in players:
        pos_str = p.get('position', '').lower()
        pos = 'MF'
        if 'goalkeeper' in pos_str: pos = 'GK'
        elif 'back' in pos_str or 'defender' in pos_str: pos = 'DF'
        elif 'forward' in pos_str or 'winger' in pos_str or 'striker' in pos_str: pos = 'FW'
            
        name = p['name'].replace('"', '\\"')
        photo = p['photo']
        age = p['age'] if p['age'] > 0 else 25 # Fallback age
        nat = "🇺🇸" # Since we didn't scrape all perfectly, fallback to US
        val = format_val(p['marketValue'])
        if val == "€0": val = "€1.00M" # Give a base value
        
        js_output += f"        {{ name: \"{name}\", pos: \"{pos}\", rating: 75, age: {age}, morale: 90, stamina: 90, nat: \"{nat}\", val: \"{val}\", photo: \"{photo}\" }},\n"
        
    js_output += "    ]\n"
    js_output += "};\n\n"

# Append to data.js
with open('js/data.js', 'a', encoding='utf-8') as f:
    f.write(js_output)

# Update app.js
with open('js/app.js', 'r', encoding='utf-8') as f:
    app_js = f.read()

# We need to inject `typeof CONST_NAME !== "undefined" ? CONST_NAME : null,` 
# right after `typeof SLAVIAPRAGUE_TEAM !== "undefined" ? SLAVIAPRAGUE_TEAM : null,`
injection = ""
for c in team_consts:
    injection += f"      typeof {c} !== \"undefined\" ? {c} : null,\n"

app_js = app_js.replace(
    'typeof SLAVIAPRAGUE_TEAM !== "undefined" ? SLAVIAPRAGUE_TEAM : null,',
    f'typeof SLAVIAPRAGUE_TEAM !== "undefined" ? SLAVIAPRAGUE_TEAM : null,\n{injection}'
)

with open('js/app.js', 'w', encoding='utf-8') as f:
    f.write(app_js)

print("Injected into data.js and app.js successfully.")
