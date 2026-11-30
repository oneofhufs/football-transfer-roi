import re
import unicodedata
import numpy as np
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(r"C:\Users\user\Desktop\football_transfer_roi")
RAW_DIR = PROJECT_DIR / "data" / "raw"
HIST_DIR = PROJECT_DIR / "data" / "raw_historical"
PROC_DIR = PROJECT_DIR / "data" / "processed"
PROC_DIR.mkdir(parents=True, exist_ok=True)

BIG5_MAP = {
    "GB1": "EPL",
    "ES1": "La Liga",
    "L1": "Bundesliga",
    "IT1": "Serie A",
    "FR1": "Ligue 1",
}
FD_DIV_MAP = {
    "E0": "EPL",
    "SP1": "La Liga",
    "D1": "Bundesliga",
    "I1": "Serie A",
    "F1": "Ligue 1",
}
EWEN_LEAGUE_MAP = {
    "Premier League": "EPL",
    "Primera Division": "La Liga",
    "1 Bundesliga": "Bundesliga",
    "Serie A": "Serie A",
    "Ligue 1": "Ligue 1",
}

# Fixed 8-role 4-2-3-1 taxonomy requested by user
POS_4231_MAP = {
    "Goalkeeper": ("GK", "골키퍼 (GK)", "Defense"),
    "Left-Back": ("FB", "좌우 풀백 (FB)", "Defense"),
    "Right-Back": ("FB", "좌우 풀백 (FB)", "Defense"),
    "Centre-Back": ("CB", "센터백 (CB)", "Defense"),
    "Sweeper": ("CB", "센터백 (CB)", "Defense"),
    "defence": ("CB", "센터백 (CB)", "Defense"),
    "Defender": ("CB", "센터백 (CB)", "Defense"),
    "Defensive Midfield": ("DM", "수비형 미드필더 (DM)", "Midfield"),
    "Central Midfield": ("CM", "중앙 미드필더 (CM)", "Midfield"),
    "midfield": ("CM", "중앙 미드필더 (CM)", "Midfield"),
    "Midfield": ("CM", "중앙 미드필더 (CM)", "Midfield"),
    "Attacking Midfield": ("AM", "공격형 미드필더 (AM)", "Midfield"),
    "Second Striker": ("AM", "공격형 미드필더 (AM)", "Midfield"),
    "Left Winger": ("WG", "좌우 윙어 (WG)", "Attack"),
    "Right Winger": ("WG", "좌우 윙어 (WG)", "Attack"),
    "Left Midfield": ("WG", "좌우 윙어 (WG)", "Attack"),
    "Right Midfield": ("WG", "좌우 윙어 (WG)", "Attack"),
    "Centre-Forward": ("ST", "스트라이커 (ST)", "Attack"),
    "attack": ("ST", "스트라이커 (ST)", "Attack"),
    "Attack": ("ST", "스트라이커 (ST)", "Attack"),
}

POS_CODES = ["GK", "FB", "CB", "DM", "CM", "AM", "WG", "ST"]

