#!/usr/bin/env python3
"""Load new league rosters into the Fantasy Bot server"""

import requests

SERVER_URL = "http://127.0.0.1:5001"

# Updated rosters with IR tracking
# Structure: {"team_name": {"active": [...], "ir": [...]}}
# Active players: 9 (7 starters + 2 bench) - contribute to stats
# IR players: up to 2 - part of roster but don't contribute to stats
teams = {
    "Aaron's Astounding Team": {
        "active": [
            "CJ McCollum", "Norman Powell", "Andrew Wiggins", "Julius Randle",
            "Nikola Jokic", "Jalen Brunson", "Jabari Smith Jr.",
            "De'Aaron Fox", "Jusuf Nurkic"
        ],
        "ir": ["Grayson Allen", "Domantas Sabonis"]
    },
    "timmy625": {
        "active": [
            "Tre Jones", "Devin Booker", "Jaden McDaniels", "Evan Mobley",
            "Isaiah Hartenstein", "Nikola Vucevic", "Franz Wagner",
            "Desmond Bane", "Chris Paul"
        ],
        "ir": []
    },
    "skibiditos tralala": {
        "active": [
            "Cade Cunningham", "Tyrese Maxey", "Trey Murphy III", "DeMar DeRozan",
            "Karl-Anthony Towns", "Jalen Duren", "Dominick Barlow",
            "Jalen Johnson", "Payton Pritchard"
        ],
        "ir": []
    },
    "jipper's pippers": {
        "active": [
            "Jamal Murray", "Jimmy Butler III", "Amen Thompson", "Kevin Durant",
            "Ryan Kalkbrenner", "Aaron Gordon", "Donovan Clingan",
            "Cedric Coward", "Isaiah Collier"
        ],
        "ir": ["Kawhi Leonard", "Coby White"]
    },
    "Chi*g Cho*g Party": {
        "active": [
            "Davion Mitchell", "Reed Sheppard", "Shaedon Sharpe", "Giannis Antetokounmpo",
            "Daniel Gafford", "James Harden", "Russell Westbrook",
            "Rui Hachimura", "Bobby Portis"
        ],
        "ir": ["Kevin Porter Jr.", "Kelly Oubre Jr."]
    },
    "Shreyas's Smart Team": {
        "active": [
            "Josh Giddey", "Josh Hart", "Deni Avdija", "Ausar Thompson",
            "Andre Drummond", "Myles Turner", "Keyonte George",
            "Deandre Ayton", "Dillon Brooks"
        ],
        "ir": ["Jonathan Kuminga", "Cam Thomas"]
    },
    "elipark11": {
        "active": [
            "LaMelo Ball", "Mikal Bridges", "Zach LaVine", "Pascal Siakam",
            "Jarrett Allen", "Nickeil Alexander-Walker", "Ajay Mitchell",
            "Paul George", "Kyle Kuzma"
        ],
        "ir": ["Jalen Williams", "Ja Morant"]
    },
    "Eeny meeny miny moe": {
        "active": [
            "Dennis Schroder", "Alex Caruso", "De'Andre Hunter", "Kristaps Porzingis",
            "Alex Sarr", "Dyson Daniels", "Zaccharie Risacher",
            "John Collins", "Sam Hauser"
        ],
        "ir": ["Trae Young"]
    },
    "Brady's Bull Chasers": {
        "active": [
            "Donovan Mitchell", "Kon Knueppel", "Kyshawn George", "Chet Holmgren",
            "Steven Adams", "Austin Reaves", "Isaiah Joe",
            "Michael Porter Jr.", "Wendell Carter Jr."
        ],
        "ir": []
    },
    "Yakult Light": {
        "active": [
            "Donte DiVincenzo", "Scottie Barnes", "Bennedict Mathurin", "Jerami Grant",
            "Onyeka Okongwu", "Cameron Johnson", "Jared McCain",
            "Ivica Zubac", "Anfernee Simons"
        ],
        "ir": ["Jayson Tatum", "Anthony Davis"]
    },
    "Kim's Kool Klub": {
        "active": [
            "Andrew Nembhard", "Anthony Edwards", "Devin Vassell", "LeBron James",
            "Santi Aldama", "Nic Claxton", "Jakob Poeltl",
            "Immanuel Quickley"
        ],
        "ir": ["Jalen Green", "Joel Embiid"]
    },
    "Advay's Awesome Team": {
        "active": [
            "Shai Gilgeous-Alexander", "Quentin Grimes", "Brandon Miller", "P.J. Washington",
            "VJ Edgecombe", "Moses Moody", "Ryan Rollins",
            "Lauri Markkanen", "Jaylen Brown"
        ],
        "ir": ["Kyrie Irving", "Jaden Ivey"]
    },
    "eddie team": {
        "active": [
            "Brandin Podziemski", "RJ Barrett", "Brandon Ingram", "Matas Buzelis",
            "Jaren Jackson Jr.", "Luka Doncic", "Max Christie",
            "Derrick White", "Zach Edey"
        ],
        "ir": ["Keegan Murray", "Tyler Herro"]
    },
    "Yusuf's Yapping Youngsters": {
        "active": [
            "Stephen Curry", "Luguentz Dort", "Toumani Camara", "Herbert Jones",
            "Kel'el Ware", "Yves Missi", "Rudy Gobert",
            "Jrue Holiday", "Josh Minott"
        ],
        "ir": ["Darius Garland", "Dylan Harper"]
    },
    "jason": {
        "active": [
            "Jeremiah Fears", "Jordan Poole", "Miles Bridges", "Bam Adebayo",
            "Alperen Sengun", "Cason Wallace", "Collin Gillespie",
            "Mark Williams", "Bogdan Bogdanovic"
        ],
        "ir": ["OG Anunoby", "Stephon Castle"]
    },
    "Knower of Ball": {
        "active": [
            "Jalen Suggs", "Jaime Jaquez Jr.", "Paolo Banchero", "Cooper Flagg",
            "Draymond Green", "Ace Bailey", "Malik Monk",
            "Collin Sexton", "Naz Reid"
        ],
        "ir": ["Zion Williamson", "Victor Wembanyama"]
    }
}

