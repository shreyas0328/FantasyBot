#!/usr/bin/env python3
"""
Script to load league teams into the FantasyBot web application.
Run this after starting the web server to populate teams.
"""

import requests
import time

API_BASE = "http://127.0.0.1:5001/api"

# League roster data - teams can have 7-11 players
TEAMS = {
    "Aaron's Astounding Team": {
        "active": ["Jalen Brunson", "Norman Powell", "Andrew Wiggins", "Julius Randle",
                   "Nikola Jokic", "Grayson Allen", "De'Aaron Fox"],
        "all": ["Jalen Brunson", "Norman Powell", "Andrew Wiggins", "Julius Randle",
                "Nikola Jokic", "Grayson Allen", "De'Aaron Fox", "CJ McCollum", "Jabari Smith Jr.",
                "Domantas Sabonis"]
    },
    "timmy625": {
        "active": ["Devin Booker", "Desmond Bane", "Jaden McDaniels", "Franz Wagner",
                   "Isaiah Hartenstein", "Evan Mobley", "Nikola Vucevic"],
        "all": ["Devin Booker", "Desmond Bane", "Jaden McDaniels", "Franz Wagner",
                "Isaiah Hartenstein", "Evan Mobley", "Nikola Vucevic", "Chris Paul", "Tre Jones"]
    },
    "skibiditos tralala": {
        "active": ["Tyrese Maxey", "Quentin Grimes", "DeMar DeRozan", "Karl-Anthony Towns",
                   "Jalen Duren", "Jalen Johnson", "Jusuf Nurkic"],
        "all": ["Tyrese Maxey", "Quentin Grimes", "DeMar DeRozan", "Karl-Anthony Towns",
                "Jalen Duren", "Jalen Johnson", "Jusuf Nurkic", "Cade Cunningham", "Trey Murphy III",
                "Brandon Miller"]
    },
    "jipper's pippers": {
        "active": ["Jamal Murray", "Jimmy Butler", "Aaron Gordon",
                   "Kevin Durant", "Amen Thompson", "Donovan Clingan", "Aaron Gordon"],
        "all": ["Jamal Murray", "Jimmy Butler", "Aaron Gordon",
                "Kevin Durant", "Amen Thompson", "Donovan Clingan", "Kawhi Leonard", "Coby White"]
    },
    "Chi*g Cho*g Party": {
        "active": ["Russell Westbrook", "Kelly Oubre Jr.", "Shaedon Sharpe", "Giannis Antetokounmpo",
                   "Naz Reid", "James Harden", "Davion Mitchell"],
        "all": ["Russell Westbrook", "Kelly Oubre Jr.", "Shaedon Sharpe", "Giannis Antetokounmpo",
                "Naz Reid", "James Harden", "Davion Mitchell", "Daniel Gafford"]
    },
    "Shreyas's Smart Team": {
        "active": ["Keyonte George", "OG Anunoby", "Jonathan Kuminga",
                   "Deandre Ayton", "Stephon Castle", "Myles Turner", "Dillon Brooks"],
        "all": ["Keyonte George", "OG Anunoby", "Jonathan Kuminga",
                "Deandre Ayton", "Stephon Castle", "Myles Turner", "Dillon Brooks",
                "Ausar Thompson", "Josh Giddey"]
    },
    "elipark11": {
        "active": ["Ja Morant", "Mikal Bridges", "Zach LaVine", "Pascal Siakam",
                   "Jarrett Allen", "LaMelo Ball", "Ajay Mitchell"],
        "all": ["Ja Morant", "Mikal Bridges", "Zach LaVine", "Pascal Siakam",
                "Jarrett Allen", "LaMelo Ball", "Ajay Mitchell", "Clint Capela", "Tari Eason",
                "Jalen Williams", "Paul George"]
    },
    "Eeny meeny miny moe": {
        "active": ["Dyson Daniels", "Alex Caruso", "De'Andre Hunter", "Kristaps Porzingis",
                   "Alex Sarr", "Zaccharie Risacher", "John Collins"],
        "all": ["Dyson Daniels", "Alex Caruso", "De'Andre Hunter", "Kristaps Porzingis",
                "Alex Sarr", "Zaccharie Risacher", "John Collins", "Dennis Schroder", "Sam Hauser",
                "Trae Young"]
    },
    "Brady's Bull Chasers": {
        "active": ["Donovan Mitchell", "Isaiah Joe", "Michael Porter Jr.", "Chet Holmgren",
                   "Wendell Carter Jr.", "Austin Reaves", "Kon Knueppel"],
        "all": ["Donovan Mitchell", "Isaiah Joe", "Michael Porter Jr.", "Chet Holmgren",
                "Wendell Carter Jr.", "Austin Reaves", "Kon Knueppel", "Steven Adams", "Kyshawn George"]
    },
    "Yakult Light": {
        "active": ["Anfernee Simons", "Jared McCain", "Cameron Johnson", "Scottie Barnes",
                   "Ivica Zubac", "Donte DiVincenzo", "Jerami Grant"],
        "all": ["Anfernee Simons", "Jared McCain", "Cameron Johnson", "Scottie Barnes",
                "Ivica Zubac", "Donte DiVincenzo", "Jerami Grant", "Jayson Tatum", "Onyeka Okongwu",
                "Anthony Davis", "Bennedict Mathurin"]
    },
    "Kim's Kool Klub": {
        "active": ["D'Angelo Russell", "Anthony Edwards", "Devin Vassell", "Santi Aldama",
                   "Joel Embiid", "Jalen Green", "Nic Claxton"],
        "all": ["D'Angelo Russell", "Anthony Edwards", "Devin Vassell", "Santi Aldama",
                "Joel Embiid", "Jalen Green", "Nic Claxton", "Andrew Nembhard", "Immanuel Quickley",
                "LeBron James", "Tobias Harris"]
    },
    "Advay's Awesome Team": {
        "active": ["Shai Gilgeous-Alexander", "Jaylen Brown", "Lauri Markkanen", "Herbert Jones",
                   "Payton Pritchard", "Cam Thomas", "P.J. Washington"],
        "all": ["Shai Gilgeous-Alexander", "Jaylen Brown", "Lauri Markkanen", "Herbert Jones",
                "Payton Pritchard", "Cam Thomas", "P.J. Washington",
                "Ryan Rollins", "Kyrie Irving", "Jaden Ivey"]
    },
    "eddie team": {
        "active": ["Malik Monk", "RJ Barrett", "Christian Braun", "Jaren Jackson Jr.",
                   "Mitchell Robinson", "Alperen Sengun", "Miles Bridges"],
        "all": ["Malik Monk", "RJ Barrett", "Christian Braun", "Jaren Jackson Jr.",
                "Mitchell Robinson", "Alperen Sengun", "Miles Bridges", "Paolo Banchero", "Matas Buzelis",
                "Keegan Murray", "Tyler Herro"]
    },
    "Yusuf's Yapping Youngsters": {
        "active": ["Stephen Curry", "Jrue Holiday", "Toumani Camara",
                   "Rudy Gobert", "Darius Garland", "Yves Missi", "Gradey Dick"],
        "all": ["Stephen Curry", "Jrue Holiday", "Toumani Camara",
                "Rudy Gobert", "Darius Garland", "Yves Missi", "Gradey Dick", "Dejounte Murray"]
    },
    "jason": {
        "active": ["Brandin Podziemski", "Cason Wallace", "Aaron Nesmith", "Bam Adebayo",
                   "Mark Williams", "Luka Doncic", "Josh Hart"],
        "all": ["Brandin Podziemski", "Cason Wallace", "Aaron Nesmith", "Bam Adebayo",
                "Mark Williams", "Luka Doncic", "Josh Hart", "Deni Avdija", "Sam Merrill",
                "Jordan Poole", "Bilal Coulibaly"]
    },
    "Knower of Ball": {
        "active": ["Derrick White", "Jaime Jaquez Jr.", "Brandon Ingram", "Ace Bailey",
                   "Draymond Green", "Cooper Flagg", "Victor Wembanyama"],
        "all": ["Derrick White", "Jaime Jaquez Jr.", "Brandon Ingram", "Ace Bailey",
                "Draymond Green", "Cooper Flagg", "Victor Wembanyama", "Jalen Suggs", "Collin Sexton",
                "Zion Williamson"]
    }
}

def create_team(team_name, all_players, active_players):
    """Create a team with all players and set active lineup."""
    # Create team with 7-11 players
    response = requests.post(f"{API_BASE}/teams", json={
        "name": team_name,
        "players": all_players
    })
    if response.status_code != 200:
        print(f"❌ Failed to create team '{team_name}': {response.text}")
        return False
    
    # Set active lineup (7 players) - the API expects "lineup" not "active_players"
    response = requests.put(
        f"{API_BASE}/teams/{team_name}",
        json={"lineup": active_players}
    )
    if response.status_code == 200:
        print(f"✅ {team_name}: {len(all_players)} total ({len(active_players)} active)")
        return True
    else:
        print(f"❌ Failed to set lineup for '{team_name}': {response.text}")
        return False

def main():
    print("Loading league teams (7-11 players each)...\n")
    
    success_count = 0
    for team_name, roster in TEAMS.items():
        if create_team(team_name, roster["all"], roster["active"]):
            success_count += 1
        time.sleep(0.1)  # Small delay between requests
    
    print(f"\n{'='*50}")
    print(f"✅ Successfully loaded {success_count}/{len(TEAMS)} teams")
    print(f"{'='*50}")

if __name__ == "__main__":
    main()