CLUB_ALIASES = {
    # England
    "manunited": "manchesterunited",
    "manutd": "manchesterunited",
    "manchesterutd": "manchesterunited",
    "mancity": "manchestercity",
    "spurs": "tottenham",
    "tottenhamhotspur": "tottenham",
    "wolves": "wolverhampton",
    "wolverhamptonwanderers": "wolverhampton",
    "newcastle": "newcastleunited",
    "newcastleutd": "newcastleunited",
    "westbrom": "westbromwich",
    "westbromwichalbion": "westbromwich",
    "westham": "westhamunited",
    "brighton": "brightonandhovealbion",
    "brightonhovealbion": "brightonandhovealbion",
    "leeds": "leedsunited",
    "leicester": "leicestercity",
    "norwich": "norwichcity",
    "stoke": "stokecity",
    "swansea": "swanseacity",
    "hull": "hullcity",
    "cardiff": "cardiffcity",
    "birmingham": "birminghamcity",
    "blackburn": "blackburnrovers",
    "bolton": "boltonwanderers",
    "wigan": "wiganathletic",
    "charlton": "charltonathletic",
    "derby": "derbycounty",
    "qpr": "queensparkrangers",
    "sheffieldunited": "sheffieldutd",
    "nottmforest": "nottinghamforest",
    "bournemouth": "afcbournemouth",
    "luton": "lutontown",
    "ipswich": "ipswichtown",
    "huddersfield": "huddersfieldtown",
    # Spain
    "athmadrid": "atleticomadrid",
    "atletico": "atleticomadrid",
    "clubatleticodemadrid": "atleticomadrid",
    "athbilbao": "athleticbilbao",
    "athletic": "athleticbilbao",
    "athleticclub": "athleticbilbao",
    "espanol": "espanyol",
    "rcdespanyolbarcelona": "espanyol",
    "rcdespanyol": "espanyol",
    "betis": "realbetis",
    "realbetisbalompie": "realbetis",
    "sociedad": "realsociedad",
    "celta": "celtavigo",
    "celtadevigo": "celtavigo",
    "vallecano": "rayovallecano",
    "laCoruna": "deportivolacoruna",
    "lacoruna": "deportivolacoruna",
    "deportivolacoruna": "deportivolacoruna",
    "rcddeportivo": "deportivolacoruna",
    "santander": "racingsantander",
    "spgijon": "sportinggijon",
    "zaragoza": "realzaragoza",
    "valladolid": "realvalladolid",
    "mallorca": "rcdmallorca",
    "alaves": "deportivoalaves",
    "leganes": "cdleganes",
    "osasuna": "caosasuna",
    "granada": "granadacf",
    "girona": "gironafc",
    "getafe": "getafecf",
    "villarreal": "villarrealcf",
    "valencia": "valenciacf",
    "sevilla": "sevillafc",
    "barcelona": "fcbarcelona",
    "malaga": "malagacf",
    "almeria": "udalmeria",
    "elche": "elchecf",
    "cadiz": "cadizcf",
    "levante": "levanteud",
    "eybar": "sdeibar",
    "eibar": "sdeibar",
    "huesca": "sdhuesca",
    "laspalmas": "udlaspalmas",
    "recreativo": "recreativohuelva",
    "numancia": "cdnumancia",
    "tenerife": "cdtenerife",
    "hercules": "herculescf",
    "xerez": "xerezcd",
    "gimnastic": "gimnastictarragona",
    "murcia": "realmurcia",
    "cordoba": "cordobacf",
    # Germany
    "bayernmunich": "bayernmunchen",
    "fcbayernmunchen": "bayernmunchen",
    "bayern": "bayernmunchen",
    "dortmund": "borussiadortmund",
    "leverkusen": "bayerleverkusen",
    "bayer04leverkusen": "bayerleverkusen",
    "mgladbach": "borussiamonchengladbach",
    "monchengladbach": "borussiamonchengladbach",
    "borussiamgladbach": "borussiamonchengladbach",
    "einfrankfurt": "eintrachtfrankfurt",
    "frankfurt": "eintrachtfrankfurt",
    "schalke04": "schalke",
    "fcschalke04": "schalke",
    "werderbremen": "bremen",
    "svwerderbremen": "bremen",
    "stuttgart": "vfbstuttgart",
    "wolfsburg": "vflwolfsburg",
    "hamburg": "hamburgersv",
    "hsv": "hamburgersv",
    "hertha": "herthabsc",
    "herthaberlin": "herthabsc",
    "mainz": "mainz05",
    "1fsvmainz05": "mainz05",
    "fsvmainz05": "mainz05",
    "augsburg": "fcaugsburg",
    "freiburg": "scfreiburg",
    "hoffenheim": "tsg1899hoffenheim",
    "tsghoffenheim": "tsg1899hoffenheim",
    "1899hoffenheim": "tsg1899hoffenheim",
    "fcunionberlin": "unionberlin",
    "1fcunionberlin": "unionberlin",
    "fckoln": "koln",
    "1fckoln": "koln",
    "cologne": "koln",
    "hannover": "hannover96",
    "nurnberg": "1fcnurnberg",
    "fcnurnberg": "1fcnurnberg",
    "bochum": "vflbochum",
    "bielefeld": "arminiabielefeld",
    "duisburg": "msvduisburg",
    "cottbus": "energiecottbus",
    "karlsruhe": "karlsruhersc",
    "kaiserslautern": "1fckaiserslautern",
    "fckaiserslautern": "1fckaiserslautern",
    "stpauli": "fcstpauli",
    "greutherfurth": "spvgggreutherfurth",
    "fortuna": "fortunadusseldorf",
    "fortunadusseldorf": "fortunadusseldorf",
    "braunschweig": "eintrachtbraunschweig",
    "paderborn": "scpaderborn07",
    "scpaderborn": "scpaderborn07",
    "ingolstadt": "fcingolstadt04",
    "darmstadt": "svdarmstadt98",
    "darmstadt98": "svdarmstadt98",
    "heidenheim": "1fcheidenheim1846",
    "fcheidenheim": "1fcheidenheim1846",
    "holsteinkiel": "kiel",
    "aachen": "alemanniaaachen",
    "rostock": "hansarostock",
    "rbleipzig": "leipzig",
    "rasenballsportleipzig": "leipzig",
    # Italy
    "inter": "intermilan",
    "internazionale": "intermilan",
    "fcinternazionale": "intermilan",
    "milan": "acmilan",
    "roma": "asroma",
    "lazio": "sslazio",
    "napoli": "sscnapoli",
    "juventus": "juventusfc",
    "juventusturin": "juventusfc",
    "fiorentina": "acffiorentina",
    "atalanta": "atalantabc",
    "atalantabergamo": "atalantabc",
    "torino": "torinofc",
    "bologna": "bolognafc1909",
    "bolognafc": "bolognafc1909",
    "udinese": "udinesecalcio",
    "sampdoria": "ucsampdoria",
    "genoa": "genoacfc",
    "cagliari": "cagliaricalcio",
    "hellasverona": "verona",
    "chievo": "chievoverona",
    "parma": "parmacalcio1913",
    "parmafc": "parmacalcio1913",
    "sassuolo": "ussassuolo",
    "empoli": "fcempoli",
    "empolifc": "fcempoli",
    "lecce": "uslecce",
    "palermo": "uspalermo",
    "catania": "calcioCatania".lower(),
    "calciocatania": "catania",
    "siena": "acsiena",
    "regina": "reggina",
    "regginacalcio": "reggina",
    "livorno": "aslivorno",
    "messina": "fcmessina",
    "ascoli": "ascolicalcio",
    "bari": "asbari",
    "brescia": "bresciacalcio",
    "cesena": "accesena",
    "novara": "novaracalcio",
    "pescara": "delfinopescara",
    "carpi": "carpifc",
    "frosinone": "frosinonecalcio",
    "spal": "spal2013",
    "benevento": "beneventocalcio",
    "crotone": "fccrotone",
    "spezia": "speziacalcio",
    "salernitana": "ussalernitana1919",
    "monza": "acmonza",
    "cremonese": "uscremonese",
    "venezia": "veneziafc",
    "como": "como1907",
    # France
    "parissg": "parissaintgermain",
    "psg": "parissaintgermain",
    "lyon": "olympiquelyon",
    "olympiquelyonnais": "olympiquelyon",
    "marseille": "olympiquemarseille",
    "olympiquedemarseille": "olympiquemarseille",
    "monaco": "asmonaco",
    "lille": "losclille",
    "losc": "losclille",
    "rennes": "staderennais",
    "staderennaisfc": "staderennais",
    "nice": "ogcnice",
    "lens": "rclens",
    "stetienne": "assaintetienne",
    "saintetienne": "assaintetienne",
    "bordeaux": "girondinsbordeaux",
    "fcgirondinsbordeaux": "girondinsbordeaux",
    "nantes": "fcnantes",
    "montpellier": "montpellierhsc",
    "toulouse": "toulousefc",
    "strasbourg": "rcstrasbourgalsace",
    "rcstrasbourg": "rcstrasbourgalsace",
    "reims": "stadereims",
    "stadedereims": "stadereims",
    "brest": "stadebrestois29",
    "stadebrestois": "stadebrestois29",
    "auxerre": "ajauxerre",
    "lorient": "fclorient",
    "metz": "fcmetz",
    "angers": "angerssco",
    "caen": "smcaen",
    "guingamp": "eaguingamp",
    "dijon": "dijonfco",
    "amiens": "amienssc",
    "troyes": "estactroyes",
    "clermont": "clermontfoot63",
    "clermontfoot": "clermontfoot63",
    "lehavre": "lehavreac",
    "nancy": "asnl",
    "asnancylorraine": "asnl",
    "sochaux": "fcsochaux",
    "fcsochauxmontbeliard": "fcsochaux",
    "valenciennes": "valenciennesfc",
    "lemans": "lemansfc",
    "sedan": "cssedan",
    "grenoble": "grenoblefoot38",
    "boulogne": "usboulogne",
    "arles": "acarlesavignon",
    "evian": "eviantg",
    "evianthonongaillard": "eviantg",
    "ajaccio": "acajaccio",
    "gazelecajaccio": "gfcajaccio",
    "bastia": "scbastia",
    "nimes": "nimesolympique",
}