def load_teams():
    """Load all teams into the server"""
    print("Loading updated league rosters (9 active + up to 2 IR)...\n")
    
    success_count = 0
    failed_teams = []
    
    for team_name, roster in teams.items():
        try:
            active_players = roster["active"]
            ir_players = roster["ir"]
            all_players = active_players + ir_players
            
            # Create team with all players (active + IR)
            response = requests.post(
                f"{SERVER_URL}/api/teams",
                json={
                    "name": team_name,
                    "owner": team_name,
                    "players": all_players
                }
            )
            
            if response.status_code == 200:
                # Set lineup to only active players (excluding IR)
                lineup_response = requests.put(
                    f"{SERVER_URL}/api/teams/{team_name}",
                    json={
                        "lineup": active_players
                    }
                )
                
                if lineup_response.status_code == 200:
                    ir_info = f" + {len(ir_players)} IR" if ir_players else ""
                    print(f"✅ {team_name}: {len(active_players)} active{ir_info} (total: {len(all_players)})")
                    success_count += 1
                else:
                    print(f"⚠️  {team_name}: Team created but lineup failed")
                    failed_teams.append(team_name)
            else:
                print(f"❌ {team_name}: Failed to create team - {response.text}")
                failed_teams.append(team_name)
                
        except Exception as e:
            print(f"❌ {team_name}: Error - {e}")
            failed_teams.append(team_name)
    
    print("\n" + "="*50)
    print(f"✅ Successfully loaded {success_count}/{len(teams)} teams")
    if failed_teams:
        print(f"❌ Failed teams: {', '.join(failed_teams)}")
    print("="*50)

if __name__ == "__main__":
    load_teams()