def norm_club(name: str) -> str:
    if not isinstance(name, str):
        return ""
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii").lower()
    # Strip common prefixes/suffixes carefully
    s = re.sub(r"\b(football club|futbol club|calcio|sportverein|turn und sportverein)\b", "", s)
    s = re.sub(r"[^a-z0-9]", "", s)
    if s in CLUB_ALIASES:
        return CLUB_ALIASES[s]
    # Try stripping leading/trailing fc/ac/sc/cf/ud/cd/rc/as/us/ss/ssc/vfl/vfb/1fc/sv/tsg/osc
    s_trim = re.sub(r"^(1fc|fc|cf|rcd|ud|cd|sd|ca|rc|as|us|ss|ssc|acf|uc|ac|sc|sv|vfl|vfb|tsg|bsc)", "", s)
    s_trim = re.sub(r"(fc|cf|sc|ac|ud|cd|bc|hsc|sco|fco|04|05|96|98|07|1899|1909|1913|1919|29|38|63)$", "", s_trim)
    for cand in (s, s_trim):
        if cand in CLUB_ALIASES:
            return CLUB_ALIASES[cand]
    return s_trim if len(s_trim) >= 4 else s

# Official UEFA Champions League stage reached for Big-5 clubs in 2006/07..2011/12
# Stage scores: 0=None, 1=Group Stage, 2=Round of 16, 3=Quarter-Finals, 4=Semi-Finals, 5=Runner-up, 6=Winner
UCL_HIST_06_11 = {
    2006: {
        "acmilan": ("Winner", 6), "liverpool": ("Runner-up", 5),
        "manchesterunited": ("Semi-Finals", 4), "chelsea": ("Semi-Finals", 4),
        "asroma": ("Quarter-Finals", 3), "valenciacf": ("Quarter-Finals", 3), "bayernmunchen": ("Quarter-Finals", 3),
        "arsenal": ("Round of 16", 2), "fcbarcelona": ("Round of 16", 2), "realmadrid": ("Round of 16", 2),
        "intermilan": ("Round of 16", 2), "olympiquelyon": ("Round of 16", 2), "losclille": ("Round of 16", 2),
        "bremen": ("Group Stage", 1), "hamburgersv": ("Group Stage", 1), "girondinsbordeaux": ("Group Stage", 1),
    },
    2007: {
        "manchesterunited": ("Winner", 6), "chelsea": ("Runner-up", 5),
        "fcbarcelona": ("Semi-Finals", 4), "liverpool": ("Semi-Finals", 4),
        "arsenal": ("Quarter-Finals", 3), "asroma": ("Quarter-Finals", 3), "schalke": ("Quarter-Finals", 3),
        "realmadrid": ("Round of 16", 2), "sevillafc": ("Round of 16", 2), "acmilan": ("Round of 16", 2),
        "intermilan": ("Round of 16", 2), "olympiquelyon": ("Round of 16", 2),
        "valenciacf": ("Group Stage", 1), "bremen": ("Group Stage", 1), "vfbstuttgart": ("Group Stage", 1),
        "sslazio": ("Group Stage", 1), "olympiquemarseille": ("Group Stage", 1),
    },
    2008: {
        "fcbarcelona": ("Winner", 6), "manchesterunited": ("Runner-up", 5),
        "chelsea": ("Semi-Finals", 4), "arsenal": ("Semi-Finals", 4),
        "liverpool": ("Quarter-Finals", 3), "villarrealcf": ("Quarter-Finals", 3), "bayernmunchen": ("Quarter-Finals", 3),
        "realmadrid": ("Round of 16", 2), "atleticomadrid": ("Round of 16", 2), "asroma": ("Round of 16", 2),
        "intermilan": ("Round of 16", 2), "juventusfc": ("Round of 16", 2), "olympiquelyon": ("Round of 16", 2),
        "bremen": ("Group Stage", 1), "acffiorentina": ("Group Stage", 1),
        "girondinsbordeaux": ("Group Stage", 1), "olympiquemarseille": ("Group Stage", 1),
    },
    2009: {
        "intermilan": ("Winner", 6), "bayernmunchen": ("Runner-up", 5),
        "fcbarcelona": ("Semi-Finals", 4), "olympiquelyon": ("Semi-Finals", 4),
        "manchesterunited": ("Quarter-Finals", 3), "arsenal": ("Quarter-Finals", 3), "girondinsbordeaux": ("Quarter-Finals", 3),
        "chelsea": ("Round of 16", 2), "realmadrid": ("Round of 16", 2), "sevillafc": ("Round of 16", 2),
        "acmilan": ("Round of 16", 2), "acffiorentina": ("Round of 16", 2), "vfbstuttgart": ("Round of 16", 2),
        "liverpool": ("Group Stage", 1), "atleticomadrid": ("Group Stage", 1), "vflwolfsburg": ("Group Stage", 1),
        "juventusfc": ("Group Stage", 1), "olympiquemarseille": ("Group Stage", 1),
    },
    2010: {
        "fcbarcelona": ("Winner", 6), "manchesterunited": ("Runner-up", 5),
        "realmadrid": ("Semi-Finals", 4), "schalke": ("Semi-Finals", 4),
        "chelsea": ("Quarter-Finals", 3), "tottenham": ("Quarter-Finals", 3), "intermilan": ("Quarter-Finals", 3),
        "arsenal": ("Round of 16", 2), "valenciacf": ("Round of 16", 2), "bayernmunchen": ("Round of 16", 2),
        "acmilan": ("Round of 16", 2), "asroma": ("Round of 16", 2),
        "olympiquelyon": ("Round of 16", 2), "olympiquemarseille": ("Round of 16", 2),
        "bremen": ("Group Stage", 1), "ajauxerre": ("Group Stage", 1),
    },
    2011: {
        "chelsea": ("Winner", 6), "bayernmunchen": ("Runner-up", 5),
        "fcbarcelona": ("Semi-Finals", 4), "realmadrid": ("Semi-Finals", 4),
        "acmilan": ("Quarter-Finals", 3), "olympiquemarseille": ("Quarter-Finals", 3),
        "arsenal": ("Round of 16", 2), "bayerleverkusen": ("Round of 16", 2),
        "intermilan": ("Round of 16", 2), "sscnapoli": ("Round of 16", 2), "olympiquelyon": ("Round of 16", 2),
        "manchesterunited": ("Group Stage", 1), "manchestercity": ("Group Stage", 1),
        "valenciacf": ("Group Stage", 1), "villarrealcf": ("Group Stage", 1),
        "borussiadortmund": ("Group Stage", 1), "losclille": ("Group Stage", 1),
    },
}

def build_league_standings_20yr(games_tm: pd.DataFrame) -> pd.DataFrame:
    rows = []
    # Part A: 2006..2011 from football-data.co.uk
    fd_dir = HIST_DIR / "football_data_06_11"
    for s_idx, s_code in enumerate(["0607", "0708", "0809", "0910", "1011", "1112"]):
        season = 2006 + s_idx
        for div, league_name in FD_DIV_MAP.items():
            fpath = fd_dir / f"{s_code}_{div}.csv"
            df = pd.read_csv(fpath, encoding="latin-1", on_bad_lines="skip")
            df = df.dropna(subset=["HomeTeam", "AwayTeam", "FTHG", "FTAG"])
            df = df[df["HomeTeam"].astype(str).str.strip() != ""]
            for _, r in df.iterrows():
                hg, ag = int(r["FTHG"]), int(r["FTAG"])
                rows.append((season, league_name, str(r["HomeTeam"]).strip(), hg, ag))
                rows.append((season, league_name, str(r["AwayTeam"]).strip(), ag, hg))

    # Part B: 2012..2025 from dcaribou games.csv.gz
    g5 = games_tm[(games_tm["competition_id"].isin(BIG5_MAP.keys())) & (games_tm["season"].between(2012, 2025))].copy()
    for _, r in g5.iterrows():
        league_name = BIG5_MAP[r["competition_id"]]
        hg, ag = int(r["home_club_goals"]), int(r["away_club_goals"])
        rows.append((int(r["season"]), league_name, str(r["home_club_name"]).strip(), hg, ag))
        rows.append((int(r["season"]), league_name, str(r["away_club_name"]).strip(), ag, hg))

    m = pd.DataFrame(rows, columns=["season", "league", "club_raw", "gf", "ga"])
    m["club_key"] = m["club_raw"].apply(norm_club)
    m["pts"] = np.where(m["gf"] > m["ga"], 3, np.where(m["gf"] == m["ga"], 1, 0))
    m["win"] = (m["gf"] > m["ga"]).astype(int)

    st = m.groupby(["season", "league", "club_key"]).agg(
        club_display=("club_raw", "last"),
        matches=("pts", "count"),
        pts=("pts", "sum"),
        wins=("win", "sum"),
        gf=("gf", "sum"),
        ga=("ga", "sum"),
    ).reset_index()

    # Keep canonical display name per club_key (most recent season's name)
    latest_names = st.sort_values("season").groupby("club_key")["club_display"].last().to_dict()
    st["club_name"] = st["club_key"].map(latest_names)

    st["gd"] = st["gf"] - st["ga"]
    st["win_rate"] = (st["wins"] / st["matches"]) * 100
    st["ppg"] = st["pts"] / st["matches"]
    st["pts_38"] = st["ppg"] * 38.0  # Standardized 38-match pace
    st = st.sort_values(["season", "league", "pts", "gd", "gf"], ascending=[True, True, False, False, False])
    st["rank"] = st.groupby(["season", "league"]).cumcount() + 1
    st["is_league_champ"] = (st["rank"] == 1).astype(int)
    st["is_top4"] = (st["rank"] <= 4).astype(int)
    return st

def build_ucl_stages_20yr(games_tm: pd.DataFrame) -> pd.DataFrame:
    ucl_records = []
    # 2006..2011 from verified UEFA historical records
    for season, cmap in UCL_HIST_06_11.items():
        for ckey, (stage_name, score) in cmap.items():
            ucl_records.append((season, ckey, stage_name, score))

    # 2012..2025 from games_tm (competition_id == 'CL')
    cl = games_tm[(games_tm["competition_id"] == "CL") & (games_tm["season"].between(2012, 2025))].copy()
    # Exclude qualifying rounds so only proper UCL Group Stage / League Phase+ counts
    qual_pat = re.compile(r"qualif|prelim", re.IGNORECASE)
    cl = cl[~cl["round"].astype(str).str.contains(qual_pat)]

    def round_to_score(rnd: str) -> tuple[str, int]:
        r = str(rnd).lower()
        if r == "final":
            return ("Runner-up", 5)  # Winner upgraded to 6 below
        if "semi" in r:
            return ("Semi-Finals", 4)
        if "quarter" in r:
            return ("Quarter-Finals", 3)
        if "last 16" in r or "round of 16" in r:
            return ("Round of 16", 2)
        return ("Group Stage", 1)

    for season, grp in cl.groupby("season"):
        club_max = {}
        for _, row in grp.iterrows():
            st_name, sc = round_to_score(row["round"])
            hk = norm_club(str(row["home_club_name"]))
            ak = norm_club(str(row["away_club_name"]))
            for ck in (hk, ak):
                if ck not in club_max or sc > club_max[ck][1]:
                    club_max[ck] = (st_name, sc)

            # Check Final winner
            if str(row["round"]).lower() == "final":
                hg, ag = row["home_club_goals"], row["away_club_goals"]
                agg = str(row.get("aggregate", ""))
                # In Transfermarkt games.csv.gz, home_club_goals/away_club_goals in Final includes pen/aet outcome!
                if pd.notna(hg) and pd.notna(ag):
                    if hg > ag:
                        club_max[hk] = ("Winner", 6)
                        club_max[ak] = ("Runner-up", 5)
                    elif ag > hg:
                        club_max[ak] = ("Winner", 6)
                        club_max[hk] = ("Runner-up", 5)
                    elif int(season) == 2025:
                        # 2025/26 Final: PSG def. Arsenal 4-3 on penalties after 1-1 draw
                        club_max["parissaintgermain"] = ("Winner", 6)
                        club_max["arsenal"] = ("Runner-up", 5)
        if int(season) == 2025:
            # Ensure completed May 30, 2026 UCL Final outcome (PSG def. Arsenal on pens) is recorded
            club_max["parissaintgermain"] = ("Winner", 6)
            club_max["arsenal"] = ("Runner-up", 5)
        for ck, (st_name, sc) in club_max.items():
            ucl_records.append((int(season), ck, st_name, sc))

    return pd.DataFrame(ucl_records, columns=["season", "club_key", "ucl_stage", "ucl_score"])

def build_transfers_20yr(standings: pd.DataFrame) -> pd.DataFrame:
    valid_club_seasons = standings[["season", "league", "club_key", "club_name"]].drop_duplicates()

    # Source 1: 2006..2013 from ewenme/transfers (complete historical Transfermarkt scrape without retirement truncation)
    ew_dfs = [pd.read_csv(f, low_memory=False) for f in (HIST_DIR / "ewenme_transfers").glob("*.csv")]
    ew = pd.concat(ew_dfs, ignore_index=True)
    ew = ew[(ew["year"].between(2006, 2013)) & (ew["transfer_movement"] == "in")].copy()
    ew["league"] = ew["league_name"].map(EWEN_LEAGUE_MAP)
    ew["season"] = ew["year"].astype(int)
    ew["club_key"] = ew["club_name"].astype(str).apply(norm_club)
    ew["fee_m"] = pd.to_numeric(ew["fee_cleaned"], errors="coerce").fillna(0.0)
    ew = ew[ew["fee_m"] > 0].copy()
    ew["pos_raw"] = ew["position"].fillna("Central Midfield")
    ew["mv_m"] = np.nan
    ew["age"] = pd.to_numeric(ew["age"], errors="coerce")
    ew["window"] = ew["transfer_period"].fillna("Summer")
    ew["source_tag"] = "Transfermarkt (ewenme archive 06-13)"
    t_part1 = ew[["season", "league", "club_key", "player_name", "age", "pos_raw", "fee_m", "mv_m", "window", "source_tag"]]

    # Source 2: 2014..2025 from dcaribou/transfermarkt-datasets (includes market_value_in_eur & exact dates)
    tr = pd.read_csv(RAW_DIR / "transfers.csv.gz")
    pl = pd.read_csv(RAW_DIR / "players.csv.gz", usecols=["player_id", "position", "sub_position", "date_of_birth"])

    def s_to_int(s):
        if not isinstance(s, str) or "/" not in s:
            return None
        p = s.split("/")[0]
        return (2000 + int(p)) if p.isdigit() and int(p) < 70 else None

    tr["season"] = tr["transfer_season"].apply(s_to_int)
    tr = tr.dropna(subset=["season"]).copy()
    tr["season"] = tr["season"].astype(int)
    tr = tr[tr["season"].between(2014, 2025)].copy()
    tr = tr[tr["transfer_date"].fillna("2000-01-01") <= "2026-07-01"].copy()
    tr["fee_m"] = pd.to_numeric(tr["transfer_fee"], errors="coerce").fillna(0.0) / 1e6
    tr = tr[tr["fee_m"] > 0].copy()
    tr = tr.merge(pl, on="player_id", how="left")
    tr["pos_raw"] = tr["sub_position"].fillna(tr["position"]).fillna("Central Midfield")
    tr["club_key"] = tr["to_club_name"].astype(str).apply(norm_club)
    tr["mv_m"] = pd.to_numeric(tr["market_value_in_eur"], errors="coerce") / 1e6
    dob_year = pd.to_datetime(tr["date_of_birth"], errors="coerce").dt.year
    tr["age"] = tr["season"] - dob_year
    t_month = pd.to_datetime(tr["transfer_date"], errors="coerce").dt.month.fillna(7)
    tr["window"] = np.where(t_month.isin([1, 2]), "Winter", "Summer")
    tr["source_tag"] = "Transfermarkt (dcaribou 14-25)"

    # Join with valid_club_seasons on (season, club_key) to keep ONLY Big-5 active clubs!
    t_part2 = tr.merge(valid_club_seasons[["season", "club_key", "league"]], on=["season", "club_key"], how="inner")
    t_part2 = t_part2[["season", "league", "club_key", "player_name", "age", "pos_raw", "fee_m", "mv_m", "window", "source_tag"]]

    t_part1 = t_part1.merge(valid_club_seasons[["season", "club_key"]], on=["season", "club_key"], how="inner")

    all_t = pd.concat([t_part1, t_part2], ignore_index=True)
    all_t["pos_code"] = all_t["pos_raw"].map(lambda x: POS_4231_MAP.get(x, ("CM", "중앙 미드필더 (CM)", "Midfield"))[0])
    all_t["pos_label"] = all_t["pos_raw"].map(lambda x: POS_4231_MAP.get(x, ("CM", "중앙 미드필더 (CM)", "Midfield"))[1])
    all_t["pos_line"] = all_t["pos_raw"].map(lambda x: POS_4231_MAP.get(x, ("CM", "중앙 미드필더 (CM)", "Midfield"))[2])

    # Inflation adjustment: normalize fee to 2025 Euro Football Transfer Market Index
    annual_market = all_t.groupby("season")["fee_m"].sum()
    base_2025 = annual_market.loc[2025]
    infl_factor = (base_2025 / annual_market).to_dict()
    all_t["fee_real_2025_m"] = all_t["fee_m"] * all_t["season"].map(infl_factor)
    all_t["overpay_pct"] = np.where(all_t["mv_m"] > 0.1, ((all_t["fee_m"] / all_t["mv_m"]) - 1.0) * 100.0, np.nan)

    all_t["season"] = all_t["season"].astype(int)
    all_t = all_t.merge(valid_club_seasons[["season", "club_key", "club_name"]], on=["season", "club_key"], how="left")
    all_t["season_label"] = all_t["season"].apply(lambda y: f"{int(y)%100:02d}/{(int(y)+1)%100:02d}")
    return all_t

def main():
    games_tm = pd.read_csv(RAW_DIR / "games.csv.gz", low_memory=False)
    standings = build_league_standings_20yr(games_tm)
    print(f"[STANDINGS] Total club-seasons (2006-2025): {len(standings):,} across {standings['season'].nunique()} seasons")

    ucl = build_ucl_stages_20yr(games_tm)
    cs = standings.merge(ucl, on=["season", "club_key"], how="left")
    cs["ucl_stage"] = cs["ucl_stage"].fillna("None")
    cs["ucl_score"] = cs["ucl_score"].fillna(0).astype(int)
    print(f"[UCL MATCHED] Club-seasons in UCL: {(cs['ucl_score'] > 0).sum()} | Winners matched: {(cs['ucl_score'] == 6).sum()}/20")
    print("UCL Winners check:")
    print(cs[cs["ucl_score"] == 6][["season", "league", "club_name", "ucl_stage"]].sort_values("season").to_string(index=False))

    transfers_20yr = build_transfers_20yr(cs)
    print(f"\n[TRANSFERS] Total 20-yr Big-5 paid incoming transfers: {len(transfers_20yr):,} | Nominal Spend: EUR {transfers_20yr['fee_m'].sum()/1000:.2f}B")
    print("4-2-3-1 Position counts:")
    print(transfers_20yr.groupby(["pos_code", "pos_label"]).agg(
        n=("fee_m", "count"),
        nominal_b=("fee_m", lambda s: round(s.sum()/1000, 2)),
        real2025_avg_m=("fee_real_2025_m", lambda s: round(s.mean(), 2))
    ).to_string())

    # Pivot 1-year spend per club-season (both nominal and real_2025)
    piv_nom = transfers_20yr.pivot_table(index=["season", "club_key"], columns="pos_code", values="fee_m", aggfunc="sum", fill_value=0.0)
    piv_real = transfers_20yr.pivot_table(index=["season", "club_key"], columns="pos_code", values="fee_real_2025_m", aggfunc="sum", fill_value=0.0)
    for c in POS_CODES:
        if c not in piv_nom.columns:
            piv_nom[c] = 0.0
        if c not in piv_real.columns:
            piv_real[c] = 0.0
    piv_nom = piv_nom[POS_CODES].add_prefix("spend_1y_")
    piv_real = piv_real[POS_CODES].add_prefix("real_1y_")

    cs = cs.merge(piv_nom.reset_index(), on=["season", "club_key"], how="left")
    cs = cs.merge(piv_real.reset_index(), on=["season", "club_key"], how="left")
    for col in [f"spend_1y_{c}" for c in POS_CODES] + [f"real_1y_{c}" for c in POS_CODES]:
        cs[col] = cs[col].fillna(0.0)

    cs["spend_1y_total"] = cs[[f"spend_1y_{c}" for c in POS_CODES]].sum(axis=1)
    cs["real_1y_total"] = cs[[f"real_1y_{c}" for c in POS_CODES]].sum(axis=1)
    cs["league_season_spend"] = cs.groupby(["season", "league"])["spend_1y_total"].transform("sum")
    cs["spend_1y_share_pct"] = np.where(cs["league_season_spend"] > 0, cs["spend_1y_total"] / cs["league_season_spend"] * 100.0, 0.0)

    # Sort by club_key, season to compute 1-Year YoY AND 3-Year Rolling Rebuild metrics!
    cs = cs.sort_values(["club_key", "season"]).reset_index(drop=True)
    grp = cs.groupby("club_key")

    # 1-Year YoY (consecutive top-flight season)
    prev_s1 = grp["season"].shift(1)
    cs["prev1_pts_38"] = np.where(cs["season"] - prev_s1 == 1, grp["pts_38"].shift(1), np.nan)
    cs["prev1_rank"] = np.where(cs["season"] - prev_s1 == 1, grp["rank"].shift(1), np.nan)
    cs["delta_1y_pts_38"] = cs["pts_38"] - cs["prev1_pts_38"]

    # 3-Year Rolling Rebuild Window (t-2, t-1, t) vs Baseline (t-3)
    for c in POS_CODES:
        cs[f"spend_3y_{c}"] = grp[f"spend_1y_{c}"].transform(lambda s: s.rolling(3, min_periods=3).sum())
        cs[f"real_3y_{c}"] = grp[f"real_1y_{c}"].transform(lambda s: s.rolling(3, min_periods=3).sum())
    cs["spend_3y_total"] = cs[[f"spend_3y_{c}" for c in POS_CODES]].sum(axis=1)
    cs["real_3y_total"] = cs[[f"real_3y_{c}" for c in POS_CODES]].sum(axis=1)
    cs["spend_3y_share_avg"] = grp["spend_1y_share_pct"].transform(lambda s: s.rolling(3, min_periods=3).mean())

    prev_s3 = grp["season"].shift(3)
    # Valid 3-year consecutive top-flight presence if season - shift(2) == 2
    valid_3y = (cs["season"] - grp["season"].shift(2)) == 2
    for c in POS_CODES:
        cs.loc[~valid_3y, [f"spend_3y_{c}", f"real_3y_{c}"]] = np.nan
    cs.loc[~valid_3y, ["spend_3y_total", "real_3y_total", "spend_3y_share_avg"]] = np.nan

    cs["base3_pts_38"] = np.where(cs["season"] - prev_s3 == 3, grp["pts_38"].shift(3), np.nan)
    cs["delta_3y_pts_38"] = cs["pts_38"] - cs["base3_pts_38"]
    cs["max_3y_ucl_score"] = np.where(valid_3y, grp["ucl_score"].transform(lambda s: s.rolling(3, min_periods=3).max()), np.nan)
    cs["won_3y_league"] = np.where(valid_3y, grp["is_league_champ"].transform(lambda s: s.rolling(3, min_periods=3).max()), np.nan)
    cs["season_label"] = cs["season"].apply(lambda y: f"{y%100:02d}/{(y+1)%100:02d}")

    # Attach club_season outcomes back onto individual transfers for rich filtering
    transfers_20yr = transfers_20yr.merge(
        cs[["season", "club_key", "pts_38", "rank", "is_league_champ", "is_top4", "ucl_stage", "ucl_score", "delta_1y_pts_38", "delta_3y_pts_38", "spend_1y_share_pct"]],
        on=["season", "club_key"],
        how="left"
    )

    cs.to_csv(PROC_DIR / "club_seasons_20yr.csv", index=False, encoding="utf-8-sig")
    transfers_20yr.to_csv(PROC_DIR / "transfers_20yr_4231.csv", index=False, encoding="utf-8-sig")
    print(f"\n[SAVED] {PROC_DIR / 'club_seasons_20yr.csv'} ({len(cs):,} rows)")
    print(f"[SAVED] {PROC_DIR / 'transfers_20yr_4231.csv'} ({len(transfers_20yr):,} rows)")

    # Print key comparison: Regular League vs Champions League & 1Y vs 3Y Rebuild!
    print("\n=== KEY INSIGHT CHECK: REGULAR LEAGUE vs CHAMPIONS LEAGUE (3-YEAR REBUILD PORTFOLIOS, TOP SPENDERS) ===")
    sub3 = cs.dropna(subset=["spend_3y_total", "delta_3y_pts_38"]).copy()
    sub3_big = sub3[sub3["spend_3y_share_avg"] >= 6.0].copy()  # Contender / Big-club tier
    sub3_big["top_pos_8"] = sub3_big[[f"real_3y_{c}" for c in POS_CODES]].idxmax(axis=1).str.replace("real_3y_", "")
    summary_8 = sub3_big.groupby("top_pos_8").agg(
        n=("club_key", "count"),
        avg_3y_real_m=("real_3y_total", "mean"),
        avg_pts38=("pts_38", "mean"),
        avg_delta_3y_pts=("delta_3y_pts_38", "mean"),
        league_title_pct=("is_league_champ", lambda s: s.mean()*100),
        ucl_sf_pct=("ucl_score", lambda s: (s >= 4).mean()*100),
        ucl_win_pct=("ucl_score", lambda s: (s == 6).mean()*100),
    ).round(2)
    print(summary_8.to_string())

    # Check Klopp's Liverpool specifically!
    print("\n=== KLOPP'S LIVERPOOL TRAJECTORY CHECK (2015-2025) ===")
    liv = cs[(cs["club_key"] == "liverpool") & (cs["season"].between(2015, 2025))][
        ["season_label", "pts_38", "rank", "ucl_stage", "spend_1y_total", "spend_3y_total", "delta_1y_pts_38", "delta_3y_pts_38", "spend_3y_GK", "spend_3y_CB", "spend_3y_DM", "spend_3y_WG", "spend_3y_ST"]
    ]
    print(liv.round(1).to_string(index=False))

if __name__ == "__main__":
    main()
