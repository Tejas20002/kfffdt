#!/usr/bin/env python3
"""Generates the redesigned KFFFDT static site into ./new  (run: python3 build_new.py)."""
import os, html, json, sys, datetime

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "new")
E = html.escape
PHONE1, PHONE2, MAIL = "98258 58919", "91065 82919", "kfffdt@gmail.com"
THIS_YEAR = datetime.date.today().year
SITE = "https://kfffdt.jaghitlabs.com/new/"   # public address of new/: link previews (WhatsApp, Facebook) need full image links. Change it when the site moves.
LEGAL_REGS = [("Trust Registration No.", "E-940 Kutch, 28.03.1989"), ("80G Certificate No.", "AAATK 7287 RF 2021401, 28.05.2021"), ("12AA Certificate No.", "AAATK 7287 RE 2021401, 28.05.2021"),
              ("80G(5) renewal", "AAATK7287R25AD02 – valid AY 2027-28 to 2031-32"), ("12AB(1)(b) renewal", "AAATK7287R25AD01 – valid AY 2027-28 to 2031-32"), ("PAN", "AAATK 7287 R"), ("CSR-1 Registration No.", "CSR00000198 / 02.04.2021"), ("NGO Darpan ID", "GJ/2021/0288976"),
              ("Annual auditor", "Jitendra Thacker & Associates"), ("Legal advisers", "I. H. Desai & Co. · Shri Atul I. Desai")]
# the account given in the Trust's 2026 brochure and "Brief about the KFFFDT" (an AU Small Finance Bank account on the old site is not in them)
BANKS = [("Bank of Baroda", "Vijay Nagar Branch, Lal Tekri, Bhuj 370001", "78160100013737", "BARB0VJBHUJ", "370012063")]
# UPI QR on the Legal page: UPI apps pay a bank account through the address "<account no.>@<IFSC>.ifsc.npci".
# The images (new/img/pay-qr.svg + .png) are made by data-src/make_pay_qr.py; the build stops if they don't match BANKS[0].
PAY_NAME = "Kutch Fodder Fruit and Forest Development Trust"

def pay_uri():
    from urllib.parse import quote
    _, _, ac, ifsc, _ = BANKS[0]
    return f"upi://pay?pa={ac}@{ifsc}.ifsc.npci&pn={quote(PAY_NAME)}&cu=INR"

def check_pay_qr():
    """A QR that pays an old account is worse than no QR, so a mismatch stops the build."""
    import xml.etree.ElementTree as ET
    svg, png = os.path.join(OUT, "img", "pay-qr.svg"), os.path.join(OUT, "img", "pay-qr.png")
    desc = ET.parse(svg).getroot().find("{http://www.w3.org/2000/svg}desc") if os.path.exists(svg) else None
    if desc is None or desc.text != pay_uri() or not os.path.exists(png):
        sys.exit("new/img/pay-qr.svg/.png missing or not for the account in BANKS – run: pip install segno && python3 data-src/make_pay_qr.py")

ADDR = "102, Kaushik Apartment, Bhanushali Nagar, Bhuj – Kutch, Gujarat 370001"

NAV = [("index.html", "Home"), ("about.html", "About"), ("projects.html", "Programs"),
       ("activities.html", "Impact"), ("gallery.html", "Gallery"), ("explore.html", "3D Explore"), ("updates.html", "Updates"), ("legal.html", "Legal"), ("contact.html", "Contact")]

PROGRAMS = {
 "water-conservation": dict(title="Water Conservation", img="g04", tag="Rain is rare in Kutch. We make every drop count.",
   intro="Kutch receives little rain, and most of it runs off. We build storage tanks, percolation tanks and check dams so that water stays in the village, and recharge groundwater.",
   figures=[("241", "rainwater harvesting structures"), ("₹882.97 lakh", "invested in them"), ("200+", "villages covered"), ("20,000+", "households benefited")], figures_src="KFFFDT brochure 2026",
   bullets=["Roof Top Rain Water Harvesting", "Artificial Ground Water Recharging", "Kutch Jal Mandir Abhiyan – revival of traditional drinking water sources", "Farm Bunding, Farm Pond", "Land ploughing for moisture conservation", "Guidance for micro-irrigation systems for better use of natural resources"],
   sections=[("Soil & moisture conservation", ["Contour trenches: 6,03,739 running metres", "Dry stone boulder structures: 20,788 cubic metres", "Farm bunding: 2,98,450 running metres for 585 farmer families, on about 4,680 acres"])],
   table=(["", "Description", "Numbers", "Rs. in Lacs"], [["a","Construction of Storage Tank","141","509.47"],["b","Construction of Percolation Tank","48","131.90"],["c","Construction of Check Dams","16","195.58"],["d","Construction of Sub Surface Check Dams","8","12.19"],["e","Roof Top Rain Water Harvesting","9","14.63"],["f","Artificial Ground Water Recharging Tube Wells","19","19.20"]])),
 "kutch-jal-mandir-abhiyan": dict(title="Kutch Jal Mandir Abhiyan", img="g11", tag="Reviving traditional drinking water sources with the community.",
   intro="Kutch averages 312 mm of rain over just 13 rainy days, and about 70% of it flows to the sea. Jal Mandir Abhiyan revives old village storage tanks (talavs) for drinking water, for recharging water sources and for all flora and fauna.",
   figures=[("392", "tanks revived"), ("196", "villages"), ("₹650.05 lakh", "total cost"), ("45%", "paid by the villagers")], figures_src="KFFFDT brochure 2026",
   sections=[("Where the tanks are", ["Lakhpat – declared 'no source' for drinking water – has more tanks than any other taluka", "In Bhuj taluka, 22 tanks at Sedata, Bharapar, Surajpar and Sanosara for village herds and wildlife", "Two tanks for camels from Sheh village in Lakhpat to the Bhachau coast, and one for wild asses at Hanuman Bet in Khadir", "A tank at Malu Wandh in Jatawada panchayat, Rapar – 49 km from Rapar, close to the border – for families living far from any town", "The 3D map shows every village with a tank from 2022 onwards"])],
   bullets=["Village selection: need based", "People's participation: must", "Panchayat resolution: must", "Project funds an excavator for 100–150 hours depending on site conditions", "Village community provides tractors to carry the excavated material (people's contribution)", "Excavated material strengthens existing bunds and is used in agriculture", "Daily work is logged in a work book; payment is by bank transfer only", "A name plate with project details and the donor's name is fixed at each site"],
   table=(["Season", "Tanks", "Project support (Rs. lakh)", "Villagers' share (Rs. lakh)", "Total (Rs. lakh)"], [["2012 – 2021","112","94.39","75.35","169.74"],["2022","160","128.63","134.50","263.13"],["2023 – 2024","61","62.25","43.83","106.08"],["Dec 2024 – June 2025","56","71.30","39.80","111.10"],["Total 2012 – 2025","389","356.57","293.48","650.05"]]),
   table_note="2022: 135 tanks were revived with the Trust and 25 more through linked schemes, where the Trust connected the village panchayat with other schemes and funders. The costs shown for 2022 are for the 135 tanks.",
   table2=(["No.", "Implementing agency", "Role"], [["1","Kutch Fodder Fruit & Forest Development Trust","Overall implementation and monitoring"],["2","Kutch Nav Nirman Abhiyan","Support agency"],["3","Setu Abhiyan","Village level support"],["4","Gram Panchayat","Village level support"],["5","Village Committee","Implementing & monitoring"]]),
   table3=(["No.", "Funding group", "Foundation"], [["1","Aarti Industries, Mumbai","Aarti Foundation"],["2","Leshark Global LLP, Tirupur (Tamil Nadu)","Concern India Foundation, Mumbai"],["3","Agrocel Industries Private Limited, Bhuj","Agrocel, Bhuj"],["4","Kutchhi Jain Foundation, Mumbai","Foundation"],["5","Shri Gunvantbhai Shah, Mumbai","Individual"],["6","Mitsu Chem Plast Ltd, Mumbai","Mitsu Foundation"],["7","Kachchhi Oswal Jain living in North America","KOJAINA"],["8","Many individual donors from Kachchhi Jain Mahajan","KVO Jain Mahajan"],["9","Meghdhar Welfare Foundation","Foundation"],["10","Shri Vishrambhai Patel, Surya Varsani Academy, Kutch","Individual"]]),
   note="Season figures: Jal Mandir records 2012–2025. In 2022 alone 160 tanks were revived – 135 with the Trust and 25 through linked schemes such as Sujalam Sufalam – and the villagers paid 51% of that season's cost."),
 "agriculture-development": dict(title="Agriculture Development", img="g16", tag="Seeds, soil and fodder for rainfed farmers.",
   intro="Support for rainfed farmers through traditional seeds, chemical-free farming, soil and water testing, fodder security and grazing land development.",
   figures=[("84,800 kg", "native seed to 3,360 farmers"), ("2,860", "farmers at 3 Bio Resource Centres"), ("18 lakh+", "Napier cuttings to 1,464 farmers"), ("12,000+", "native trees at 15 sites")], figures_src="KFFFDT brochure 2026",
   sections=[
     ("Krishi Seva Kendras – field centres", ["Samriddhi Krishi Seva Kendra, Nani Khakhar (Mandvi) – with Tata Power", "Wel Netrutva Krishi Seva Kendra, Nani Nagalpar (Anjar) – with Welspun Foundation", "Khadir Vistar Vikas Kendra, Ratanpar (Bhachau) – with Aarti Foundation", "A Farmer Producer Company at Kothara with 438 farmers", "Samriddhi Agri Services: a market platform for chemical-free farm produce"]),
     ("Anmol Beej Bank – largest traditional seed bank of Gujarat", ["Conservation and promotion of traditional seeds", "Distribution of fodder seeds to rainfed farmers for dry fodder security", "Support traditional seed grower farmers", "Encourage rainfed farmers to use traditional instead of hybrid seeds", "Native seeds kept: jowar, bajra, moong, til, guvar and math (moth), with local varieties such as Kavasiyo and Bhuratiyo bajra", "84,800 kg of seed given to 3,360 farmers so far, for about 21,200 acres; 28,868 kg in 2022–23 alone", "More than 160 dryland farmers now grow native seed themselves"]),
     ("Farm Bunding & Farm Pond", ["Farm bunding for in-situ moisture conservation and to prevent soil erosion", "Farm ponds to store rainwater for critical irrigation if rain is delayed"]),
     ("Bio Resource Centres – first of their kind in Gujarat", ["Three centres: Samriddhi at Nani Khakhar (Mandvi), Wel Netrutva at Nani Nagalpar (Anjar, opened August 2023) and SPM Farm on Punadi Road (Mandvi)", "Low-cost bio-inputs: Micro BX for soil life, Micro BXP for crop protection, Bhu Shakti granular manure, micronutrient kits and nano nutrients", "Training in natural farming, composting and making bio-inputs, with demonstration plots on farmers' fields", "2,860 farmers in 51+ villages; for them, fertiliser cost fell 88%, production rose 26% and income 41% on average"]),
     ("Integrated Pest Management", ["At Pantiya (Anjar), with Welspun Foundation, farmers protect their crops on 350 acres with pheromone and sticky traps instead of pesticide – a first in Kutch", "In all: 185+ farmers, 925 acres, 15+ villages; pesticide cost down 67%"]),
     ("Soil & Water Testing", ["Lab at Krishi Sewa Kendra testing EC, TDS, pH of irrigation water and EC, pH, organic carbon of soil", "Macro and micro nutrient testing via GSFC and IFFCO laboratories", "Area-specific micro-nutrient consortia for better production"]),
     ("Bio Gas Plants & Composting of Agriculture Waste", ["Linkage with Government and CSR projects", "Demonstration of composting agricultural waste using various bacteria"]),
     ("Green Fodder Security", ["Distribution of Napier Hybrid Bajra cuttings to irrigated farmers for green fodder security at farm level", "18 lakh+ cuttings to 1,464 farmers – an estimated 1,360 tonnes of green fodder a year"]),
     ("Grazing Land Development", ["Gando Baval (Prosopis juliflora) is removed, the land is levelled, fenced and sown with jowar, Napier grass and maize, with water for drip irrigation", "The Gram Panchayat owns the land; the village's Gauseva Samiti runs and protects it", "4 villages, 160 acres, 4,500+ animals benefited", "Pilot at Nani Khakhar (Mandvi) with Tata Power", "Bhada (Mandvi): 125 acres of gauchar revived; Napier and jowar on 40 acres for four years, 200 gunda trees, micro-drip on 15 acres with Concern India Foundation and Reliance Foundation – and the village now sells 700 litres of milk a day"]),
     ("Tree Plantation", ["On Gram Panchayat land: the Trust clears Gando Baval, prepares the land, fences it and provides compost; the village digs pits, brings saplings from the Forest Department nurseries, plants and waters them", "90% of the trees are native and give fruit and fodder for birds and wildlife", "Villages: Kumbhardi and Jangi (Bhachau); Budharmora, Ajapar and Nagalpar (Anjar); Nani Khakhar, Moti Khakhar, Nana Bhadiya and Bhada (Mandvi); Bhuj Military Station and the Chamunda Mataji temple at Sanosara (Bhuj)", "With the Indian Army at Bhuj, with Galaxy Surfactants", "12,000+ native trees at 15 sites; 35,000+ seed balls broadcast on open land"])]),
 "animal-health-care": dict(title="Animal Health Care", img="g13", tag="Healthy livestock, healthy families.",
   intro="Pashupalak Mitra animal health care centres serve pastoral communities, with a focus on preventing Brucella disease.",
   figures=[("25,000+", "animals cared for in the lumpy outbreak (Mandvi, Mundra)"), ("25", "Abdasa villages in brucellosis control with NDDB"), ("3", "livestock service centres"), ("20", "villages' milk centres with our herders' handbook")], figures_src="KFFFDT brochure 2026; Divya Bhaskar",
   sections=[("Brucellosis control", ["Started with the National Dairy Development Board in 25 villages of Abdasa, then extended to Mandvi and Mundra with Tata Power and Adani Foundation", "Kutch's programme with NDDB, Kutch Nav Nirman Abhiyan and partner NGOs has vaccinated more than 45,000 female animals since 2012", "100% vaccination completed in Moti Bhujpur, Nani Bhujpur and Pratappar (Mundra)"]),
             ("Pashupalak Mitra", ["First animal-health centre at Kothara (Abdasa); livestock service centres at Kothara, Nani Khakhar and Ratanpar (Khadir)", "A mobile vet van for about 17 villages of Mandvi and Mundra, with Tata Power", "Vaccination against FMD, HS and brucellosis, deworming, drenching of small ruminants, artificial insemination and primary care", "2024: a handbook of traditional remedies and good animal husbandry, with Welspun Foundation, for the milk collection centres of 20 villages"])],
   bullets=["Vaccination of female calves – cattle & buffaloes", "Milk and blood sample collection and testing – animal Brucella", "Human blood collection and testing – human Brucella", "Community-level awareness about Brucella", "Deworming, drenching and primary health care of small ruminants", "Primary health care and awareness during the Lumpy virus attack"],
   note="Partners: National Dairy Development Board, Government Animal Health Dept., Indian Immunological Laboratory (Hyderabad), Shri Krishna Medical College, Karamsad."),
 "natural-disaster-management": dict(title="Natural Disaster Management", img="g21", tag="Relief and rebuilding when disaster strikes.",
   intro="From the 2001 Kutch earthquake to COVID-19, the Trust has coordinated with disaster authorities to deliver relief and rebuild.",
   sections=[
     ("Cyclone – 1999", ["Relief work for the families of Abdasa hit by the cyclone"]),
     ("Heavy rain and cyclones", ["Safe disposal of animal carcasses", "Ration kits and tarpaulin sheets", "Primary survey of damaged houses, with the Disaster Management Authority"]),
     ("Kutch Earthquake – 2001", ["Distribution of tarpaulin sheets and relief materials", "Primary survey of damaged houses", "Coordination with Disaster Management Authority", "Temporary shelters for affected families", "134 permanent houses built and 24 repaired/retrofitted; primary school, community centre, drinking water scheme, 100% sanitation and solar street lights, with support of Castrol Oil India Limited"]),
     ("COVID-19", ["Awareness among village communities; posters at village level", "Primary health kits", "Oxygen concentrators at cluster level", "Ration kits for poor families"])]),
 "decentralized-drinking-water-supply-scheme-project": dict(title="Decentralized Drinking Water Supply", img="g22", tag="Community-managed drinking water and sanitation.",
   intro="Community Managed Drinking & Sanitation Programme under the WASMO project.",
   bullets=["Decentralised drinking-water schemes in more than 56 villages of Abdasa, Nakhatrana and Lakhpat, with WASMO (a Government of India and Gujarat scheme)", "Each village water committee (pani samiti) plans, builds and runs its own scheme", "Drinking-water quality training at pani samiti level", "Artificial recharge of the drinking-water sources of village and regional schemes", "Roof top rain water harvesting at school level", "Awareness on village-level cleanliness and total sanitation for Nirmal Gram – Swachh Bharat Mission"],
   note="In 2007 Kandhay Juth Gram Panchayat (Abdasa), where the Trust had worked for years, became Abdasa's first Nirmal Gram and won the national Nirmal Gram Puraskar for total sanitation."),
 "primary-education-for-unreached-community": dict(title="Primary Education for the Unreached", img="g20", tag="Van Shala – schools where none existed.",
   intro="Education: reaching the unreached. Van Shala (forest school) at Kalara Wandh, Lakhpat – Kutch.",
   sections=[("Schools", ["Van Shala for Maldhari (herder) children at Kalara Wandh, Lakhpat: the school began in 2017; it now has three rooms and 60 pupils in classes 1–8, with support from Concern India Foundation and Setu Abhiyan", "In June 2025 the teacher and pupils planted 2,000 trees around it – the 'Sundar Van Bal Vatika'", "Agariya (Sagar) Shala for the children of salt-pan workers at Kadol, in the Rann of Kutch", "Teachers for primary and secondary schools in remote areas", "Digital literacy and vocational training at Bidada (Mandvi), with Head Held High, Bangalore"]),
             ("Community development & infrastructure", ["Village plans with roads, school repairs and water storage tanks, with Powerica Renewable Infra (CSR)", "New homes for Parkara Koli families in Rapar taluka (Parkara Awas Yojana), with Kutch Nav Nirman Abhiyan", "Food security for Parkara Koli families by improving their farm land, with Concern India Foundation"])]),
}
ORDER = ["water-conservation", "kutch-jal-mandir-abhiyan", "agriculture-development", "animal-health-care", "decentralized-drinking-water-supply-scheme-project", "natural-disaster-management", "primary-education-for-unreached-community"]

ACT = [
 ("Water conservation", "", "", [("Storage tanks / check dams","141 nos","509.47"),("Percolation tanks","48 nos","131.90"),("Underground check dams","8 nos","12.19"),("Kutch Jal Mandir Abhiyan, 2012–2025","389 nos","650.05"),("Raising capacity of minor irrigation scheme","1 no","8.45"),("Renovation of storage tanks","6 nos","19.56"),("Cement concrete check dams","16 nos","195.58"),("Recharge tube wells","19 nos","19.20"),("Farm ponds","134 nos","33.50")]),
 ("Soil & moisture conservation", "", "", [("Contour & staggered trenches","603,739 RMt","29.25"),("Loose boulder check dams","20,788 CMt","21.81"),("Farm bunding","204,150 RMt","41.38")]),
 ("WASMO – village water supply schemes", "", "", [("Villages","37","601.25"),("Drinking water wells","7 nos","4.94"),("Roof top rain water harvesting","9 nos","14.63")]),
 ("Reconstruction of earthquake-affected villages", "", "", [("Temporary shelters","174 nos","13.05"),("Permanent shelters & other infrastructure","1 village","164.35"),("Model housing project","3 nos","12.25")]),
 ("Agriculture & fodder development", "", "", [("Promotion of horticulture","21,725 plants","4.30"),("Fodder security project","1,090 farmers","21.80"),("Fodder bank","1 no","1.63"),("Gauchar land development","170 acres","37.80"),("Agriculture extension project","1,400 farmers","65.85"),("Promotion of NB21 as green fodder","1,421,800 cuttings","21.33"),("Anmol Deshi Beej Bank","2 projects","65.00"),("Tree plantation","8 projects","26.25"),("Bio Resource Centre","1,870 farmers","34.50"),("Samriddhi Krishi Seva Kendra","1 centre","24.50"),("Fodder storage shed","278 farmers","17.47")]),
]
# amounts in Rs. lakh; each group's subtotal and the grand total are added up from the rows
ACT_SUM = {name: round(sum(float(c.replace(",", "")) for _, _, c in items), 2) for name, _, _, items in ACT}
ACT_TOTAL = round(sum(ACT_SUM.values()), 2)
ACT_WATER_N = sum(int(q.split()[0].replace(",", "")) for _, q, _ in ACT[0][3] if q.split()[-1] in ("no", "nos"))   # water structures
lakh = lambda v: "{:,.2f}".format(v)
FUNDERS = ["Ministry of Rural Development, GoI", "Ministry of Wasteland Development, GoI", "Ministry of Water Resources, GoG", "Castrol India", "UNDP – ABHIYAN", "WASMO", "Aarti Foundation", "Concern India Foundation", "Adani Foundation", "TATA Power CSR", "NDDB", "Agrocel"]
GALLERY = ["g%02d" % i for i in range(1, 20)]

CSS = """
:root{--ink:#1d2a1f;--muted:#5d6a5e;--green:#2e5b3b;--green2:#3f7a4f;--ochre:#c98a2b;--clay:#a4492b;--sand:#f7f1e3;--sand2:#efe5cf;--card:#fffdf8;--line:#e3d9c0;--r:18px}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font:17px/1.65 Inter,system-ui,sans-serif;color:var(--ink);background:var(--sand)}
h1,h2,h3{font-family:Fraunces,Georgia,serif;line-height:1.15;margin:0 0 .5em;font-weight:700}
h1{font-size:clamp(2.2rem,5.5vw,4rem)}h2{font-size:clamp(1.7rem,3.4vw,2.5rem)}h3{font-size:1.25rem}
a{color:var(--green);text-decoration:none}img{max-width:100%;display:block}
.wrap{max-width:1180px;margin:0 auto;padding:0 20px}
header{position:sticky;top:0;z-index:50;background:rgba(247,241,227,.92);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.bar{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:10px 20px;max-width:1180px;margin:0 auto}
.bar img{height:46px;width:auto}
nav{display:flex;gap:4px;flex-wrap:wrap}nav a{padding:8px 13px;border-radius:99px;color:var(--ink);font-weight:500;font-size:.95rem}
nav a:hover,nav a.on{background:var(--green);color:#fff}
.burger{display:none;background:none;border:1px solid var(--line);border-radius:10px;padding:8px 12px;font-size:1.1rem}
.btn{display:inline-block;background:var(--ochre);color:#231a05;font-weight:600;padding:13px 26px;border-radius:99px;transition:.2s}
.btn:hover{transform:translateY(-2px);background:#dc9a37}.btn.alt{background:transparent;border:2px solid #fff;color:#fff}
.hero{position:relative;min-height:84vh;display:flex;align-items:flex-end;color:#fff;background:#243;overflow:hidden}
.hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.hero:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,25,14,.15),rgba(10,25,14,.82))}
.hero .wrap{position:relative;z-index:2;padding-bottom:70px}.hero p{max-width:640px;font-size:1.2rem;opacity:.95}
.kick{text-transform:uppercase;letter-spacing:.16em;font-size:.78rem;font-weight:600;color:var(--ochre)}
.hero .kick{color:#f0c46f}
section{padding:80px 0}.alt-bg{background:var(--sand2)}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:-50px;position:relative;z-index:5}
.stat{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:26px;box-shadow:0 14px 30px -18px rgba(0,0,0,.35)}
.stat b{display:block;font:700 2.3rem Fraunces,serif;color:var(--green)}.stat span{color:var(--muted);font-size:.95rem}
.grid{display:grid;gap:22px}.g3{grid-template-columns:repeat(3,1fr)}.g2{grid-template-columns:1fr 1fr}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--r);overflow:hidden;transition:.25s;display:flex;flex-direction:column}
.card:hover{transform:translateY(-5px);box-shadow:0 18px 34px -20px rgba(0,0,0,.4)}
.card img{aspect-ratio:16/10;object-fit:cover;width:100%}.card div{padding:20px 22px 24px}.card p{color:var(--muted);margin:.2em 0 .8em}
.more{font-weight:600}
.split{display:grid;grid-template-columns:1fr 1fr;gap:50px;align-items:center}.split img{border-radius:var(--r)}
.mv{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:24px}
.mv div{background:var(--green);color:#fff;border-radius:var(--r);padding:26px}.mv div:last-child{background:var(--clay)}.mv h3{color:#f6dca0}
.page-hero{background:var(--green);color:#fff;padding:70px 0 60px;position:relative;overflow:hidden}
.page-hero.img{padding:110px 0 70px}.page-hero.img img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.35}
.page-hero .wrap{position:relative}.page-hero p{max-width:680px;font-size:1.15rem;opacity:.92}
.list{list-style:none;padding:0;margin:0;display:grid;gap:10px}
.list li{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:13px 16px 13px 46px;position:relative}
.list li:before{content:"";position:absolute;left:16px;top:20px;width:14px;height:14px;border-radius:50%;background:var(--ochre)}
.tw{overflow-x:auto;border:1px solid var(--line);border-radius:var(--r);background:var(--card);margin:22px 0}
table{border-collapse:collapse;width:100%;font-size:.95rem}th,td{padding:12px 16px;text-align:left;border-bottom:1px solid var(--line)}
th{background:var(--sand2);font-weight:600;white-space:nowrap}tr:last-child td{border-bottom:0}td.n,th.n{text-align:right;white-space:nowrap}
tr.sub td{background:#f3ead3;font-weight:700}
.gal{columns:3;column-gap:14px}.gal a{display:block;margin-bottom:14px;border-radius:14px;overflow:hidden}.gal img{width:100%;transition:.4s}.gal a:hover img{transform:scale(1.05)}
.lb{position:fixed;inset:0;background:rgba(0,0,0,.92);display:none;align-items:center;justify-content:center;z-index:99;cursor:zoom-out}.lb.on{display:flex}.lb img{max-width:94vw;max-height:92vh;border-radius:8px}
.chips{display:flex;flex-wrap:wrap;gap:10px}.chips span{background:var(--card);border:1px solid var(--line);padding:9px 16px;border-radius:99px;font-size:.92rem}
.cta{background:var(--green);color:#fff;border-radius:28px;padding:56px;text-align:center}.cta p{max-width:560px;margin:0 auto 24px}
form{display:grid;gap:14px}input,textarea{font:inherit;padding:14px 16px;border:1px solid var(--line);border-radius:12px;background:#fff;width:100%}
.info{display:grid;gap:14px}.info div{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 20px}.info b{display:block;color:var(--green)}
.ft{position:relative;background:#16241a;color:#c9d4c9;padding:30px 0 0;margin-top:70px;font-size:.96rem}
.ft>.wave{top:-69px;bottom:auto}
.ft a{color:#e9d9a8}.ft h4{color:#fff;margin:0 0 14px;font:700 1.15rem Fraunces,serif}
.ft-cta{position:relative;overflow:hidden;display:flex;align-items:center;justify-content:space-between;gap:28px;flex-wrap:wrap;padding:44px 48px;border-radius:28px;background:linear-gradient(120deg,#2e5b3b,#3f7a4f 60%,#4f8a5c);box-shadow:0 30px 60px -30px rgba(0,0,0,.7);margin-bottom:60px}
.ft-cta>*{position:relative;z-index:1}.ft-cta h3{color:#fff;font:700 clamp(1.5rem,3vw,2.2rem)/1.2 Fraunces,serif;margin:.25em 0 .3em;max-width:620px}.ft-cta p{margin:0;color:rgba(255,255,255,.82)}
.ft-cta .kick{color:#f0c46f}.ft-cta-b{display:flex;gap:12px;flex-wrap:wrap}.ft-cta-b .btn{display:inline-flex;align-items:center;gap:8px}.ft-cta-b svg{width:17px;height:17px}
.ft-rip{position:absolute;right:-60px;top:50%;width:0;height:0;z-index:0}.ft-rip i{position:absolute;left:-160px;top:-160px;width:320px;height:320px;border-radius:50%;border:2px solid rgba(240,196,111,.35);opacity:0;animation:rp2 6s ease-out infinite}
.ft-rip i:nth-child(2){animation-delay:2s}.ft-rip i:nth-child(3){animation-delay:4s}
.ft-grid{display:grid;grid-template-columns:1.5fr 1.1fr .9fr 1.4fr;gap:44px}
.ft-logo{display:inline-block;background:#fff;padding:10px 14px;border-radius:14px;margin-bottom:16px}.ft-logo img{height:50px;display:block}
.ft-brand p{margin:0 0 18px;max-width:330px}
.ft-badges{display:flex;flex-wrap:wrap;gap:8px}.ft-badges a{font-size:.78rem;font-weight:700;letter-spacing:.06em;padding:6px 12px;border-radius:99px;border:1px solid rgba(240,196,111,.4);color:#f0c46f;transition:.2s}.ft-badges a:hover{background:#f0c46f;color:#16241a}
.ft-links{list-style:none;margin:0;padding:0;display:grid;gap:9px}
.ft-links a{color:#c9d4c9;background:linear-gradient(#f0c46f,#f0c46f) 0 100%/0 1px no-repeat;padding-bottom:2px;transition:color .2s,background-size .3s}.ft-links a:hover{color:#fff;background-size:100% 1px}
.ft-contact{list-style:none;margin:0;padding:0;display:grid;gap:14px}.ft-contact li{display:flex;gap:12px;align-items:flex-start}
.ft-contact svg{width:18px;height:18px;flex:none;margin-top:3px;color:#f0c46f}
.ft-bottom{margin-top:52px;padding:20px 0 24px;border-top:1px solid #2c3d30;display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;font-size:.86rem}
.ft-bl{display:flex;gap:18px;align-items:center;flex-wrap:wrap}
.totop{display:inline-flex;align-items:center;gap:8px;font:600 .86rem Inter,sans-serif;color:#16241a;background:#f0c46f;border:0;border-radius:99px;padding:8px 16px;cursor:pointer;transition:.2s}
.totop svg{width:12px;height:15px;transition:transform .3s}.totop:hover{background:#fff}.totop:hover svg{transform:translateY(-4px)}
@media(max-width:900px){.ft-grid{grid-template-columns:1fr 1fr;gap:34px}.ft-brand{grid-column:1/-1}.ft-cta{padding:32px 24px}}
@media(max-width:560px){.ft-grid{grid-template-columns:1fr}.ft-bottom{flex-direction:column;align-items:flex-start}}
.reveal{opacity:0;transform:translateY(22px);transition:.7s}.reveal.in{opacity:1;transform:none}
/* --- motion: water / rain / growth concepts --- */
@keyframes kb{from{transform:scale(1)}to{transform:scale(1.13) translate(-1.5%,-1%)}}
.hero img{animation:kb 26s ease-in-out infinite alternate}
canvas.rain{position:absolute;inset:0;width:100%;height:100%;z-index:2;pointer-events:none}
.hero h1 span{display:inline-block;opacity:0;transform:translateY(30px)}.slide.on h1 span{animation:up .9s cubic-bezier(.2,.8,.2,1) forwards}
@keyframes up{to{opacity:1;transform:none}}
.hero .kick,.hero p,.hero .btn{opacity:0}.slide.on .kick,.slide.on p,.slide.on .btn{animation:up 1s .9s forwards}
.wave{position:absolute;left:0;right:0;bottom:-1px;height:70px;z-index:3;overflow:hidden;line-height:0}
.wave svg{width:200%;height:100%;animation:wv 14s linear infinite}.wave svg+svg{position:absolute;left:0;top:0;opacity:.45;animation-duration:22s;animation-direction:reverse}
@keyframes wv{to{transform:translateX(-50%)}}
.page-hero .wave{height:44px}
.sub-h{max-width:640px;margin:0 auto 34px;text-align:center}.sub-h p{color:var(--muted)}
.rain-box{display:grid;grid-template-columns:1.1fr .9fr;gap:50px;align-items:center}
.dots{display:grid;grid-template-columns:repeat(10,1fr);gap:9px;max-width:400px;margin:0 auto}
.dots i{aspect-ratio:1;border-radius:50% 50% 50% 0;transform:rotate(-45deg);background:#5fa8d3;display:block}
.dots.play i.sea{animation:drain 1.5s ease-in var(--d) forwards}
.dots.play i.keep{animation:keepit 1s 2.5s forwards}
.legend{display:flex;gap:22px;flex-wrap:wrap;margin-top:22px;font-size:.95rem}.legend b{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:7px}
.tank{width:100%;max-width:240px;margin:0 auto;display:block}
.tank .water{transform:translateY(140px);transition:transform 3.4s cubic-bezier(.25,.8,.3,1) .4s}.in .tank .water{transform:translateY(0)}
.tank .wv{animation:wv2 5s linear infinite}@keyframes wv2{to{transform:translateX(-80px)}}
.tl{position:relative;max-width:860px;margin:0 auto;padding:10px 0}
.tl:before,.tl .fill{content:"";position:absolute;left:50%;top:0;width:4px;margin-left:-2px;border-radius:4px;background:var(--line)}.tl:before{bottom:0}
.tl .fill{background:linear-gradient(var(--green2),var(--green2) calc(100% - 160px),#5fa8d3);height:calc(var(--p,0)*100%);z-index:1}
.tl .drop{position:absolute;left:50%;top:calc(var(--p,0)*100%);z-index:4;width:24px;height:31px;margin:-32px 0 0 -12px;pointer-events:none;opacity:0;transition:opacity .35s;filter:drop-shadow(0 3px 4px rgba(30,90,130,.35))}
.tl.run .drop{opacity:1}.tl .drop svg{display:block;width:100%;height:100%;transform-origin:50% 100%;animation:dropbob 1.4s ease-in-out infinite}
@keyframes dropbob{50%{transform:translateY(-2px) scale(.94,1.07)}}
.ev:before{content:"";position:absolute;right:-9px;top:6px;width:18px;height:18px;border-radius:50%;border:2px solid #5fa8d3;opacity:0;z-index:1;pointer-events:none}.ev.alt:before{right:auto;left:-9px}
.ev.hit:before{animation:ripple 1.1s ease-out}@keyframes ripple{0%{opacity:.95;transform:scale(1)}100%{opacity:0;transform:scale(3.4)}}
.tl .ev.reveal{opacity:0;transform:scale(.55);transform-origin:100% 15px;transition:opacity .55s,transform .85s cubic-bezier(.2,.8,.2,1)}
.tl .ev.reveal.alt{transform:scale(.55);transform-origin:0 15px}.tl .ev.reveal.in{opacity:1;transform:none}
.tlsw{display:flex;flex-direction:row-reverse;align-items:center;gap:8px;margin:5px 0 1px}.ev.alt .tlsw{flex-direction:row}
.tls{display:block;flex:none;height:5px;width:var(--w);border-radius:5px;background:linear-gradient(270deg,var(--green2),#5fa8d3);transform:scaleX(0);transform-origin:100% 50%;transition:transform 1.1s cubic-bezier(.2,.8,.2,1) .4s}
.ev.alt .tls{background:linear-gradient(90deg,var(--green2),#5fa8d3);transform-origin:0 50%}.tls.on{-webkit-mask:linear-gradient(270deg,#000 70%,transparent);mask:linear-gradient(270deg,#000 70%,transparent)}
.ev.alt .tls.on{-webkit-mask:linear-gradient(90deg,#000 70%,transparent);mask:linear-gradient(90deg,#000 70%,transparent)}.ev.in .tls{transform:none}
.tlsw small{font:600 .72rem/1 Inter,sans-serif;color:var(--muted);opacity:0;transition:opacity .5s 1.2s}.ev.in .tlsw small{opacity:1}
.ev[data-t=event].in .tlt{animation:tpulse 1s .5s ease-out both}@keyframes tpulse{0%{transform:scale(.7);box-shadow:0 0 0 0 rgba(201,138,43,.55)}45%{transform:scale(1.14)}100%{transform:none;box-shadow:0 0 0 14px rgba(201,138,43,0)}}
.ev{position:relative;width:50%;padding:0 44px 46px 0;text-align:right}.ev.alt{margin-left:50%;padding:0 0 46px 44px;text-align:left}.ev[hidden]{display:none}
.tlk{margin-top:14px}
.tlk summary{display:inline-flex;align-items:center;gap:9px;cursor:pointer;list-style:none;font:600 .86rem/1.4 Inter,sans-serif;color:#875a12;background:#f6e6c8;border-radius:99px;padding:7px 16px;transition:background .2s}
.tlk summary::-webkit-details-marker{display:none}.tlk summary:hover{background:#f0d9ad}
.tlk summary:focus-visible{outline:2px solid var(--ochre);outline-offset:2px}
.tlk summary:before{content:"";width:7px;height:7px;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:translateY(-2px) rotate(45deg);transition:transform .25s}
.tlk[open] summary:before{transform:translateY(2px) rotate(-135deg)}
.tlk .h,.tlk[open] .s{display:none}.tlk[open] .h{display:inline}
.tlk ol{list-style:none;margin:12px 0 0;padding:0;display:grid;gap:10px;text-align:left}
.tlk[open] ol{animation:tlkin .35s ease-out}
@keyframes tlkin{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:none}}
.tlk li{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--ochre);border-radius:12px;padding:12px 15px}
.ev .tlk li b{font:700 .98rem Fraunces,serif;color:var(--clay)}
.tlk li h4{margin:.15em 0 .2em;font-size:1rem}.tlk li p{margin:0;font-size:.93rem}
.ev .tlk .tlm{justify-content:flex-start}
.ev:after{content:"";position:absolute;right:-9px;top:6px;width:18px;height:18px;border-radius:50%;background:var(--card);border:4px solid var(--ochre);z-index:2;transition:.5s}
.ev.alt:after{right:auto;left:-9px}.ev.hit:after{background:var(--green);border-color:var(--green);box-shadow:0 0 0 8px rgba(63,122,79,.18)}
.ev.hit[data-t=event]:after{background:var(--ochre);border-color:var(--ochre);box-shadow:0 0 0 8px rgba(201,138,43,.2)}
.ev b{font:700 1.7rem Fraunces,serif;color:var(--clay);display:block}.ev p{margin:.2em 0 0;color:var(--muted)}
.ev h3{font-size:1.2rem;margin:.25em 0 .15em}.tlt{display:inline-block;margin-top:4px;padding:2px 10px;border-radius:99px;font:700 .68rem/1.7 Inter,sans-serif;letter-spacing:.09em;text-transform:uppercase}
.tlt.t-project{background:#dfeee2;color:var(--green)}.tlt.t-event{background:#f6e6c8;color:#875a12}
.tlm{display:flex;flex-wrap:wrap;align-items:center;justify-content:flex-end;gap:4px 14px;margin-top:8px;font-size:.8rem;color:var(--muted)}.ev.alt .tlm{justify-content:flex-start}
.tlp{display:inline-flex;align-items:center;gap:5px;font-weight:600}.tlp svg{width:14px;height:14px;flex:none}a.tlp:hover{text-decoration:underline}.tlm small{font-size:.76rem;opacity:.85}
.tl-more{text-align:center;margin:10px 0 0}#timeline{scroll-margin-top:60px}#timeline .fchips{justify-content:center}
.sprout{width:46px;height:46px;vertical-align:middle;margin-right:8px}.sprout path{stroke-dasharray:60;stroke-dashoffset:60}.in .sprout path,.in.sprout path{animation:dr 1.8s .3s forwards}@keyframes dr{to{stroke-dashoffset:0}}
.leaf-f{position:absolute;top:-30px;width:22px;height:22px;opacity:.0;background:var(--green2);border-radius:0 100% 0 100%;animation:fall linear infinite}
@keyframes fall{0%{transform:translate(0,0) rotate(0);opacity:0}10%{opacity:.5}100%{transform:translate(80px,520px) rotate(300deg);opacity:0}}
.cta{position:relative;overflow:hidden}.cta>*{position:relative;z-index:1}
.map{border:1px solid var(--line);border-radius:var(--r);overflow:hidden;background:var(--card)}.map iframe{width:100%;height:420px;border:0;display:block}
.map .tabs{display:flex;gap:8px;padding:12px;flex-wrap:wrap;border-bottom:1px solid var(--line)}
.map .tabs button{font:inherit;font-size:.92rem;padding:8px 16px;border-radius:99px;border:1px solid var(--line);background:var(--sand);cursor:pointer}.map .tabs button.on{background:var(--green);color:#fff;border-color:var(--green)}
.req{color:var(--clay)}.fr{display:grid;grid-template-columns:1fr 1fr;gap:14px}
@media(max-width:900px){.rain-box,.fr{grid-template-columns:1fr}.tl:before,.tl .fill{left:14px}.ev,.ev.alt{width:100%;margin-left:0;padding:0 0 38px 44px;text-align:left}.ev:after,.ev.alt:after,.ev:before,.ev.alt:before{left:5px;right:auto}.tl .drop{left:16px}
.tl .ev.reveal,.tl .ev.reveal.alt{transform:scale(.55);transform-origin:0 15px}.tl .ev.reveal.in,.tl .ev.reveal.alt.in{transform:none}.tlsw,.ev.alt .tlsw{flex-direction:row}.tls,.ev.alt .tls{background:linear-gradient(90deg,var(--green2),#5fa8d3);transform-origin:0 50%}
.tls.on,.ev.alt .tls.on{-webkit-mask:linear-gradient(90deg,#000 70%,transparent);mask:linear-gradient(90deg,#000 70%,transparent)}.ev .tlm{justify-content:flex-start}#timeline .fchips{justify-content:flex-start}.hero{min-height:78vh}}
/* --- hero slider: 5 slides, each with its own effect --- */
.hero.slider:after{display:none}
.slide{position:absolute;inset:0;display:flex;align-items:flex-end;opacity:0;visibility:hidden;transition:opacity 1.1s,visibility 0s 1.1s}
.slide.on{opacity:1;visibility:visible;transition:opacity 1.1s}
.slide:before{content:"";position:absolute;inset:0;z-index:1;background:linear-gradient(180deg,rgba(10,25,14,.15),rgba(10,25,14,.82))}
.slide .wrap{z-index:3;width:100%}
.fx{position:absolute;pointer-events:none;z-index:2}
/* 2 · tank water rising */
.fx-rise{left:0;right:0;bottom:0;height:46%;transform:translateY(100%);background:linear-gradient(180deg,rgba(95,168,211,.5),rgba(26,86,135,.78));transition:transform 6s cubic-bezier(.2,.7,.2,1) .5s}
.slide.on .fx-rise{transform:none}
.fx-rise svg{position:absolute;left:0;top:-39px;width:200%;height:40px;animation:wv 9s linear infinite}.fx-rise svg+svg{top:-30px;opacity:.5;animation-duration:14s;animation-direction:reverse}
/* 3 · seeds and leaves falling */
.fx-leaves{inset:0;overflow:hidden}
.lf{position:absolute;top:-40px;left:var(--x);width:var(--s);height:var(--s);background:var(--c);border-radius:0 100% 0 100%;opacity:0;animation:lfall var(--t) linear infinite;animation-delay:var(--d);animation-play-state:paused}
.slide.on .lf{animation-play-state:running}
@keyframes lfall{0%{transform:translate(0,0) rotate(0);opacity:0}8%{opacity:.85}30%{transform:translate(50px,30vh) rotate(140deg)}60%{transform:translate(-30px,60vh) rotate(300deg)}100%{transform:translate(70px,105vh) rotate(520deg);opacity:.2}}
/* 4 · grass swaying */
.grass{left:0;right:0;bottom:0;height:190px;overflow:hidden}
.grass i{position:absolute;bottom:0;left:var(--x);width:9px;height:var(--h);background:linear-gradient(0deg,#2e5b3b,var(--g));clip-path:polygon(50% 0,100% 100%,0 100%);transform-origin:50% 100%;animation:sway var(--t) ease-in-out infinite alternate;animation-delay:var(--d);animation-play-state:paused}
.slide.on .grass i{animation-play-state:running}
@keyframes sway{from{transform:rotate(-7deg)}to{transform:rotate(8deg)}}
/* 5 · villages connecting: a left shade for the text, and a canvas where village dots light up and join (JS below) */
.fx-shade{inset:0;background:linear-gradient(90deg,rgba(10,25,14,.5),rgba(10,25,14,0) 60%)}
canvas.net{position:absolute;inset:0;width:100%;height:100%;z-index:2;pointer-events:none}
@keyframes spin{to{transform:rotate(360deg)}}
/* controls */
.hctl{position:absolute;z-index:6;right:max(20px,calc((100% - 1180px)/2 + 20px));bottom:98px;display:flex;align-items:center;gap:12px}
.hctl button{border:1px solid rgba(255,255,255,.45);background:rgba(255,255,255,.16);color:#fff;backdrop-filter:blur(6px);width:44px;height:44px;border-radius:50%;font-size:1.4rem;line-height:1;cursor:pointer;transition:.2s}.hctl button:hover{background:#fff;color:var(--green)}
.hctl .dts{display:flex;gap:7px}.hctl .dts button{width:11px;height:11px;padding:0;background:rgba(255,255,255,.4);border-color:transparent;transition:width .35s,background .35s;border-radius:99px}.hctl .dts button.on{width:34px;background:var(--ochre)}
@media(max-width:900px){.hctl{right:16px;bottom:86px}.hctl button:not(.dts button){width:38px;height:38px}.grass{height:140px}.slide .wrap{padding-bottom:144px}}
/* --- rain section: options, end states, 365-day strip --- */
@keyframes drain{50%{transform:translateY(22%) rotate(-45deg) scale(.8)}100%{transform:rotate(-45deg);opacity:.15}}
@keyframes keepit{to{background:var(--green2);transform:scale(1.18) rotate(-45deg)}}
.opt{display:flex;justify-content:center;gap:8px;margin-bottom:34px;flex-wrap:wrap}
.opt button{font:inherit;font-weight:600;padding:10px 24px;border-radius:99px;border:1px solid var(--line);background:var(--card);cursor:pointer;transition:.2s}.opt button:hover{border-color:var(--green)}.opt button.on{background:var(--green);color:#fff;border-color:var(--green)}
.views{display:grid}.view{grid-area:1/1;align-self:center;visibility:hidden;opacity:0;transform:translateY(10px);transition:opacity .45s,transform .45s,visibility 0s .45s}.view.on{visibility:visible;opacity:1;transform:none;transition:opacity .45s,transform .45s}
.bigs{display:flex;gap:34px;justify-content:center;margin-top:22px}.bigs b{display:block;font:700 2.8rem/1 Fraunces,serif;color:#2f86c0}.bigs .g b{color:var(--green)}.bigs span{font-size:.92rem;color:var(--muted)}
.legend{align-items:center;justify-content:center}.replay{margin-left:auto;font:inherit;font-size:.9rem;font-weight:600;background:none;border:1px solid var(--line);border-radius:99px;padding:6px 14px;cursor:pointer;color:var(--green)}.replay:hover{background:var(--green);color:#fff}
.yr{display:grid;grid-template-columns:auto 1fr;gap:5px 12px;align-items:center;max-width:540px;margin:0 auto}.yr .m{font-size:.78rem;font-weight:600;color:var(--muted);width:2.4em}.yr .mo{display:grid;grid-template-columns:repeat(31,1fr);gap:3px}.yr i{aspect-ratio:1;border-radius:3px;background:#dcd0b3;display:block}
.yr.play i.r{animation:lite .9s var(--d) both}@keyframes lite{0%{transform:scale(1)}50%{transform:scale(2.4);background:#9fd3ee;box-shadow:0 0 0 4px rgba(95,168,211,.3)}100%{transform:scale(1.3);background:#2f86c0}}
.tankcol{text-align:center}.tankcol .tank{max-width:300px}.tbig{font:700 2.6rem/1.1 Fraunces,serif;color:var(--green);margin-top:10px}.tbig small{font:600 1rem Inter,sans-serif;color:var(--muted)}
.btn.ghost{background:transparent;border:2px solid var(--green);color:var(--green)}.btn.ghost:hover{background:var(--green);color:#fff}
@media(prefers-reduced-motion:reduce){.tl .drop{display:none}.tlk[open] ol{animation:none}}
@media(prefers-reduced-motion:reduce){.ev.hit:before,.ev[data-t=event].in .tlt,.tl .drop svg{animation:none}.tls{transform:none;transition:none}.tlsw small{opacity:1;transition:none}}
@media(prefers-reduced-motion:reduce){.dots i.sea{opacity:.15}.dots i.keep{background:var(--green2)}.yr i.r{background:#2f86c0}}
@media(max-width:900px){.bigs{gap:22px}.bigs b{font-size:2.2rem}}
/* --- home: fodder, fruit & forest --- */
.fff .opt button{display:inline-flex;align-items:center;gap:8px}.fff .opt svg{width:18px;height:18px}
.fff .view{display:grid;grid-template-columns:1.05fr .95fr;gap:48px;align-items:center}
.scene{border-radius:28px;overflow:hidden;border:1px solid var(--line);background:#fbf7ec;box-shadow:0 34px 60px -40px rgba(30,50,30,.55)}
.sc{display:block;width:100%;height:auto}
.sc .bl{transform-box:fill-box;transform-origin:50% 100%;animation:fsway 2.8s ease-in-out var(--s) infinite alternate}
.sc .gr,.sc .gw,.sc .pp,.sc .cn{transform-box:fill-box;transform-origin:50% 100%}.sc .fp,.sc .sun{transform-box:fill-box;transform-origin:50% 50%}
.sc .sun{animation:fglow 4s ease-in-out infinite alternate}.sc .cl{animation:fdrift 18s ease-in-out infinite alternate}
.sc .bd path{fill:none;stroke:#2e5b3b;stroke-width:2;stroke-linecap:round}
.armed .sc .gr{transform:scaleY(0)}.armed .sc .gw,.armed .sc .pp,.armed .sc .fp{transform:scale(0)}.armed .sc .cn{transform:scale(.25)}.armed .sc .sd,.armed .sc .fd,.armed .sc .bd{opacity:0}
.fff .play .gr{animation:fgrow .9s cubic-bezier(.2,.8,.2,1.2) var(--d) both}
.fff .play .gw,.fff .play .pp,.fff .play .fp{animation:fpop .7s cubic-bezier(.2,.8,.2,1.3) var(--d) both}
.fff .play .cn{animation:fcan 1.2s cubic-bezier(.2,.8,.2,1.1) .2s both}
.fff .play .sd{animation:fseed 1s ease-in var(--d) both}.fff .play .fd{animation:ffall .9s cubic-bezier(.5,0,.9,.5) 3.3s both}
.fff .play .bd{opacity:1;animation:ffly 15s linear 2.6s infinite both}
.sc .gnd{transition:fill 2.6s .5s}.fff:not(.armed) .gnd,.fff .play .gnd{fill:var(--g)}
@keyframes fgrow{0%{transform:scaleY(0)}70%{transform:scaleY(1.1)}100%{transform:scaleY(1)}}
@keyframes fpop{0%{transform:scale(0)}70%{transform:scale(1.15)}100%{transform:scale(1)}}
@keyframes fcan{from{transform:scale(.25)}to{transform:scale(1)}}
@keyframes fsway{from{transform:rotate(-5deg)}to{transform:rotate(5deg)}}
@keyframes fglow{to{transform:scale(1.12)}}@keyframes fdrift{to{transform:translateX(46px)}}
@keyframes fseed{0%{transform:translateY(-170px);opacity:0}12%{opacity:1}80%{transform:none;opacity:1}100%{transform:none;opacity:0}}
@keyframes ffall{0%{transform:none;opacity:0}8%{opacity:1}100%{transform:translate(68px,74px);opacity:1}}
@keyframes ffly{from{transform:translateX(-60px)}to{transform:translateX(470px)}}
.finfo .ftag{font-weight:700;font-size:.8rem;letter-spacing:.14em;text-transform:uppercase;color:var(--ochre)}
.finfo h3{font:700 2.1rem/1.15 Fraunces,serif;margin:.25em 0 .45em;color:var(--ink)}.finfo p{color:var(--muted);margin:0}
.fbig{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin:20px 0 4px}.fbig b{font:700 3.3rem/1 Fraunces,serif;color:var(--green)}.fbig span{font-weight:600;color:var(--muted)}
.fmini{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:16px 0 24px}
.fmini div{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px 14px 12px;transition:transform .3s,border-color .3s}.fmini div:hover{transform:translateY(-4px);border-color:var(--ochre)}
.fmini b{display:block;font:700 1.55rem/1.1 Fraunces,serif;color:var(--ochre)}.fmini b.t{font-size:1.2rem;line-height:1.3}.fmini span{display:block;font-size:.84rem;line-height:1.35;color:var(--muted);margin-top:4px}
.fact{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
@media(max-width:900px){.fff .view{grid-template-columns:1fr;gap:26px}.finfo h3{font-size:1.7rem}.fbig b{font-size:2.6rem}}
@media(max-width:520px){.fmini{grid-template-columns:1fr 1fr}.fmini div:last-child{grid-column:1/-1}}
/* --- 3D explore: nav item + home teaser --- */
nav a[href="explore.html"]{box-shadow:inset 0 0 0 1.5px var(--ochre)}
@media(min-width:901px) and (max-width:1120px){nav a{padding:8px 9px;font-size:.9rem}.bar img{height:40px}}
.xteaser{background:radial-gradient(120% 140% at 85% 15%,#3f7a4f 0%,#1f3d29 55%,#16241a 100%);color:#e9efe6;overflow:hidden}
.xteaser .kick{color:#f0c46f}.xteaser h2,.xteaser h3{color:#fff}.xteaser p{color:#c9d4c9}
.xt-head{max-width:720px}.xt-head p{font-size:1.1rem;margin:0}
.xt-grid{display:grid;grid-template-columns:1fr 1fr;gap:28px;margin-top:38px}
.xt-card{display:flex;flex-direction:column;padding:14px;border-radius:30px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.12)}
.xt-img{position:relative;display:block;border-radius:20px;overflow:hidden;border:1px solid rgba(255,255,255,.2);box-shadow:0 30px 60px -36px rgba(0,0,0,.8);transition:transform .7s cubic-bezier(.2,.8,.2,1)}
.xt-img img{display:block;width:100%;aspect-ratio:16/10;object-fit:cover}
.xt-3d{transform:perspective(1200px) rotateY(-8deg) rotateX(4deg)}.xt-3d:hover{transform:none}.xt-2d:hover{transform:translateY(-4px)}
.xt-badge{position:absolute;top:12px;left:12px;z-index:1;padding:5px 11px;border-radius:99px;background:rgba(22,36,26,.82);color:#fff;font:700 .78rem/1 Inter,sans-serif;letter-spacing:.06em}
.xt-body{display:flex;flex-direction:column;flex:1;padding:22px 12px 10px}.xt-body .kick{margin:0 0 4px}.xt-body h3{font-size:1.6rem;margin:0 0 10px}.xt-body p{margin:0}
.xt-btns{display:flex;flex-wrap:wrap;gap:12px;margin:auto 0 0!important}.xt-tags{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 24px}.xt-tags span{padding:7px 13px;border-radius:99px;background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.18);font-size:.85rem}
@media(max-width:900px){.xt-grid{grid-template-columns:1fr;gap:22px;margin-top:28px}.xt-body h3{font-size:1.4rem}}@media(max-width:600px){.xt-card{padding:10px;border-radius:24px}.xt-img{border-radius:16px}.xt-body{padding:18px 8px 8px}}
@media(prefers-reduced-motion:reduce){.xt-img,.xt-3d{transform:none}}
/* --- contact page: photo + floating form --- */
.cx{position:relative;min-height:calc(100vh - 67px);display:flex;flex-direction:column;align-items:center;justify-content:center;padding:64px 20px 110px;overflow:hidden;color:#fff}
.cx>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;animation:kb 30s ease-in-out infinite alternate}
.cx:before{content:"";position:absolute;inset:0;z-index:1;background:linear-gradient(180deg,rgba(10,25,14,.5),rgba(10,25,14,.82))}
.cx>*:not(img){position:relative;z-index:2}.cx>.wave{position:absolute;z-index:3}
.cx-intro{text-align:center;margin-bottom:26px;max-width:620px;animation:cardin .9s cubic-bezier(.2,.8,.2,1) both}.cx-intro h1{margin:.1em 0 .2em}.cx-intro p{opacity:.9;margin:0;font-size:1.1rem}
.cx-card{width:100%;max-width:600px;background:rgba(255,253,248,.97);color:var(--ink);border-radius:28px;padding:34px 34px 28px;box-shadow:0 40px 80px -30px rgba(0,0,0,.75);position:relative;overflow:hidden;animation:cardin 1s cubic-bezier(.2,.8,.2,1) .2s both}
@keyframes cardin{from{opacity:0;transform:translateY(50px) scale(.96)}}
.cx-card h2{font-size:1.6rem;margin:0 0 18px}
.cx-stack{display:grid}.cx-stack>*{grid-area:1/1}
.cx-form{display:block;transition:opacity .4s,filter .4s,visibility .4s}
.fl{position:relative;margin-bottom:4px}
.fl input,.fl textarea{width:100%;font:inherit;padding:24px 46px 8px 16px;border:1.5px solid var(--line);border-radius:14px;background:#fff;transition:border-color .2s,box-shadow .2s;resize:vertical}
.fl label{position:absolute;left:17px;top:16px;color:var(--muted);pointer-events:none;transition:transform .2s,color .2s;transform-origin:left top}
.fl input:focus,.fl textarea:focus{outline:none;border-color:var(--green);box-shadow:0 0 0 4px rgba(46,91,59,.12)}
.fl input:focus+label,.fl input:not(:placeholder-shown)+label,.fl textarea:focus+label,.fl textarea:not(:placeholder-shown)+label{transform:translateY(-10px) scale(.76);color:var(--green);font-weight:600}
.fl .okmark{position:absolute;right:14px;top:18px;width:20px;height:20px;border-radius:50%;background:var(--green2);opacity:0;transform:scale(.3);transition:.25s cubic-bezier(.2,.8,.2,1.4)}
.fl .okmark:after{content:"";position:absolute;left:7px;top:3.5px;width:5px;height:9px;border:solid #fff;border-width:0 2px 2px 0;transform:rotate(45deg)}
.fl.ok .okmark{opacity:1;transform:scale(1)}
.fl.bad input,.fl.bad textarea{border-color:var(--clay);box-shadow:0 0 0 4px rgba(164,73,43,.1)}.fl.bad label{color:var(--clay)!important}
.fl .err{display:block;min-height:1.25em;padding:3px 4px 0;font-size:.8rem;color:var(--clay)}
.cx-card .fr{gap:12px}.send{border:0;cursor:pointer;width:100%;margin-top:6px;font-size:1.02rem;padding:15px}
@keyframes shake{20%,60%{transform:translateX(-9px)}40%,80%{transform:translateX(9px)}}.cx-card.shake{animation:shake .45s}
.splash{position:absolute;inset:0;z-index:3;display:flex;align-items:center;justify-content:center;pointer-events:none;opacity:0;transition:opacity .3s}
.sending .splash{opacity:1}.sent .splash{opacity:0}
.splash svg{width:46px;opacity:0}.sending .splash svg{animation:dropfall .65s cubic-bezier(.55,0,1,.45) forwards}
@keyframes dropfall{0%{opacity:1;transform:translateY(-190px)}88%{opacity:1}100%{opacity:0;transform:translateY(0) scaleY(.6)}}
.splash i{position:absolute;width:170px;height:60px;border:2px solid #5fa8d3;border-radius:50%;opacity:0}
.sending .splash i{animation:rp3 1.2s ease-out .6s forwards}.sending .splash i:nth-of-type(2){animation-delay:.8s}.sending .splash i:nth-of-type(3){animation-delay:1s}
@keyframes rp3{from{transform:scale(.1);opacity:1}to{transform:scale(1.7);opacity:0}}
.sending .cx-form{opacity:.1;filter:blur(3px)}.sent .cx-form{opacity:0;visibility:hidden}
.cx-done{align-self:center;text-align:center;opacity:0;visibility:hidden;transition:opacity .5s .1s,visibility .5s}.sent .cx-done{opacity:1;visibility:visible}
.cx-done svg{width:88px;height:88px;display:block;margin:0 auto 14px}
.cx-done circle,.cx-done path{fill:none;stroke:var(--green2);stroke-width:5;stroke-linecap:round;stroke-linejoin:round}
.cx-done circle{stroke-dasharray:252;stroke-dashoffset:252}.cx-done path{stroke-dasharray:60;stroke-dashoffset:60}
.sent .cx-done circle{animation:dr2 .8s .25s forwards}.sent .cx-done path{animation:dr2 .5s 1s forwards}@keyframes dr2{to{stroke-dashoffset:0}}
.cx-done p{color:var(--muted);margin:.4em 0}.cx-done .small{font-size:.9rem}.cx-done .again{margin-top:14px;cursor:pointer;font:inherit;font-weight:600}
.cx-chips{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin-top:26px;max-width:760px;animation:cardin 1s cubic-bezier(.2,.8,.2,1) .45s both}
.cx-chips a,.cx-chips span{display:inline-flex;align-items:center;gap:8px;padding:10px 16px;border-radius:99px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.3);color:#fff;font-size:.92rem;backdrop-filter:blur(6px);transition:.2s}
.cx-chips a:hover{background:#fff;color:var(--green)}.cx-chips svg{width:16px;height:16px;flex:none}
.offices{display:grid;grid-template-columns:repeat(5,1fr);gap:14px}
.off{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:22px 20px;display:flex;flex-direction:column;gap:6px}
.off:hover{border-color:var(--ochre);box-shadow:0 18px 30px -20px rgba(0,0,0,.35)}
.off .tag{font-size:.72rem;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--ochre)}.off h3{margin:0;font-size:1.08rem}.off p{margin:0;color:var(--muted);font-size:.93rem}
.off .acts{margin-top:auto;padding-top:12px;display:flex;gap:16px;flex-wrap:wrap;font-size:.9rem;font-weight:600}
.off .acts button{background:none;border:0;padding:0;font:inherit;color:var(--green);cursor:pointer}.off .acts button:hover,.off .acts a:hover{text-decoration:underline}
.off.hq{background:var(--green);border-color:var(--green);color:#fff}.off.hq p{color:rgba(255,255,255,.82)}.off.hq .tag{color:#f0c46f}.off.hq .acts button,.off.hq .acts a{color:#fff}
@media(max-width:1100px){.offices{grid-template-columns:repeat(3,1fr)}}
@media(max-width:700px){.offices{grid-template-columns:1fr}.cx-card{padding:26px 20px 22px;border-radius:22px}.cx{padding:44px 16px 96px}}
@media(prefers-reduced-motion:reduce){.cx-intro,.cx-card,.cx-chips{animation:none}}
/* --- gallery page: event video, project chips, project groups, lightbox --- */
.vsec{background:#16241a;color:#e8efe6;padding:64px 0 72px}.vsec h2{color:#fff;margin:0}.vsec .kick,.vsec .more{color:#f0c46f}.vsec p{margin:.4em 0 0;opacity:.8}
.vhead{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:26px}
.vwrap{position:relative;border-radius:24px;overflow:hidden;aspect-ratio:16/9;background:#000;box-shadow:0 30px 60px -30px rgba(0,0,0,.8)}
.vwrap video{width:100%;height:100%;display:block}.vwrap .snd{position:absolute;top:18px;right:18px;z-index:2;font:600 .95rem Inter,sans-serif;color:#231a05;background:var(--ochre);border:0;border-radius:99px;padding:11px 20px;cursor:pointer;box-shadow:0 8px 24px -8px rgba(0,0,0,.6);animation:ring 2.2s infinite;transition:opacity .3s,visibility .3s}.vwrap .snd:hover{background:#dc9a37}.vwrap .snd.gone{opacity:0;visibility:hidden}
.gsec{padding-top:40px}
.fchips{position:sticky;top:66px;z-index:20;display:flex;gap:8px;overflow-x:auto;padding:12px 2px;margin:0 0 30px;background:var(--sand);scrollbar-width:none}.fchips::-webkit-scrollbar{display:none}
.pfig{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;margin:0 0 6px}.pfig .stat b{font-size:1.7rem}.pfig .stat span{display:block}
.psrc{margin:0 0 30px;font-size:.8rem;color:var(--muted)}.tw+.tnote{margin-top:-8px}.pfig.g4{grid-template-columns:repeat(4,minmax(0,1fr))}@media(max-width:900px){.pfig.g4{grid-template-columns:repeat(2,minmax(0,1fr))}}
.awards .stat h3{font-size:1.08rem;margin:.35em 0 .25em}.awards .stat span{font-size:.9rem;line-height:1.5}
.fchips button{flex:none;font:inherit;font-size:.92rem;font-weight:600;padding:9px 16px;border-radius:99px;border:1px solid var(--line);background:var(--card);cursor:pointer;transition:.2s;white-space:nowrap}
.fchips button small{opacity:.6;margin-left:3px}.fchips button:hover{border-color:var(--green)}.fchips button.on{background:var(--green);color:#fff;border-color:var(--green)}
.pgrp{margin-bottom:64px;scroll-margin-top:140px}.pgrp.hide{display:none}
.pgh{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:20px;border-bottom:1px solid var(--line);padding-bottom:14px}
.pgh h2{margin:0;font-size:clamp(1.4rem,2.6vw,2rem)}.pgh p{margin:.3em 0 0;color:var(--muted)}
.pgh h2:after{content:"";display:block;width:0;height:3px;margin-top:8px;border-radius:3px;background:var(--ochre);transition:width .8s .15s}.pgrp.in .pgh h2:after{width:56px}
.pgl{text-align:right;font-size:.92rem}.pgl span{display:block;color:var(--muted)}.pgl a{font-weight:600}
.pgrid{columns:3 260px;column-gap:14px}
.ph{display:block;position:relative;break-inside:avoid;margin:0 0 14px;border-radius:16px;overflow:hidden;background:var(--sand2)}
.ph img{width:100%;height:auto;display:block;transition:transform .7s cubic-bezier(.2,.8,.2,1),filter .4s}.ph:hover img{transform:scale(1.07);filter:brightness(1.06)}
.ph .cap2{position:absolute;left:0;right:0;bottom:0;padding:34px 14px 12px;color:#fff;font-size:.88rem;font-weight:600;background:linear-gradient(transparent,rgba(8,20,12,.82));transform:translateY(100%);transition:transform .35s}
.ph:hover .cap2,.ph:focus-visible .cap2{transform:none}
.gsec[data-f="all"] .ph.extra{display:none}
.gsec.js .ph{opacity:0;transform:translateY(34px) scale(.96)}.gsec.js .pgrp.in .ph{animation:pop .7s cubic-bezier(.2,.8,.2,1) forwards;animation-delay:calc(var(--k)*65ms)}
@keyframes pop{to{opacity:1;transform:none}}
.seeall{display:block;margin:6px auto 0;font:inherit;font-weight:600;padding:12px 26px;border-radius:99px;border:2px solid var(--green);color:var(--green);background:transparent;cursor:pointer;transition:.2s}.seeall:hover{background:var(--green);color:#fff}
.gsec:not([data-f="all"]) .seeall{display:none}
.lbx{position:fixed;inset:0;z-index:200;background:rgba(8,14,10,.95);display:flex;align-items:center;justify-content:center;opacity:0;visibility:hidden;transition:opacity .3s,visibility .3s}.lbx.on{opacity:1;visibility:visible}
.lstage{margin:0;display:flex;flex-direction:column;align-items:center;max-width:92vw}
.lstage img{max-width:86vw;max-height:76vh;border-radius:10px;opacity:0;transform:scale(.97);transition:opacity .35s,transform .35s}.lstage img.in{opacity:1;transform:none}
.lstage figcaption{color:#e8efe6;text-align:center;margin-top:16px;display:flex;gap:14px;align-items:baseline;flex-wrap:wrap;justify-content:center}
.lcap{font:700 1.15rem Fraunces,serif;color:#fff}.lcnt{font-size:.85rem;opacity:.7}.ltag{font-size:.78rem;color:#f0c46f;text-transform:uppercase;letter-spacing:.1em}
.lbx button{position:absolute;border:1px solid rgba(255,255,255,.3);background:rgba(255,255,255,.08);color:#fff;width:52px;height:52px;border-radius:50%;font-size:1.8rem;line-height:1;cursor:pointer;transition:.2s}.lbx button:hover{background:#fff;color:var(--green)}
.lp{left:24px;top:50%;margin-top:-26px}.ln{right:24px;top:50%;margin-top:-26px}.lx{right:24px;top:20px}
@media(max-width:900px){.lp,.ln{top:auto;bottom:22px;margin:0}.lp{left:calc(50% - 64px)}.ln{right:calc(50% - 64px)}.pgl{text-align:left}}
@media(prefers-reduced-motion:reduce){.gsec.js .ph{opacity:1;transform:none}}
/* --- gallery mosaic + banner --- */
.dark{background:#16241a;color:#e8efe6}.dark h2{color:#fff}.dark .kick,.dark .more{color:#f0c46f}
.mosaic{display:grid;grid-template-columns:repeat(4,1fr);grid-auto-rows:250px;grid-auto-flow:dense;gap:14px}
.mosaic a{position:relative;overflow:hidden;border-radius:22px;display:block;opacity:0;transform:translateY(46px) scale(.95);transition:opacity .9s calc(var(--i)*.11s),transform .9s cubic-bezier(.2,.8,.2,1) calc(var(--i)*.11s),box-shadow .3s}
.mosaic.in a{opacity:1;transform:none}.mosaic.in a:hover{transform:translateY(-7px);box-shadow:0 26px 44px -20px rgba(0,0,0,.8)}
.mosaic .t1{grid-column:span 2;grid-row:span 2}.mosaic .t2{grid-row:span 2}.mosaic .t3{grid-column:span 2}
.mosaic img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;animation:kb2 16s ease-in-out infinite alternate;animation-delay:calc(var(--i)*-2.3s);transition:filter .4s}
@keyframes kb2{from{transform:scale(1)}to{transform:scale(1.1) translate(-1.5%,-1%)}}
.mosaic a:hover img{filter:brightness(1.12) saturate(1.1)}
.mosaic .cap{position:absolute;left:0;right:0;bottom:0;padding:44px 18px 16px;color:#fff;background:linear-gradient(transparent,rgba(8,20,12,.85));font-size:.88rem;transform:translateY(55%);opacity:.9;transition:.4s}
.mosaic .cap b{display:block;font:700 1.05rem Fraunces,serif;margin-bottom:2px}.mosaic a:hover .cap{transform:none;opacity:1}
.mosaic .t1 .cap{transform:none;padding-top:70px}.mosaic .t1 .cap b{font-size:1.4rem}
.mosaic .more:before{content:"";position:absolute;inset:0;z-index:1;background:rgba(201,138,43,.82);transition:.4s}.mosaic .more:hover:before{background:rgba(46,91,59,.85)}
.mosaic .more .cap{z-index:2;inset:0;transform:none;background:none;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;font-size:.95rem}.mosaic .more .cap b{font-size:1.5rem}
.banner{position:relative;overflow:hidden;color:#fff;text-align:center;padding:150px 0 140px;background:linear-gradient(rgba(10,28,18,.62),rgba(10,28,18,.78)),url(img/g06.jpg) center/cover fixed}
.banner h2{font-size:clamp(2rem,5vw,3.6rem);margin:.2em 0 .3em}.banner p{max-width:560px;margin:0 auto 28px;font-size:1.15rem;opacity:.92}.banner .wrap{position:relative;z-index:4}
.banner .wave.top{top:-1px;bottom:auto;transform:rotate(180deg)}
.tick{position:absolute;left:0;right:0;top:50%;transform:translateY(-50%);z-index:1;overflow:hidden;white-space:nowrap;pointer-events:none;opacity:.16}
.tick div{display:inline-block;animation:tk 40s linear infinite}.tick span{display:inline-block;font:700 clamp(5rem,14vw,11rem)/1 Fraunces,serif;color:transparent;-webkit-text-stroke:2px #fff;margin-right:.5em;text-transform:uppercase}
@keyframes tk{to{transform:translateX(-50%)}}
.dropi{position:relative;width:46px;height:60px;margin:0 auto 14px}.dropi svg{position:relative;width:46px;animation:bob 3s ease-in-out infinite}
@keyframes bob{50%{transform:translateY(-7px)}}
.dropi i{position:absolute;left:50%;bottom:-4px;width:70px;height:24px;margin-left:-35px;border:2px solid rgba(159,211,238,.8);border-radius:50%;opacity:0;animation:rp2 3s ease-out infinite}.dropi i:nth-child(2){animation-delay:1s}.dropi i:nth-child(3){animation-delay:2s}
@keyframes rp2{from{transform:scale(.3);opacity:.9}to{transform:scale(2.6);opacity:0}}
@media(max-width:900px){.mosaic{grid-template-columns:1fr 1fr;grid-auto-rows:170px}.mosaic .cap{transform:none}.banner{padding:110px 0 100px;background-attachment:scroll}}
/* --- latest updates --- */
.ugrid{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}
.ucard{background:var(--card);border:1px solid var(--line);border-radius:22px;overflow:hidden;display:flex;flex-direction:column;color:inherit;transition:transform .3s,box-shadow .3s,border-color .3s,opacity .7s}
.ucard:hover{transform:translateY(-6px);border-color:var(--ochre);box-shadow:0 22px 36px -22px rgba(0,0,0,.4)}
.ucard.hide{display:none}.ucard.pop{animation:pop .6s cubic-bezier(.2,.8,.2,1) both;animation-delay:calc(var(--k)*70ms);opacity:0;transform:translateY(24px)}
.uimg{position:relative;aspect-ratio:16/10;overflow:hidden;background:var(--sand2)}.uimg img{width:100%;height:100%;object-fit:cover;transition:transform .7s cubic-bezier(.2,.8,.2,1)}
.uimg.clip img{object-position:top;filter:sepia(.15)}.ucard:hover .uimg img{transform:scale(1.07)}
.udate{position:absolute;left:14px;top:14px;background:rgba(22,36,26,.86);color:#fff;font-size:.78rem;font-weight:600;padding:6px 12px;border-radius:99px}
.ub{padding:20px 22px 22px;display:flex;flex-direction:column;gap:8px;flex:1}.ub h3{margin:0;font-size:1.18rem;line-height:1.3}.ub p{margin:0;color:var(--muted);font-size:.94rem}.ub .more{margin-top:auto;padding-top:8px}
.utag{font-size:.72rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--ochre)}.t-media{color:var(--clay)}.t-event{color:var(--green2)}.t-story{color:#2f86c0}
.ufeat{display:grid;grid-template-columns:1.25fr 1fr;background:var(--card);border:1px solid var(--line);border-radius:28px;overflow:hidden;color:inherit;margin-bottom:34px;transition:box-shadow .3s,transform .3s}
.ufeat:hover{transform:translateY(-4px);box-shadow:0 26px 44px -26px rgba(0,0,0,.45)}.ufeat.hide{display:none}
.ufi{position:relative;min-height:320px;overflow:hidden}.ufi img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform .8s}.ufeat:hover .ufi img{transform:scale(1.05)}
.unew{position:absolute;left:18px;top:18px;background:var(--ochre);color:#231a05;font-weight:700;font-size:.8rem;padding:7px 14px;border-radius:99px;display:flex;align-items:center;gap:8px}
.unew:before{content:"";width:8px;height:8px;border-radius:50%;background:#231a05;animation:blink 1.4s ease-in-out infinite}@keyframes blink{50%{opacity:.2}}
.uft{padding:38px 40px;display:flex;flex-direction:column;justify-content:center;gap:10px}.uft time{color:var(--muted);font-size:.9rem}.uft h2{margin:0;font-size:clamp(1.6rem,2.8vw,2.3rem)}.uft p{margin:0 0 10px;color:var(--muted)}.uft .btn{align-self:flex-start}
.unote{text-align:center;color:var(--muted);margin-top:36px}
.umeta{display:flex;gap:14px;align-items:center;flex-wrap:wrap;margin-bottom:22px;padding-bottom:16px;border-bottom:1px solid var(--line);font-size:.92rem;color:var(--muted)}
.umeta .uprog{margin-left:auto;font-weight:600;color:var(--green);border:1.5px solid var(--green);border-radius:99px;padding:2px 12px;font-size:.85rem}
.umeta .uprog:hover{background:var(--green);color:#fff}
.ubtns{display:flex;flex-wrap:wrap;gap:12px}
.tlm .tlr{font-weight:600;color:var(--green)}
.tlm .tlr:hover{text-decoration:underline}
.pjl li{display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px}
.pjl li b{min-width:11.5em}
.pjl .tlt{margin-top:0}
.pjl .pjt{flex:1 1 220px}
.pjl .more{white-space:nowrap}
.pjl .tlk{flex-basis:100%;margin-top:4px}.pjl .tlk ol{margin-top:10px}
.pjl .tlk li{padding:10px 14px;box-shadow:none}.pjl .tlk li:before{display:none}.pjl .tlk li b{min-width:calc(11.5em - 4px)}
.pmap{display:flex;flex-wrap:wrap;gap:12px;margin-top:36px}
.ubody p{font-size:1.1rem;line-height:1.75;margin:0 0 1em}
.uclip{margin:30px 0 0;background:var(--card);border:1px solid var(--line);border-radius:20px;padding:18px}.uclip img{width:100%;border-radius:10px;transition:transform .4s}.uclip a:hover img{transform:scale(1.01)}
.uclip figcaption{font-size:.86rem;color:var(--muted);margin-top:10px;text-align:center}
.unav{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:20px}.unav a{display:block;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px;color:var(--ink);font-weight:600;font-size:.95rem;transition:.25s}
.unav a:hover{border-color:var(--green);transform:translateY(-3px)}.unav small{display:block;color:var(--ochre);font-weight:700;margin-bottom:4px}.unav .r{text-align:right}
@media(max-width:900px){.ugrid,.ufeat,.unav{grid-template-columns:1fr}.ufi{min-height:220px}.uft{padding:26px 22px}}
/* --- home: partners --- */
.partners{position:relative;overflow:hidden}
.pstats{display:flex;gap:30px}.pstats div{text-align:left}.pstats b{display:block;font:700 2.4rem/1 Fraunces,serif;color:var(--green)}.pstats span{font-size:.85rem;color:var(--muted)}
.plabel{display:flex;align-items:baseline;gap:14px;margin:34px 0 14px;font-weight:700;font-size:.82rem;letter-spacing:.14em;text-transform:uppercase;color:var(--ochre)}
.plabel:after{content:"";flex:1;height:1px;background:var(--line)}.plabel small{order:3;font-weight:500;letter-spacing:0;text-transform:none;color:var(--muted)}
.marquee{overflow:hidden;padding:10px 0 16px;-webkit-mask-image:linear-gradient(90deg,transparent,#000 7%,#000 93%,transparent);mask-image:linear-gradient(90deg,transparent,#000 7%,#000 93%,transparent)}
.mq-track{display:flex;width:max-content;animation:mq 48s linear infinite}.marquee:hover .mq-track{animation-play-state:paused}
@keyframes mq{to{transform:translateX(-50%)}}
.pl{flex:none;width:210px;height:116px;margin-right:16px;background:#fff;border:1px solid var(--line);border-radius:20px;display:flex;align-items:center;justify-content:center;padding:18px 22px;transition:transform .3s,box-shadow .3s,border-color .3s}
.pl img{max-width:100%;max-height:72px;object-fit:contain;transition:transform .45s cubic-bezier(.2,.8,.2,1.3)}
.pl:hover{transform:translateY(-6px);border-color:var(--ochre);box-shadow:0 18px 30px -18px rgba(0,0,0,.35)}.pl:hover img{transform:scale(1.08)}
.pimpl{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.pi{background:#fff;border:1px solid var(--line);border-radius:22px;padding:22px 20px 18px;text-align:center;transition:transform .3s,box-shadow .3s,border-color .3s}
.pi:hover{transform:translateY(-6px) rotate(-.6deg);border-color:var(--green2);box-shadow:0 22px 34px -20px rgba(0,0,0,.35)}
.pi-logo{height:96px;display:flex;align-items:center;justify-content:center;margin-bottom:12px}.pi-logo img{max-height:96px;max-width:100%;object-fit:contain;transition:transform .5s cubic-bezier(.2,.8,.2,1.3)}
.pi:hover .pi-logo img{transform:scale(1.08)}.pi b{font-size:.95rem}
.allsup{margin-top:30px;background:var(--card);border:1px solid var(--line);border-radius:20px;overflow:hidden}
.allsup summary{list-style:none;cursor:pointer;display:flex;justify-content:space-between;align-items:center;padding:18px 24px;font-weight:600;color:var(--green)}.allsup summary::-webkit-details-marker{display:none}
.allsup summary i{width:30px;height:30px;border-radius:50%;background:var(--green);position:relative;flex:none;transition:transform .35s}
.allsup summary i:before,.allsup summary i:after{content:"";position:absolute;left:50%;top:50%;width:12px;height:2px;margin:-1px 0 0 -6px;background:#fff;border-radius:2px}.allsup summary i:after{transform:rotate(90deg);transition:transform .35s}
.allsup[open] summary i{transform:rotate(180deg)}.allsup[open] summary i:after{transform:rotate(0)}
.supchips{display:flex;flex-wrap:wrap;gap:10px;padding:0 24px 24px}
.supchips span{background:var(--sand);border:1px solid var(--line);padding:9px 16px;border-radius:99px;font-size:.92rem}
.allsup[open] .supchips span{animation:chip .5s cubic-bezier(.2,.8,.2,1.2) both;animation-delay:calc(var(--i)*35ms)}
@keyframes chip{from{opacity:0;transform:translateY(14px) scale(.9)}}
@media(max-width:900px){.pimpl{grid-template-columns:1fr 1fr}.pstats{gap:20px}.pl{width:170px;height:100px}}
@media(prefers-reduced-motion:reduce){.mq-track{animation:none;flex-wrap:wrap;width:auto;row-gap:16px}.mq-track [aria-hidden]{display:none}.marquee{-webkit-mask-image:none;mask-image:none}}
/* --- clickable gateway cards on home --- */
a.stat{display:block;color:inherit;transition:.25s}a.stat:hover{transform:translateY(-5px);border-color:var(--ochre);box-shadow:0 18px 30px -18px rgba(0,0,0,.4)}
.stat .go{display:block;margin-top:10px;font-style:normal;font-size:.85rem;font-weight:600;color:var(--green)}
.sh{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:28px}.sh .more{white-space:nowrap}
.strip{display:grid;grid-template-columns:repeat(6,1fr);gap:10px}.strip a{aspect-ratio:1;overflow:hidden;border-radius:14px;display:block}.strip img{width:100%;height:100%;object-fit:cover;transition:.45s}.strip a:hover img{transform:scale(1.1)}
@media(max-width:900px){.strip{grid-template-columns:repeat(3,1fr)}#bd{grid-template-columns:1fr 1fr!important}}
/* --- water-drop pointer with action labels (mouse only; switched on by JS via html.has-cur) --- */
html.has-cur,html.has-cur a,html.has-cur button,html.has-cur label,html.has-cur summary,html.has-cur select,html.has-cur canvas,html.has-cur .lb{cursor:none}
html.has-cur input,html.has-cur textarea{cursor:text}
.cur-drop,.cur-lab,.cur-trail,.cur-ripple,.cur-splash{position:fixed;left:0;top:0;pointer-events:none}
.cur-drop{z-index:10002;width:24px;height:30px;transition:opacity .2s;will-change:transform}.cur-drop.cur-hide{opacity:0}
.cur-drop svg{display:block;width:24px;height:30px;overflow:visible;transform:rotate(-28deg);transform-origin:12px 1.5px;filter:drop-shadow(0 2px 3px rgba(20,60,90,.35));transition:transform .28s cubic-bezier(.2,.8,.2,1.4)}
.cur-drop.link svg{transform:rotate(-28deg) scale(1.38)}.cur-drop.down svg{transform:rotate(-28deg) scale(.8,.9)}
.cur-drop .arr{opacity:0;transform:rotate(28deg);transform-origin:12px 19px;transition:opacity .2s}.cur-drop.link .arr{opacity:1}
.cur-lab{z-index:10001;margin:20px 0 0 18px;will-change:transform}.cur-lab.l{margin-left:-80px}
.cur-lab i{display:grid;place-items:center;width:62px;height:62px;border-radius:50%;background:rgba(46,91,59,.93);border:1.5px solid rgba(255,255,255,.7);color:#fff;font:600 .74rem/1.1 Inter,sans-serif;font-style:normal;letter-spacing:.02em;text-align:center;box-shadow:0 12px 26px -12px rgba(0,0,0,.5);transform:scale(0);opacity:0;transition:transform .32s cubic-bezier(.2,.8,.2,1.35),opacity .2s}
.cur-lab.on i{transform:scale(1);opacity:1}
.cur-splash{width:6px;height:6px;margin:-3px 0 0 -3px;border-radius:50%;background:#5fa8d3;z-index:9996;animation:spl .55s ease-out forwards}
@keyframes spl{to{transform:translate(var(--dx),var(--dy)) scale(.3);opacity:0}}
.cur-trail{width:7px;height:7px;border-radius:50%;background:rgba(95,168,211,.5);z-index:9990;animation:tr .8s ease-out forwards}
@keyframes tr{from{transform:translate(-50%,-50%) scale(1)}to{transform:translate(-50%,calc(-50% + 22px)) scale(0);opacity:0}}
.cur-ripple{width:70px;height:70px;border-radius:50%;border:2px solid #5fa8d3;z-index:9995;animation:rp .7s ease-out forwards}
@keyframes rp{from{transform:translate(-50%,-50%) scale(.1);opacity:1}to{transform:translate(-50%,-50%) scale(1);opacity:0}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}.reveal,.hero h1 span,.hero .kick,.hero p,.hero .btn{opacity:1!important;transform:none!important}.in .dots i.sea{transform:rotate(-45deg);opacity:.25}.tank .water{transform:none}.sprout path{stroke-dashoffset:0}}
@media(max-width:900px){.g3,.g2,.split,.mv,.fg{grid-template-columns:1fr}.stats{grid-template-columns:1fr 1fr}.gal{columns:2}
 .burger{display:block}nav{display:none;position:absolute;top:100%;left:0;right:0;background:var(--sand);padding:12px 20px;border-bottom:1px solid var(--line);flex-direction:column}nav.open{display:flex}section{padding:56px 0}.cta{padding:36px 22px}}
"""

JS = """
document.querySelector('.burger').onclick=()=>document.querySelector('nav').classList.toggle('open');
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.12});
document.querySelectorAll('.reveal').forEach(el=>io.observe(el));
const countUp=el=>{const t=+el.dataset.count,s=el.dataset.suffix||'',d=+(el.dataset.dec||0),id=(el._c=(el._c||0)+1);let st=null;
 const f=ts=>{if(el._c!==id)return;st=st||ts;const p=Math.min((ts-st)/1400,1);el.textContent=(t*p).toLocaleString('en-IN',{maximumFractionDigits:d,minimumFractionDigits:d})+s;if(p<1)requestAnimationFrame(f)};requestAnimationFrame(f)};
document.querySelectorAll('[data-count]').forEach(el=>{if(el.closest('.views'))return;const o=new IntersectionObserver(([e])=>{if(!e.isIntersecting)return;o.disconnect();countUp(el)});o.observe(el)});
/* rain + ripples over hero */
(()=>{const cv=document.querySelector('canvas.rain');if(!cv||matchMedia('(prefers-reduced-motion:reduce)').matches)return;
const c=cv.getContext('2d');let W,H,rip=[],dr=[],on=true;const rs=()=>{W=cv.width=cv.offsetWidth;H=cv.height=cv.offsetHeight};rs();addEventListener('resize',rs);
new IntersectionObserver(([e])=>on=e.isIntersecting).observe(cv);
const loop=()=>{requestAnimationFrame(loop);if(!on||!cv.closest('.slide.on'))return;c.clearRect(0,0,W,H);
 if(Math.random()<.35)dr.push({x:Math.random()*W,y:-20,v:9+Math.random()*6,y1:H*(.45+Math.random()*.4)});
 c.strokeStyle='rgba(255,255,255,.35)';c.lineWidth=1.2;
 dr=dr.filter(d=>{d.y+=d.v;c.beginPath();c.moveTo(d.x,d.y-16);c.lineTo(d.x,d.y);c.stroke();if(d.y>=d.y1){rip.push({x:d.x,y:d.y1,r:1});return false}return true});
 rip=rip.filter(r=>{r.r+=.7;const a=1-r.r/60;if(a<=0)return false;c.strokeStyle='rgba(255,255,255,'+(a*.55)+')';c.beginPath();c.ellipse(r.x,r.y,r.r,r.r*.32,0,0,7);c.stroke();return true})};loop()})();
/* hero slide 5: villages light up one by one, spreading out from the middle of the gathering, and join into one network.
   Dots keep clear of the headline, text, buttons and slider controls. Once built, small lights travel along the links. */
(()=>{const cv=document.querySelector('canvas.net');if(!cv)return;
const sl=cv.closest('.slide'),hero=cv.closest('.hero'),c=cv.getContext('2d'),rm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const D=.35,BUILD=3;   // start delay and build time, seconds
let W=0,H=0,R=1,N=[],E=[],P=[],t0=0,was=false,vis=true,end=0,nextP=0;
const off=e=>{let x=0,y=0,n=e;while(n&&n!==sl){x+=n.offsetLeft;y+=n.offsetTop;n=n.offsetParent}return[x,y,e.offsetWidth,e.offsetHeight]};
const busy=()=>{const o=sl.getBoundingClientRect(),b=[];
 sl.querySelectorAll('h1 span,.btn').forEach(e=>b.push(off(e)));   // offsets: the words start shifted while they rise in
 sl.querySelectorAll('.kick,.wrap>p').forEach(e=>{const r=document.createRange();r.selectNodeContents(e);for(const q of r.getClientRects())b.push([q.left-o.left,q.top-o.top,q.width,q.height])});
 const k=hero.querySelector('.hctl');if(k){const q=k.getBoundingClientRect();b.push([q.left-o.left,q.top-o.top,q.width,q.height])}
 return b};
const lay=()=>{R=Math.min(devicePixelRatio||1,2);W=cv.offsetWidth;H=cv.offsetHeight;cv.width=W*R;cv.height=H*R;N=[];E=[];P=[];end=0;if(!W||!H)return;
 const G=W<700?100:185,b=busy(),pad=24,bot=H-(W<700?70:96);let s=11;const rnd=()=>(s=s*16807%2147483647)/2147483647;
 const inBox=(x,y,m)=>b.some(([bx,by,bw,bh])=>x>bx-m&&x<bx+bw+m&&y>by-m&&y<by+bh+m);
 for(let r=0,y=G*.4;y<bot;r++,y+=G*.8)for(let x=r%2?G*.95:G*.45;x<W;x+=G){const p={x:x+(rnd()-.5)*G*.6,y:y+(rnd()-.5)*G*.5};
  if(p.x<12||p.x>W-12||p.y<12||p.y>bot||inBox(p.x,p.y,pad))continue;N.push(p)}
 if(N.length<2)return;
 const d=(a,q)=>Math.hypot(a.x-q.x,a.y-q.y),o={x:W*.62,y:H*.3};
 // a link may not cross the text and may not be very long
 const ok=(p,q)=>{const l=d(p,q);if(l>G*1.8)return false;for(let k=1,m=Math.ceil(l/8);k<m;k++)if(inBox(p.x+(q.x-p.x)*k/m,p.y+(q.y-p.y)*k/m,pad*.5))return false;return true};
 const OK=N.map((p,i)=>N.map((q,j)=>i<j&&ok(p,q))),can=(i,j)=>i<j?OK[i][j]:OK[j][i];
 let si=0;N.forEach((p,i)=>{if(d(p,o)<d(N[si],o))si=i});N[si].seed=1;N[si].at=0;
 const inT=[si],has=new Set(inT);   // grow a tree from the first village, always taking the nearest one it can reach
 for(;;){let best=null;for(const i of inT)N.forEach((q,j)=>{if(has.has(j)||!can(i,j))return;const l=d(N[i],q);if(!best||l<best[2])best=[i,j,l]});
  if(!best)break;const[i,j,l]=best;N[j].at=N[i].at+l;E.push({a:i,b:j});inT.push(j);has.add(j)}
 N=N.map((n,i)=>has.has(i)?n:null);   // villages the tree can't reach stay dark
 const sp=BUILD/(Math.max(...inT.map(i=>N[i].at))||1);inT.forEach(i=>N[i].at*=sp);E.forEach(e=>{e.s=N[e.a].at;e.e=N[e.b].at});
 const key=(a,q)=>a<q?a+'-'+q:q+'-'+a,seen=new Set(E.map(e=>key(e.a,e.b)));   // a few extra links, so it reads as a mesh
 inT.forEach((i,z)=>{if(z%2)return;const n=N[i];let j=-1,l=1e9;inT.forEach(k=>{if(k===i||seen.has(key(i,k))||!can(i,k))return;const m=d(n,N[k]);if(m<l){l=m;j=k}});
  if(j<0||l>G*1.25)return;seen.add(key(i,j));const a=n.at<N[j].at?i:j,s0=Math.max(n.at,N[j].at)+.15;E.push({a,b:a===i?j:i,s:s0,e:s0+.45})});
 E.forEach(e=>{e.a=N[e.a];e.b=N[e.b];e.l=d(e.a,e.b)});N=N.filter(Boolean);end=E.length?Math.max(...E.map(e=>e.e))+.3:0};
const dot=(x,y,r,f)=>{c.fillStyle=f;c.beginPath();c.arc(x,y,r,0,7);c.fill()};
const fade=y=>Math.max(.35,Math.min(1,1.3-y/H*1.2));   // brightest in the sky, softer over the people
const draw=t=>{c.setTransform(R,0,0,R,0,0);c.clearRect(0,0,W,H);c.lineCap='round';const u=t-D;
 for(const e of E){const k=Math.min(1,(u-e.s)/(e.e-e.s));if(k<=0)continue;const A=e.a,B=e.b,x=A.x+(B.x-A.x)*k,y=A.y+(B.y-A.y)*k;
  c.globalAlpha=fade((A.y+B.y)/2);c.beginPath();c.moveTo(A.x,A.y);c.lineTo(x,y);c.strokeStyle='rgba(12,30,18,.22)';c.lineWidth=3;c.stroke();c.strokeStyle='rgba(255,226,160,.72)';c.lineWidth=1.2;c.stroke();
  if(k<1)dot(x,y,2.6,'#fff6dc')}
 for(const p of P){const k=(t-p.s)*150/p.e.l,A=p.f?p.e.a:p.e.b,B=p.f?p.e.b:p.e.a,x=A.x+(B.x-A.x)*k,y=A.y+(B.y-A.y)*k;c.globalAlpha=fade(y);dot(x,y,7,'rgba(255,236,180,.3)');dot(x,y,2.4,'#fffbea')}
 for(const n of N){const a=u-n.at;if(a<0)continue;const g=Math.min(1,a/.3),tw=.8+.2*Math.sin(t*1.6+n.x*.07);c.globalAlpha=fade(n.y);
  if(a<1){c.strokeStyle='rgba(255,214,128,'+(.75*(1-a))+')';c.lineWidth=1.6;c.beginPath();c.arc(n.x,n.y,4+a*24,0,7);c.stroke()}
  dot(n.x,n.y,(n.seed?17:11)*g,'rgba(255,205,110,'+(.26*tw)+')');dot(n.x,n.y,(n.seed?5.6:4)*g,'rgba(12,30,18,.4)');dot(n.x,n.y,(n.seed?4.3:3)*g,'#ffe3a3')}
 c.globalAlpha=1};
new IntersectionObserver(([e])=>vis=e.isIntersecting).observe(cv);
addEventListener('resize',()=>{if(was&&(cv.offsetWidth!==W||cv.offsetHeight!==H)){lay();if(rm)draw(1e3)}});
if(document.fonts)document.fonts.ready.then(()=>{if(was){lay();if(rm)draw(1e3)}});
const loop=now=>{requestAnimationFrame(loop);const on=vis&&sl.classList.contains('on');
 if(on&&!was){lay();t0=now;nextP=end;if(rm)draw(1e3)}was=on;if(!on||rm)return;
 const t=(now-t0)/1e3;
 if(t-D>nextP&&E.length){P.push({e:E[Math.random()*E.length|0],f:Math.random()<.5,s:t});nextP=t-D+.2+Math.random()*.25}
 P=P.filter(p=>(t-p.s)*150<p.e.l);draw(t)};
requestAnimationFrame(loop)})();
/* timeline progress line */
(()=>{const t=document.querySelector('.tl');if(!t)return;const evs=[...t.querySelectorAll('.ev')];let q=0;
const f=()=>{q=0;const r=t.getBoundingClientRect(),p=Math.min(1,Math.max(0,(innerHeight*.6-r.top)/r.height)),y=p*r.height;t.style.setProperty('--p',p);t.classList.toggle('run',p>0&&p<1);
evs.forEach(e=>{if(!e.hidden)e.classList.toggle('hit',e.offsetTop+15<=y+1)})};const go=()=>{if(!q)q=requestAnimationFrame(f)};
addEventListener('scroll',go,{passive:true});addEventListener('resize',go);f()})();
/* hero slider */
(()=>{const h=document.querySelector('.hero.slider');if(!h)return;const S=[...h.querySelectorAll('.slide')],D=[...h.querySelectorAll('.dts button')];
let i=0,t=null;const rm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const go=n=>{i=(n+S.length)%S.length;S.forEach((s,k)=>s.classList.toggle('on',k===i));D.forEach((d,k)=>d.classList.toggle('on',k===i))};
const stop=()=>{clearInterval(t);t=null};const play=()=>{stop();if(!rm)t=setInterval(()=>go(i+1),7500)};
h.querySelector('.pv').onclick=()=>{go(i-1);play()};h.querySelector('.nx').onclick=()=>{go(i+1);play()};
D.forEach((d,k)=>d.onclick=()=>{go(k);play()});
h.addEventListener('mouseenter',stop);h.addEventListener('mouseleave',play);
document.addEventListener('visibilitychange',()=>document.hidden?stop():play());
addEventListener('keydown',e=>{if(e.key==='ArrowLeft'){go(i-1);play()}if(e.key==='ArrowRight'){go(i+1);play()}});
let sx=null;h.addEventListener('touchstart',e=>sx=e.touches[0].clientX,{passive:true});h.addEventListener('touchend',e=>{if(sx===null)return;const d=e.changedTouches[0].clientX-sx;if(Math.abs(d)>50){go(d<0?i+1:i-1);play()}sx=null});
const m=location.hash.match(/^#s([1-5])$/);go(m?+m[1]-1:0);play()})();
/* rain section: tabs, replay */
(()=>{const rb=document.getElementById('rb');if(!rb)return;const d=rb.querySelector('.dots'),y=rb.querySelector('.yr');
const rp=el=>{el.classList.remove('play');void el.offsetWidth;el.classList.add('play')};
const cur=()=>rb.querySelector('.view.on');const run=()=>{rp(cur().id==='v1'?d:y);cur().querySelectorAll('[data-count]').forEach(countUp)};
const ob=rb.closest('section').querySelectorAll('.opt button');ob.forEach(b=>b.onclick=()=>{ob.forEach(x=>x.classList.toggle('on',x===b));rb.querySelectorAll('.view').forEach(v=>v.classList.toggle('on',v.id===b.dataset.v));run()});
rb.querySelectorAll('.replay').forEach(b=>b.onclick=run);
const o=new IntersectionObserver(([e])=>{if(e.isIntersecting){o.disconnect();run()}},{threshold:.3});o.observe(rb)})();
/* fodder, fruit & forest: tabs, replay, play when in view */
(()=>{const s=document.getElementById('fff');if(!s)return;if(!matchMedia('(prefers-reduced-motion:reduce)').matches)s.classList.add('armed');
const bt=s.querySelectorAll('.opt button'),vs=s.querySelectorAll('.view'),cur=()=>s.querySelector('.view.on');
const run=()=>{const v=cur();v.classList.remove('play');void v.offsetWidth;v.classList.add('play');v.querySelectorAll('[data-count]').forEach(countUp)};
bt.forEach(b=>b.onclick=()=>{bt.forEach(x=>{x.classList.toggle('on',x===b);x.setAttribute('aria-selected',x===b)});vs.forEach(v=>v.classList.toggle('on',v.id===b.dataset.v));run()});
s.querySelectorAll('.replay').forEach(b=>b.onclick=run);
const o=new IntersectionObserver(([e])=>{if(e.isIntersecting){o.disconnect();run()}},{threshold:.3});o.observe(s.querySelector('.views'))})();
/* water-drop pointer: the drop sits exactly on the mouse (its tip clicks), swells on links and splashes on a click;
   a small circle beside it names the action – View (photos), Open (cards), Close (lightbox), or an element's data-cur
   (the 3D map sets Open over a village, Drag elsewhere). Mouse only; the normal pointer for reduced motion. */
(()=>{if(!matchMedia('(hover:hover) and (pointer:fine)').matches||matchMedia('(prefers-reduced-motion:reduce)').matches)return;
const mk=(c,h)=>{const d=document.createElement('div');d.className=c;if(h)d.innerHTML=h;document.body.appendChild(d);return d};
const drop=mk('cur-drop cur-hide','<svg viewBox="0 0 24 30" aria-hidden="true"><path d="M12 1.5C12 1.5 3 12.5 3 19a9 9 0 0 0 18 0C21 12.5 12 1.5 12 1.5z" fill="#5fa8d3" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/><path d="M7.6 19.6a4.4 4.4 0 0 0 3.2 4.2" stroke="#fff" stroke-width="1.6" fill="none" stroke-linecap="round" opacity=".75"/><path class="arr" d="M8.5 19h7m-2.6-2.6L15.5 19l-2.6 2.6" stroke="#fff" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>');
const lab=mk('cur-lab','<i></i>'),labI=lab.firstChild;
const LABELS=[['.lb','Close'],['.ph,.gal a,.mosaic a','View'],['.card,.ucard,.ufeat,.xt-img','Open'],['[data-cur]','']];
let x=0,y=0,lx=0,ly=0,lt=0,ready=false,txt='',down=false,tgt=null,typing=false;
document.documentElement.classList.add('has-cur');
const label=t=>{if(!t||!t.closest)return'';for(const[s,v]of LABELS){const el=t.closest(s);if(el)return v||el.dataset.cur||''}return''};
const upd=()=>{const l=typing?'':label(tgt);if(l!==txt){txt=l;if(l)labI.textContent=l}lab.classList.toggle('on',!!l&&!down);lab.classList.toggle('l',!!tgt&&tgt.tagName==='CANVAS');
 drop.classList.toggle('link',!l&&!typing&&!!tgt&&!!tgt.closest&&!!tgt.closest('a,button,label,summary,select'))};
addEventListener('mousemove',e=>{x=e.clientX;y=e.clientY;tgt=e.target;if(!ready){ready=true;lx=x;ly=y}
 typing=!!(tgt.closest&&tgt.closest('input,textarea,select,iframe,[contenteditable]'));drop.classList.toggle('cur-hide',typing);
 drop.style.transform=`translate(${x-12}px,${y-1.5}px)`;upd();
 const n=performance.now();if(n-lt>60&&!txt&&!typing&&!drop.classList.contains('link')){lt=n;const d=mk('cur-trail');d.style.left=x+'px';d.style.top=(y+16)+'px';d.onanimationend=()=>d.remove()}},{passive:true});
addEventListener('mousedown',()=>{down=true;drop.classList.add('down');upd()});
addEventListener('mouseup',()=>{down=false;drop.classList.remove('down');upd()});
addEventListener('click',e=>{const X=e.clientX,Y=e.clientY,r=mk('cur-ripple');r.style.left=X+'px';r.style.top=Y+'px';r.onanimationend=()=>r.remove();
 for(let i=0;i<4;i++){const d=mk('cur-splash'),a=-Math.PI/2+(i-1.5)*.6;d.style.left=X+'px';d.style.top=Y+'px';d.style.setProperty('--dx',Math.cos(a)*24+'px');d.style.setProperty('--dy',Math.sin(a)*24+'px');d.onanimationend=()=>d.remove()}});
document.addEventListener('mouseleave',()=>{drop.classList.add('cur-hide');lab.classList.remove('on')});document.addEventListener('mouseenter',()=>{if(ready&&!typing)drop.classList.remove('cur-hide')});
let fr=0;(function f(){lx+=(x-lx)*.22;ly+=(y-ly)*.22;lab.style.transform=`translate(${lx.toFixed(1)}px,${ly.toFixed(1)}px)`;if(++fr%6===0)upd();requestAnimationFrame(f)})()})();
/* back to top */
document.querySelectorAll('.totop').forEach(b=>b.onclick=()=>scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'}));
/* map tabs */
document.querySelectorAll('.map .tabs button').forEach(b=>b.onclick=()=>{document.querySelectorAll('.map .tabs button').forEach(x=>x.classList.remove('on'));b.classList.add('on');document.querySelector('.map iframe').src=b.dataset.src});
const lb=document.querySelector('.lb');if(lb){document.querySelectorAll('.gal a').forEach(a=>a.onclick=e=>{e.preventDefault();lb.querySelector('img').src=a.href;lb.classList.add('on')});lb.onclick=()=>lb.classList.remove('on')}
"""

def footer_html():
    p1, p2 = PHONE1.replace(" ", ""), PHONE2.replace(" ", "")
    leaves = "".join('<span class="leaf-f" style="left:%d%%;animation-duration:%ds;animation-delay:%ds"></span>' % (x, d, dl) for x, d, dl in [(8, 10, 0), (30, 13, 3), (58, 11, 1), (84, 14, 5)])
    progs = "".join('<li><a href="p-%s.html">%s</a></li>' % (k, E(PROGRAMS[k]["title"])) for k in ORDER)
    explore = "".join('<li><a href="%s">%s</a></li>' % (h, l) for h, l in [("index.html", "Home"), ("about.html", "About the Trust"), ("activities.html", "Our impact"), ("gallery.html", "Gallery"), ("explore.html", "Explore in 3D"), ("map2d.html", "Kutch map (2D)"), ("updates.html", "Latest updates"), ("support.html", "Support our work"), ("legal.html", "Legal details"), ("contact.html", "Contact")])
    badges = "".join('<a href="legal.html">%s</a>' % b for b in ["80G", "12A", "CSR-1", "NGO Darpan"])
    return (f'<footer class="ft">{WAVE("#16241a")}<div class="wrap">'
            f'<div class="ft-cta reveal">{leaves}<div class="ft-rip" aria-hidden="true"><i></i><i></i><i></i></div>'
            '<div class="ft-cta-t"><div class="kick">Every drop counts</div><h3>Help bring water back to Kutch&#8217;s villages.</h3>'
            '<p>CSR partners, foundations and individuals – 80G and 12A registered, CSR-1 registered.</p></div>'
            f'<div class="ft-cta-b"><a class="btn" href="support.html">Support our work</a><a class="btn alt" href="contact.html">Partner with us</a></div></div>'
            '<div class="ft-grid">'
            f'<div class="ft-brand"><a class="ft-logo" href="index.html"><img src="img/logo.png" alt="Kutch Fodder Fruit &amp; Forest Development Trust"></a>'
            '<p>Well-being of people through environmental up-gradation and well management of natural resources.</p>'
            f'<div class="ft-badges">{badges}</div></div>'
            f'<div><h4>Programs</h4><ul class="ft-links">{progs}</ul></div>'
            f'<div><h4>Explore</h4><ul class="ft-links">{explore}</ul></div>'
            f'<div><h4>Reach us</h4><ul class="ft-contact"><li>{ICON["pin"]}<span>{E(ADDR)}</span></li>'
            f'<li>{ICON["phone"]}<span><a href="tel:{p1}">{PHONE1}</a> · <a href="tel:{p2}">{PHONE2}</a></span></li>'
            f'<li>{ICON["mail"]}<span><a href="mailto:{MAIL}">{MAIL}</a></span></li>'
            f'<li>{ICON["clock"]}<span>Mon–Sat 9:00–18:00 · Sunday closed</span></li></ul></div></div>'
            '<div class="ft-bottom"><span>© 2026 Kutch Fodder Fruit &amp; Forest Development Trust · Reg. No. E-940 Kutch, 28.03.1989</span>'
            '<span class="ft-bl"><a href="../original/index.html">View original site ↗</a><button class="totop" type="button" aria-label="Back to top">'
            '<svg viewBox="0 0 40 52"><path fill="currentColor" d="M20 2C20 2 4 22 4 33a16 16 0 0 0 32 0C36 22 20 2 20 2z"/></svg>Back to top</button></span></div>'
            '</div></footer>')


# Preview builds (GitHub Pages) stay out of search results so they never compete with kfffdt.org.in.
# Set to False when this design goes live on the real domain.
NOINDEX = True
DEFAULT_DESC = "Kutch Fodder Fruit and Forest Development Trust – community-centric sustainable development in Kutch since 1989."


def page(fname, title, body, desc="", bare=False, og_img="img/og.jpg", head=""):
    nav = "".join('<a href="%s"%s>%s</a>' % (h, ' class="on"' if h == fname or (fname.startswith("p-") and h == "projects.html") or (fname.startswith("u-") and h == "updates.html") or (fname == "map2d.html" and h == "explore.html") else "", l) for h, l in NAV)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{'<meta name="robots" content="noindex, nofollow">' if NOINDEX else ''}
<title>{E(title)} · KFFFDT</title><meta name="description" content="{E(desc or DEFAULT_DESC)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Kutch Fodder Fruit &amp; Forest Development Trust"><meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc or DEFAULT_DESC)}"><meta property="og:image" content="{SITE}{og_img}"><meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Inter:wght@400;500;600&display=swap">
<style>{CSS}</style>{head}</head><body>
<header><div class="bar"><a href="index.html"><img src="img/logo.png" alt="KFFFDT"></a><button class="burger" aria-label="Menu">☰</button><nav>{nav}</nav></div></header>
{body}
{"" if bare else footer_html()}
<div class="lb"><img alt=""></div><script>{JS}</script></body></html>"""

WAVE = lambda fill: '<div class="wave"><svg viewBox="0 0 1440 70" preserveAspectRatio="none"><path fill="%s" d="M0 35c120 28 240 28 360 0s240-28 360 0 240 28 360 0 240-28 360 0v35H0z"/></svg><svg viewBox="0 0 1440 70" preserveAspectRatio="none"><path fill="%s" d="M0 30c120-26 240-26 360 0s240 26 360 0 240-26 360 0 240 26 360 0v40H0z"/></svg></div>' % (fill, fill)

def words(t, d0=.15):
    out = []
    for i, w in enumerate(t.split(" ")):
        out.append('<span style="animation-delay:%.2fs">%s</span>' % (d0 + i * .09, w) if w != "<br>" else "<br>")
    return " ".join(out)

DOTS = "".join('<i class="%s" style="--d:%.2fs"></i>' % ("keep" if (i * 53) % 100 < 30 else "sea", .5 + (i % 10) * .07 + (i // 10) * .05) for i in range(100))
TANK = '<svg class="tank" viewBox="0 0 200 240" aria-label="Village tank filling with water"><defs><clipPath id="tk"><path d="M30 40h140l-12 170a14 14 0 0 1-14 13H56a14 14 0 0 1-14-13z"/></clipPath></defs><g clip-path="url(#tk)"><rect width="200" height="240" fill="#e8f3f8"/><g class="water"><g class="wv"><path d="M-80 90q20-14 40 0t40 0 40 0 40 0 40 0 40 0 40 0 40 0V260H-80z" fill="#5fa8d3"/></g></g></g><path d="M30 40h140l-12 170a14 14 0 0 1-14 13H56a14 14 0 0 1-14-13z" fill="none" stroke="#2e5b3b" stroke-width="6" stroke-linejoin="round"/><path d="M22 40h156" stroke="#2e5b3b" stroke-width="8" stroke-linecap="round"/></svg>'
SPROUT = '<svg class="sprout" viewBox="0 0 48 48" fill="none" stroke="#3f7a4f" stroke-width="3" stroke-linecap="round"><path d="M24 44V22"/><path d="M24 26C24 16 16 12 8 12c0 9 6 14 16 14z"/><path d="M24 22c0-8 6-12 16-12 0 8-6 13-16 12z"/></svg>'
# ---- Our journey: the Trust's timeline (full list on the About page; key=True entries also on the home page) ----
# Built from the Trust's own papers in rawdataforkfffdtwebsite/ (2026 brochure, "Brief about the KFFFDT", Jal Mandir
# records, website notes) and dated press clippings. type: "project" = work that runs over months or years,
# "event" = something that happened on a day (a launch, an award, a news story). place: "Village, Taluka" links to
# that village on the 3D map; "X taluka" links to the taluka. src: where the fact comes from.
TIMELINE = [
    dict(when="1988", type="event", anim="sprout", title="The idea takes root", place="", src="Trust records",
         text="Seeing trees disappear, rains fail and famines become common, the founders ask the government to allot cultivable wasteland for conservation, regeneration and afforestation."),
    dict(when="28 March 1989", type="event", key=True, anim="seal", title="The Trust is registered", pin="kothara-1989", place="Kothara, Abdasa", src="Registration E-940 Kutch",
         text="Kutch Fodder Fruit & Forest Development Trust is registered as a public charitable trust at village Kothara."),
    dict(when="1989 – 1999", type="project", key=True, anim="water", title="Watershed and wasteland work in Abdasa", link="p-water-conservation.html", place="Abdasa taluka", src="KFFFDT brochure 2026",
         text="Watershed projects on 3,000 hectares in 6 villages and an Integrated Wasteland Development Project on 9,500 hectares in 4 villages of Abdasa – with windmills on irrigation sources, tree plantation, cattle-breed improvement and the first community grass bank (with GEDA)."),
    dict(when="1999", type="event", anim="wind", title="Cyclone relief in Abdasa", link="p-natural-disaster-management.html", pin="cyclone-relief-1999", place="Abdasa taluka", src="KFFFDT brochure 2026",
         text="Relief work for the families of Abdasa hit by the cyclone."),
    dict(when="1999 – 2009", type="project", anim="health", title="Animal health care", link="p-animal-health-care.html", pin="lsc-kothara", place="Kothara, Abdasa", src="KFFFDT brochure 2026; Brief about KFFFDT",
         text="The first Pashupalak Mitra animal-health centre opens at Kothara, brucellosis control starts with NDDB in 25 villages of Abdasa (later Mandvi and Mundra, with Tata Power and Adani Foundation), and 438 farmers form a Farmer Producer Company at Kothara."),
    dict(when="2001", type="project", key=True, anim="quake", title="Rebuilding after the earthquake", link="p-natural-disaster-management.html", pin="earthquake-2001", place="Abdasa taluka", src="Trust records; KFFFDT brochure 2026",
         text="After the 26 January earthquake: relief materials and temporary shelters, then – with Castrol India and Save the Children – permanent houses, a primary school, a community centre, a village water supply and revived drinking-water tanks in a village of Abdasa."),
    dict(when="2000s", type="project", anim="tap", title="Drinking water run by the village", link="p-decentralized-drinking-water-supply-scheme-project.html", place="", src="Trust records",
         text="With WASMO, village water committees in Abdasa, Nakhatrana and Lakhpat plan, build and run their own drinking-water schemes, with rooftop rainwater harvesting at schools and water-quality training."),
    dict(when="13 May 2007", type="event", anim="award", title="Kandhay becomes Abdasa's first Nirmal Gram", under="Drinking water run by the village", link="p-decentralized-drinking-water-supply-scheme-project.html", pin="kandhay-nirmal-gram-2007", place="Kandhay, Abdasa", src="Brief about KFFFDT (certificate)",
         text="Kandhay Juth Gram Panchayat, where the Trust had worked for years, wins the national Nirmal Gram Puraskar 2007 for total sanitation, and the Trust honours the village."),
    dict(when="2012", type="project", key=True, since=True, anim="water", title="Kutch Jal Mandir Abhiyan begins", link="p-kutch-jal-mandir-abhiyan.html", place="", src="Jal Mandir records 2012–2025",
         text="Villages start reviving their old tanks together: the project pays for the excavator, villagers bring their own tractors and the silt goes back to the fields. 112 tanks are revived by 2021."),
    dict(when="2017", type="event", anim="book", title="A school at Kalara Wandh", link="p-primary-education-for-unreached-community.html", pin="van-shala", place="Kalara Wandh, Lakhpat", src="Divya Bhaskar, 2 June 2025",
         text="A primary school starts at Kalara Wandh, a remote settlement of herders in Lakhpat, where the Trust supports the Van Shala."),
    dict(when="2018", type="project", key=True, since=True, anim="sprout", title="Native seeds come back", link="p-agriculture-development.html", place="", src="Divya Bhaskar, 24 July 2026",
         text="The Anmol Beej Bank's campaign for native (desi) seed – jowar, bajra, moong, guvar, til and math for rainfed farms – grows into a drive across Kutch."),
    dict(when="Around 2018", type="project", anim="grass", title="Grazing-land pilot at Nani Khakhar", link="p-agriculture-development.html", pin="gauchar-nani-khakhar", place="Nani Khakhar, Mandvi", src="Brief about KFFFDT (site plaque)",
         text="The village's common grazing land is cleared, fenced, sown with fodder and planted, with the Gram Panchayat and Tata Power (TPCDT and CGPL) – a model for gauchar work in Kutch."),
    dict(when="2020 – 2021", type="project", anim="aid", title="COVID-19 relief", link="p-natural-disaster-management.html", place="", src="Trust records",
         text="Awareness in the villages, primary health kits, oxygen concentrators for village clusters and ration kits for poor families."),
    dict(when="2021", type="event", anim="seal", title="Registered for tax benefit and CSR", link="legal.html", place="", src="Registration certificates",
         text="CSR-1 registration (2 April 2021) and 80G and 12A registration (28 May 2021) open the way for company and donor partnerships."),
    dict(when="January – June 2022", type="project", key=True, anim="water", title="160 village tanks in one season", link="p-kutch-jal-mandir-abhiyan.html", place="", src="Jal Mandir records 2022",
         text="135 tanks revived with the Trust and 25 more through linked schemes. Villagers carried about half of the ₹263 lakh cost – ₹134.5 lakh in tractors, labour and cash."),
    dict(when="March 2022", type="event", anim="radio", title="Jal Mandir in 'Mann Ki Baat'", under="Kutch Jal Mandir Abhiyan begins", link="u-mann-ki-baat-jal-mandir.html", place="", src="Kutchmitra",
         text="The Prime Minister speaks of rainwater harvesting in his radio programme Mann Ki Baat and mentions the Jal Mandirs of Kutch."),
    dict(when="2022", type="project", anim="health", title="Caring for herds in the lumpy outbreak", link="p-animal-health-care.html", place="", src="KFFFDT brochure 2026",
         text="During the lumpy skin disease outbreak the Trust's teams care for more than 25,000 animals in Mandvi and Mundra."),
    dict(when="2022 – 2023", type="project", anim="sprout", title="28,868 kg of native seed in a year", link="p-agriculture-development.html", place="", src="Brief about KFFFDT",
         text="The Anmol Beej Bank gives out 28,868 kg of native jowar, guvar, bajra, moong and math seed to farmers in one season."),
    dict(when="August 2023", type="event", anim="lab", title="A second Bio Resource Centre", link="u-bio-resource-centre-nani-nagalpar.html", pin="brc-nani-nagalpar-2023", place="Nani Nagalpar, Anjar", src="Kutchmitra (Krushimitra)",
         text="After the first at Nani Khakhar, a second Bio Resource Centre opens at Nani Nagalpar, bringing low-cost bio-inputs for chemical-free farming to farmers of about 20 villages."),
    dict(when="2023", type="event", anim="award", title="Kutch Ahimsa Ratna Award", under="Animal health care", link="p-animal-health-care.html", place="", src="KFFFDT brochure 2026",
         text="The Trust's director Jayesh Lalka receives the Kutch Ahimsa Ratna Award for animal health care."),
    dict(when="2023 – 2024", type="project", anim="water", title="61 more tanks", link="p-kutch-jal-mandir-abhiyan.html", place="", src="Jal Mandir records 2023–24",
         text="61 tanks in Lakhpat, Rapar, Bhuj, Anjar, Bhachau and Mandvi with Concern India Foundation, Aarti Foundation, Mitsu Foundation and Kutch Nav Nirman Abhiyan; villagers carried 41% of the ₹106 lakh cost."),
    dict(when="April 2024", type="event", anim="house", title="Wel Netrutva Krishi Seva Kendra", under="Native seeds come back", link="u-krishi-seva-kendra-nani-nagalpar.html", pin="ksk-nani-nagalpar-opens-2024", place="Nani Nagalpar, Anjar", src="Newspaper clipping",
         text="With Welspun Foundation, the Krishi Seva Kendra at Nani Nagalpar opens to farmers, aiming to build Gujarat's largest native-seed bank."),
    dict(when="2024", type="event", anim="award", title="Atulya Varso Identity Award", under="Kutch Jal Mandir Abhiyan begins", link="p-kutch-jal-mandir-abhiyan.html", place="", src="KFFFDT brochure 2026",
         text="Recognition for conserving Kutch's traditional talavs and wells."),
    dict(when="7 August 2024", type="event", anim="tree", title="Plantation at Jangi", link="u-jangi-women-plant-trees.html", pin="jangi-plantation-2024", place="Jangi, Bhachau", src="Divya Bhaskar, 7 August 2024",
         text="70 women plant 250 saplings – banyan, neem, tamarind, umaro and gulmohar – at the Meghwal community's Nirvan Dham; the Trust provides the fencing with Concern India Foundation."),
    dict(when="19 August 2024", type="event", anim="book", title="A handbook for herders", under="Animal health care", link="u-handbook-for-herders.html", pin="herders-handbook-2024", place="Anjar taluka", src="Divya Bhaskar, 19 August 2024",
         text="With Welspun Foundation, the Trust publishes a booklet on traditional remedies and good animal husbandry for the milk collection centres of 20 villages, released by Anjar MLA Trikambhai Chhanga."),
    dict(when="2024", type="project", key=True, anim="grass", title="Bhada's grazing land comes back", link="u-bhada-stores-rain-grows-fodder.html", pin="bhada-gauchar", place="Bhada, Mandvi", src="Divya Bhaskar, 9 December 2024",
         text="Bhada clears 100 acres of its 400-acre gauchar of Gando Baval, stores 4 crore litres of rain in its tank and grows 1,500 maund of fodder – and now sells 700 litres of milk a day."),
    dict(when="Dec 2024 – June 2025", type="project", anim="water", title="56 tanks in one season", link="p-kutch-jal-mandir-abhiyan.html", place="", src="Jal Mandir records 2024–25",
         text="With Concern India Foundation and the villages: 56 tanks, most of them in Lakhpat, for ₹111 lakh – about 7 paise for every litre of new storage."),
    dict(when="2 June 2025", type="event", anim="tree", title="2,000 trees at Kalara Wandh's school", link="u-kalara-wandh-pupils-plant-trees.html", pin="kalara-wandh-trees-2025", place="Kalara Wandh, Lakhpat", src="Divya Bhaskar, 2 June 2025",
         text="Before their new building opens, the teacher and pupils plant 2,000 trees as the 'Sundar Van Bal Vatika'. The school now has three rooms and 60 pupils in classes 1–8, with support from Concern India Foundation, the Trust and Setu Abhiyan."),
    dict(when="4 August 2025", type="event", anim="news", title="389 tanks, reports Divya Bhaskar", under="Kutch Jal Mandir Abhiyan begins", link="u-389-tanks-across-kutch.html", place="", src="Divya Bhaskar, 4 August 2025",
         text="The paper counts 389 tanks built across Kutch since 2012 for ₹6.50 crore, 45% of it paid by villagers – among them tanks for camels at Sheh, for wild asses at Hanuman Bet in Khadir, and at Malu Wandh near the border. The next target: 501."),
    dict(when="August 2025", type="project", anim="bug", title="Pest control without poison at Pantiya", link="u-pest-traps-at-pantiya.html", pin="pantiya-pest-traps", place="Pantiya, Anjar", src="Kutchmitra (Krushimitra), 4 August 2025",
         text="With Welspun Foundation, farmers at Pantiya protect their crops on 350 acres with pheromone and sticky traps instead of pesticide – a first in Kutch."),
    dict(when="4 October 2025", type="event", anim="news", title="'Water Warriors of Kutch'", under="Kutch Jal Mandir Abhiyan begins", link="u-water-warriors-of-kutch.html", place="", src="Indian Masterminds, 4 October 2025",
         text="Indian Masterminds tells the Jal Mandir story, with former Kutch Collector Remya Mohan and the Trust's director Jayesh Lalka."),
    dict(when="2026", type="project", key=True, anim="water", title="392 tanks in 196 villages", link="u-jal-mandir-392-tanks.html", place="", src="KFFFDT brochure 2026",
         text="The Kutch Jal Mandir Abhiyan reaches 392 revived tanks in 196 villages, for ₹650 lakh in all – 45% of it from the villagers themselves."),
    dict(when="24 July 2026", type="event", anim="sprout", title="Native seed season at Nani Nagalpar", under="Native seeds come back", link="u-native-seed-season-nani-nagalpar.html", pin="native-seed-nani-nagalpar-2026", place="Nani Nagalpar, Anjar", src="Divya Bhaskar, 24 July 2026",
         text="With Welspun Foundation, 6,000 kg of native seed is set to go out from Nani Nagalpar this year and 12,000 kg across all centres. More than 160 dryland farmers now grow native seed, and over 1 lakh kg has been shared so far."),
    dict(when="3 August 2026", type="event", anim="grass", title="Bhada, self-reliant in fodder", under="Bhada's grazing land comes back", link="u-bhada-self-reliant-in-fodder.html", pin="bhada-fodder-2026", place="Bhada, Mandvi", src="Kutchmitra (Krushimitra), 3 August 2026",
         text="125 acres of Bhada's gauchar are alive again: Napier grass and jowar on 40 acres for four years, 200 gunda trees around the plots, and micro-drip irrigation on 15 acres with Concern India Foundation and Reliance Foundation."),
]


_GEO = None


def _tl_link(place):
    """3D-map link for a timeline place: "Village, Taluka" -> that Census village, "X taluka" -> the taluka."""
    import re
    if not place:
        return ""
    global _GEO
    sl = lambda t: re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
    geo = _GEO = _GEO or projects_sheet.Geo()
    if place.endswith(" taluka") and place[:-7].lower() in geo.tal:
        return "explore.html#taluka/" + sl(place[:-7])
    if "," in place:
        v, t = (x.strip() for x in place.rsplit(",", 1))
        hits = geo.find(v, geo.tal.get(t.lower()))
        if len(hits) == 1:
            return "explore.html#village/%s/%s" % (sl(geo.T[geo.V[hits[0]]["t"]]["n"]), sl(geo.V[hits[0]]["n"]))
    return ""


# ---- one small animated scene per timeline entry, matching what happened (anim= in TIMELINE). They wait, greyed out,
# until the water drop reaches the entry's dot, then play once (again if you scroll back and down). Classes: .tr = a
# passing element (falling drop, stamp...) that is hidden when the scene is at rest.
TL_SCENES = {
    "water": '<path d="M2 30h9M53 30h9" stroke="#a0784e" stroke-width="3" stroke-linecap="round"/><path d="M9 30q23 34 46 0" fill="#ead9b5" stroke="#a0784e" stroke-width="3" stroke-linejoin="round"/>'
             '<path class="w1" d="M12.5 32.5q19.5 27 39 0z" fill="#5fa8d3"/><path class="w2 tr" d="M32 2c0 0-5 7-5 10.5a5 5 0 0 0 10 0C37 9 32 2 32 2z" fill="#5fa8d3"/>'
             '<ellipse class="w3 tr" cx="32" cy="34" rx="11" ry="2.6" fill="none" stroke="#fff" stroke-width="1.8"/><path class="w4" d="M4 30c0-5 2-7 2-7M8 30c0-4 2-6 3-6M60 30c0-5-2-7-2-7M56 30c0-4-2-6-3-6" stroke="#6fa95f" stroke-width="2.2" stroke-linecap="round" fill="none"/>',
    "tap": '<path d="M6 10h20a4 4 0 0 1 4 4v4h-6v-2H6z" fill="#7f8c92"/><rect x="10" y="6" width="6" height="4" rx="1" fill="#5f6b70"/>'
           '<path d="M15 40c0-6 5-9 12-9s12 3 12 9c0 9-5 16-12 16s-12-7-12-16z" fill="#c98a2b"/><ellipse cx="27" cy="32" rx="7" ry="2" fill="#7a4f1a"/><path d="M17 44q10 4 20 0" stroke="#e8b665" stroke-width="2" fill="none"/>'
           '<path class="p1 tr" d="M27 20c0 0-2.5 3.5-2.5 5a2.5 2.5 0 0 0 5 0c0-1.5-2.5-5-2.5-5z" fill="#5fa8d3"/><ellipse class="p3" cx="27" cy="32" rx="6" ry="1.6" fill="#5fa8d3"/>'
           '<path class="p4" d="M48 18l2 4 4 1-4 1-2 4-2-4-4-1 4-1z" fill="#3b97cf"/>',
    "sprout": '<path d="M6 52q26-10 52 0v6H6z" fill="#a0784e"/><ellipse class="s1 tr" cx="32" cy="14" rx="3.2" ry="4.6" fill="#c98a2b"/>'
              '<path class="s2" d="M32 49V27" stroke="#3f7a4f" stroke-width="3" stroke-linecap="round" fill="none" pathLength="1" stroke-dasharray="1"/>'
              '<path class="s3" d="M32 32c-1-8-8-11-15-9 1 7 8 11 15 9z" fill="#6fa95f"/><path class="s4" d="M32 28c1-8 8-11 15-9-1 7-8 11-15 9z" fill="#7fb04e"/>',
    "tree": '<path d="M6 54h52" stroke="#a0784e" stroke-width="3" stroke-linecap="round"/><path class="t1" d="M29 54V36h6v18z" fill="#7a5634"/>'
            '<circle class="t2" cx="22" cy="33" r="10" fill="#5f9e4f"/><circle class="t3" cx="42" cy="33" r="10" fill="#4f8d4f"/><circle class="t4" cx="32" cy="23" r="13" fill="#6fa95f"/>'
            '<circle class="t5" cx="26" cy="22" r="2.2" fill="#e08326"/><circle class="t5" cx="39" cy="29" r="2.2" fill="#e08326"/>',
    "grass": '<circle class="g0" cx="50" cy="15" r="7" fill="#e8b33c"/><path d="M4 54q28-8 56 0v6H4z" fill="#a0784e"/>'
             + "".join('<path class="g" style="--d:%.2fs" d="M%d 52q%d-%d %d-%dq%d %d %d %dz" fill="%s"/>' % (i * .09, x, -1 if i % 2 else 1, h // 2, -4 if i % 2 else 4, h, 6 if i % 2 else -6, h // 2, 4 if i % 2 else -4, h, c)
                       for i, (x, h, c) in enumerate([(12, 20, "#7fb04e"), (20, 28, "#6fa95f"), (28, 22, "#8fbf5a"), (36, 30, "#5f9e4f"), (44, 24, "#7fb04e"), (52, 18, "#6fa95f")])),
    "health": '<polyline class="h1" points="4,38 17,38 21,30 26,48 31,18 36,42 40,38 60,38" fill="none" stroke="#a4492b" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" pathLength="1" stroke-dasharray="1"/>'
              '<path class="h2" d="M49 27c-5-3.5-8-6-8-9a4 4 0 0 1 8-1.8 4 4 0 0 1 8 1.8c0 3-3 5.5-8 9z" fill="#e05a4f"/>',
    "award": '<path class="a1" d="M24 6l-6 20h8l6-14zM40 6l6 20h-8l-6-14z" fill="#3b97cf"/><circle class="a2" cx="32" cy="38" r="15" fill="#e0a526" stroke="#c98a2b" stroke-width="3"/>'
             '<path class="a3" d="M32 29l2.8 5.7 6.2.9-4.5 4.4 1.1 6.2-5.6-3-5.6 3 1.1-6.2-4.5-4.4 6.2-.9z" fill="#fff8dc"/>'
             '<path class="a4" d="M10 22l1.5 3 3 1.5-3 1.5-1.5 3-1.5-3-3-1.5 3-1.5zM54 18l1.5 3 3 1.5-3 1.5-1.5 3-1.5-3-3-1.5 3-1.5zM52 52l1 2 2 1-2 1-1 2-1-2-2-1 2-1z" fill="#e0a526"/>',
    "book": '<path class="b1" d="M32 18c-6-4-14-5-22-4v32c8-1 16 0 22 4z" fill="#fffdf8" stroke="#7d63b0" stroke-width="2.5" stroke-linejoin="round"/>'
            '<path class="b2" d="M32 18c6-4 14-5 22-4v32c-8-1-16 0-22 4z" fill="#fffdf8" stroke="#7d63b0" stroke-width="2.5" stroke-linejoin="round"/>'
            '<path class="b3" d="M15 24q7-1 12 1M15 30q7-1 12 1M15 36q7-1 12 1M37 25q5-2 12-1M37 31q5-2 12-1M37 37q5-2 12-1" stroke="#b7a6d6" stroke-width="2" stroke-linecap="round" fill="none" pathLength="1" stroke-dasharray="1"/>'
            '<path class="b4" d="M32 3l1.5 3.5 3.5 1.5-3.5 1.5L32 13l-1.5-3.5L27 8l3.5-1.5z" fill="#e0a526"/>',
    "quake": '<g class="q2 tr"><path d="M12 50V37l10-8 10 8v13z" fill="#c9b79a"/><path d="M10 38l12-10 12 10" stroke="#8a6a48" stroke-width="2.5" fill="none" stroke-linejoin="round"/></g>'
             '<g class="q3"><path d="M24 50V34h26v16z" fill="#f3ede2" stroke="#8a6a48" stroke-width="2"/><path d="M21 35l16-12 16 12z" fill="#b9563a"/><path d="M34 50v-9h6v9z" fill="#8a6a48"/><rect x="27" y="38" width="5" height="5" fill="#5fa8d3"/><rect x="43" y="38" width="5" height="5" fill="#5fa8d3"/></g>'
             '<path d="M4 50h56" stroke="#a0784e" stroke-width="3" stroke-linecap="round"/><path class="q1" d="M30 50l3 4-3 3 2 4" stroke="#7a5634" stroke-width="2" fill="none" stroke-linecap="round" pathLength="1" stroke-dasharray="1"/>',
    "wind": '<path class="c1" d="M32 30m-3 0a3 3 0 1 1 6 0 7 7 0 1 1-14 0 11 11 0 1 1 22 0 15 15 0 1 1-30 0" fill="none" stroke="#5b7fd1" stroke-width="3" stroke-linecap="round"/>'
            '<path class="c2" d="M14 48l-3 8M26 50l-3 8M40 48l-3 8M52 50l-3 8" stroke="#5fa8d3" stroke-width="2.5" stroke-linecap="round"/>',
    "seal": '<path d="M14 8h28l8 8v40H14z" fill="#fffdf8" stroke="#1d2a1f" stroke-width="2" stroke-linejoin="round"/><path d="M20 20h18M20 26h22M20 32h16" stroke="#cbbfae" stroke-width="2.5" stroke-linecap="round"/>'
            '<circle class="r2" cx="34" cy="45" r="7" fill="none" stroke="#a4492b" stroke-width="2.5"/>'
            '<path class="r3" d="M30.5 45l2.5 2.5 5-5" fill="none" stroke="#a4492b" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1"/>'
            '<g class="r1 tr"><rect x="28" y="6" width="12" height="7" rx="3" fill="#7a5634"/><rect x="32" y="12" width="4" height="10" fill="#7a5634"/><rect x="26" y="22" width="16" height="6" rx="1.5" fill="#a4492b"/></g>',
    "radio": '<path d="M16 28l14-12" stroke="#5f6b70" stroke-width="2" stroke-linecap="round"/><rect x="10" y="28" width="34" height="22" rx="4" fill="#c98a2b"/><circle cx="21" cy="39" r="6" fill="#7a4f1a"/>'
             '<path d="M31 34h8M31 39h8M31 44h8" stroke="#fff3d6" stroke-width="2" stroke-linecap="round"/>'
             + "".join('<path class="m" style="--d:%.2fs" d="M%d %da%d %d 0 0 1 0 %d" stroke="#3b97cf" stroke-width="2.5" fill="none" stroke-linecap="round"/>' % (i * .22, 46 + i, 20 - 4 * i, 5 + 4 * i, 5 + 4 * i, 10 + 8 * i) for i in range(3)),
    "news": '<g class="n1"><path d="M8 14h36v36a4 4 0 0 1-4 4H12a4 4 0 0 1-4-4z" fill="#fffdf8" stroke="#1d2a1f" stroke-width="2"/><path d="M44 22h8v28a4 4 0 0 1-8 0" fill="#efe5cf" stroke="#1d2a1f" stroke-width="2"/>'
            '<rect x="13" y="19" width="26" height="6" rx="1" fill="#a4492b"/><path d="M13 31h12M13 36h12M13 41h12M13 46h12" stroke="#cbbfae" stroke-width="2"/><rect x="28" y="30" width="11" height="17" rx="1" fill="#5fa8d3"/></g>'
            '<path class="n2" d="M54 4l1.6 3.4 3.4 1.6-3.4 1.6L54 14l-1.6-3.4L49 9l3.4-1.6z" fill="#e0a526"/>',
    "lab": '<path class="l1" d="M19 40h26l4 8a3 3 0 0 1-2.7 4H17.7a3 3 0 0 1-2.7-4z" fill="#6fa95f"/>'
           '<path d="M26 8h12M28 8v14L16 46a5 5 0 0 0 4.5 7h23a5 5 0 0 0 4.5-7L36 22V8" fill="none" stroke="#1d2a1f" stroke-width="2.5" stroke-linejoin="round"/>'
           '<circle class="l2 tr" cx="28" cy="46" r="2" fill="#eaf6e4"/><circle class="l2 tr" style="--d:.25s" cx="35" cy="44" r="1.6" fill="#eaf6e4"/><circle class="l2 tr" style="--d:.5s" cx="31" cy="48" r="1.3" fill="#eaf6e4"/>'
           '<path class="l3" d="M32 7c0-4 4-6 8-5-1 4-4 6-8 5z" fill="#6fa95f"/>',
    "house": '<path d="M10 54V28l22-14 22 14v26z" fill="#f3ede2" stroke="#2e5b3b" stroke-width="2.5" stroke-linejoin="round"/><path d="M27 54V40h10v14z" fill="#8a6a48"/>'
             '<rect x="15" y="32" width="8" height="7" rx="1" fill="#5fa8d3"/><rect x="41" y="32" width="8" height="7" rx="1" fill="#5fa8d3"/>'
             '<path class="k1 tr" d="M18 46h14" stroke="#e05a4f" stroke-width="3" stroke-linecap="round"/><path class="k2 tr" d="M32 46h14" stroke="#e05a4f" stroke-width="3" stroke-linecap="round"/>'
             '<path d="M57 30V6" stroke="#5f6b70" stroke-width="2"/><path class="k3" d="M57 7l7 3-7 3z" fill="#e08326"/>',
    "bug": '<path d="M42 58V31" stroke="#7a5634" stroke-width="3"/><rect x="32" y="9" width="20" height="23" rx="2" fill="#f2d33c" stroke="#c9a21b" stroke-width="2"/>'
           '<path d="M6 58c2-10 8-14 14-14-2 8-8 12-14 14zM18 58c1-8 6-12 11-12-1 7-6 10-11 12z" fill="#6fa95f"/>'
           '<g class="u1"><ellipse cx="3.5" cy="2.5" rx="3.5" ry="2.5" fill="#1d2a1f"/><path d="M1.5.5l-2-2.5M5.5.5l2-2.5" stroke="#1d2a1f" stroke-width="1.2" stroke-linecap="round"/></g>',
    "aid": '<circle class="v2 tr" cx="32" cy="36" r="17" fill="none" stroke="#e05a4f" stroke-width="2"/><rect x="14" y="20" width="36" height="30" rx="4" fill="#fffdf8" stroke="#1d2a1f" stroke-width="2"/>'
           '<path d="M26 20v-4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v4" stroke="#1d2a1f" stroke-width="2" fill="none"/><path class="v1" d="M29 27h6v6h6v6h-6v6h-6v-6h-6v-6h6z" fill="#e05a4f"/>',
}
TL_SCENES_CSS = """
.tla{position:absolute;top:-18px;left:calc(100% + 44px);width:86px;height:86px;border-radius:50%;display:grid;place-items:center;pointer-events:none;
 background:radial-gradient(circle at 50% 38%,#fffdf8 58%,#f3ead6);border:1px solid var(--line);box-shadow:0 14px 30px -18px rgba(60,45,20,.5)}
.ev.alt .tla{left:auto;right:calc(100% + 44px)}
.tla svg{width:62px;height:62px;overflow:visible;opacity:.38;filter:grayscale(1);transition:opacity .45s,filter .45s}.ev.hit .tla svg{opacity:1;filter:none}
.tla svg *{transform-box:fill-box}.tla .tr{opacity:0}
.ev.hit .tla{animation:tlapop .6s cubic-bezier(.2,.8,.2,1.3)}@keyframes tlapop{0%{transform:scale(.86)}60%{transform:scale(1.07)}}
@keyframes kFill{from{transform:scaleY(0)}}@keyframes kGrow{from{transform:scale(0)}}@keyframes kPop{0%{transform:scale(0)}70%{transform:scale(1.16)}}
@keyframes kDraw{from{stroke-dashoffset:1}}@keyframes kIn{from{opacity:0}}@keyframes kOpen{from{transform:scaleX(.12)}}
@keyframes kDrop{0%{opacity:1;transform:none}100%{opacity:0;transform:translateY(27px)}}
@keyframes kSeed{0%{opacity:1;transform:none}80%{opacity:1;transform:translateY(32px)}100%{opacity:0;transform:translateY(32px)}}
@keyframes kRipple{0%{opacity:1;transform:scale(.3)}100%{opacity:0;transform:scale(1.8)}}
@keyframes kDrip{0%{opacity:1;transform:none}100%{opacity:0;transform:translateY(11px)}}
@keyframes kSpark{0%{transform:scale(0) rotate(-40deg)}55%{transform:scale(1.3)}}
@keyframes kBeat{0%{transform:scale(0)}25%{transform:scale(1.28)}40%{transform:scale(1)}60%{transform:scale(1.2)}}
@keyframes kMedal{from{transform:scale(0) rotate(-30deg)}}@keyframes kInDown{from{opacity:0;transform:translateY(-9px)}}
@keyframes kFall{0%{opacity:1;transform:none}8%{transform:translateX(-2px)}16%{transform:translateX(2px)}24%{transform:translateX(-2px)}32%{transform:translateX(2px)}45%{opacity:1;transform:none}100%{opacity:0;transform:rotate(16deg) translateY(5px)}}
@keyframes kSpin{from{opacity:0;transform:rotate(560deg) scale(.35)}}@keyframes kRain{0%{opacity:0;transform:translateY(-12px)}}
@keyframes kStamp{0%{opacity:1;transform:translateY(-14px)}35%,55%{opacity:1;transform:translateY(15px)}100%{opacity:0;transform:translateY(-14px)}}
@keyframes kMark{from{opacity:0;transform:scale(1.6)}}@keyframes kWave{from{opacity:0;transform:scale(.4)}}
@keyframes kUnfold{from{opacity:0;transform:scaleX(.15) rotate(-10deg)}}
@keyframes kBubble{0%{opacity:0;transform:none}25%{opacity:1}100%{opacity:0;transform:translateY(-17px)}}
@keyframes kCutL{0%,30%{opacity:1;transform:none}100%{opacity:0;transform:rotate(38deg) translateY(4px)}}@keyframes kCutR{0%,30%{opacity:1;transform:none}100%{opacity:0;transform:rotate(-38deg) translateY(4px)}}
@keyframes kFlag{from{transform:translateY(19px)}}
@keyframes kBug{0%{transform:translate(4px,46px) rotate(-30deg)}35%{transform:translate(16px,12px) rotate(25deg)}65%{transform:translate(26px,30px) rotate(-15deg)}}
@keyframes kPulse{0%{transform:scale(.5)}30%{transform:scale(1.22)}50%{transform:scale(1)}70%{transform:scale(1.15)}}
@keyframes kRing{0%{opacity:.85;transform:scale(.6)}100%{opacity:0;transform:scale(1.35)}}
.ev.hit .a-water .w2{animation:kDrop .6s ease-in both}.ev.hit .a-water .w1{transform-origin:50% 100%;animation:kFill 1s .4s cubic-bezier(.2,.8,.2,1) both}
.ev.hit .a-water .w3{transform-origin:50% 50%;animation:kRipple 1s .5s ease-out both}.ev.hit .a-water .w4{transform-origin:50% 100%;animation:kPop .5s 1.2s both}
.ev.hit .a-tap .p1{animation:kDrip .5s ease-in 3 both}.ev.hit .a-tap .p3{animation:kIn .4s 1.3s both}.ev.hit .a-tap .p4{transform-origin:50% 50%;animation:kSpark .7s 1.5s both}
.ev.hit .a-sprout .s1{animation:kSeed .6s ease-in both}.ev.hit .a-sprout .s2{animation:kDraw .7s .55s ease-out both}
.ev.hit .a-sprout .s3{transform-origin:100% 100%;animation:kPop .5s 1.05s both}.ev.hit .a-sprout .s4{transform-origin:0 100%;animation:kPop .5s 1.2s both}
.ev.hit .a-tree .t1{transform-origin:50% 100%;animation:kFill .5s ease-out both}.ev.hit .a-tree :is(.t2,.t3,.t4,.t5){transform-origin:50% 50%;animation:kPop .5s .4s both}
.ev.hit .a-tree .t3{animation-delay:.55s}.ev.hit .a-tree .t4{animation-delay:.7s}.ev.hit .a-tree .t5{animation-delay:1.15s}
.ev.hit .a-grass .g0{animation:kRain 1s .2s ease-out both}.ev.hit .a-grass .g{transform-origin:50% 100%;animation:kFill .6s calc(.3s + var(--d,0s)) cubic-bezier(.2,.8,.2,1.4) both}
.ev.hit .a-health .h1{animation:kDraw 1s ease-in-out both}.ev.hit .a-health .h2{transform-origin:50% 50%;animation:kBeat 1s .85s both}
.ev.hit .a-award .a1{animation:kInDown .4s both}.ev.hit .a-award .a2{transform-origin:50% 50%;animation:kMedal .7s .2s cubic-bezier(.2,.8,.2,1.4) both}
.ev.hit .a-award .a3{transform-origin:50% 50%;animation:kMedal .5s .55s both}.ev.hit .a-award .a4{transform-origin:50% 50%;animation:kSpark .8s .9s both}
.ev.hit .a-book .b1{transform-origin:100% 50%;animation:kOpen .6s cubic-bezier(.2,.8,.2,1) both}.ev.hit .a-book .b2{transform-origin:0 50%;animation:kOpen .6s cubic-bezier(.2,.8,.2,1) both}
.ev.hit .a-book .b3{animation:kDraw .8s .5s both}.ev.hit .a-book .b4{transform-origin:50% 50%;animation:kPop .5s 1.2s both}
.ev.hit .a-quake .q1{animation:kDraw .4s .1s both}.ev.hit .a-quake .q2{transform-origin:50% 100%;animation:kFall 1.1s both}.ev.hit .a-quake .q3{transform-origin:50% 100%;animation:kFill .6s 1s cubic-bezier(.2,.8,.2,1.3) both}
.ev.hit .a-wind .c1{transform-origin:50% 50%;animation:kSpin 1.5s cubic-bezier(.2,.8,.2,1) both}.ev.hit .a-wind .c2{animation:kRain .45s .5s ease-in 3 both}
.ev.hit .a-seal .r1{animation:kStamp .9s ease-in-out both}.ev.hit .a-seal .r2{transform-origin:50% 50%;animation:kMark .3s .38s both}.ev.hit .a-seal .r3{animation:kDraw .4s .75s both}
.ev.hit .a-radio .m{transform-origin:0 50%;animation:kWave .5s calc(.2s + var(--d,0s)) both}
.ev.hit .a-news .n1{transform-origin:0 50%;animation:kUnfold .7s cubic-bezier(.2,.8,.2,1) both}.ev.hit .a-news .n2{transform-origin:50% 50%;animation:kSpark .7s .75s both}
.ev.hit .a-lab .l1{transform-origin:50% 100%;animation:kFill .7s both}.ev.hit .a-lab .l2{animation:kBubble .8s calc(.5s + var(--d,0s)) ease-out 2 both}.ev.hit .a-lab .l3{transform-origin:0 100%;animation:kPop .5s 1.5s both}
.ev.hit .a-house .k1{transform-origin:0 50%;animation:kCutL .8s .2s both}.ev.hit .a-house .k2{transform-origin:100% 50%;animation:kCutR .8s .2s both}.ev.hit .a-house .k3{animation:kFlag .7s .7s cubic-bezier(.2,.8,.2,1) both}
.a-bug .u1{transform:translate(39px,19px)}.ev.hit .a-bug .u1{animation:kBug 1.3s ease-in-out both}
.ev.hit .a-aid .v1{transform-origin:50% 50%;animation:kPulse 1.1s both}.ev.hit .a-aid .v2{transform-origin:50% 50%;animation:kRing .9s .1s ease-out 2 both}
@media(max-width:900px){.tla,.ev.alt .tla{top:-6px;left:auto;right:0;width:56px;height:56px}.tla svg{width:42px;height:42px}.tl .ev b{margin-right:62px}}
@media(prefers-reduced-motion:reduce){.tla *,.ev.hit .tla{animation:none!important}.tla svg{transition:none}}
"""


def _tl_span(e):
    """How long a project ran, for its bar: (years, label, ongoing) or None. From "1989 – 1999", "Dec 2024 – June 2025", "January – June 2022"..."""
    import re
    if e["type"] != "project":
        return None
    MON = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
    pts = [(int(y), MON.index(m[:3].lower()) if m and m[:3].lower() in MON else None) for m, y in re.findall(r"(?:([A-Za-z]{3,})\s+)?((?:19|20)\d\d)", e["when"])]
    lead = re.match(r"\s*([A-Za-z]{3,})\s*[–-]", e["when"])                       # "January – June 2022"
    if e.get("since") and pts:
        n = THIS_YEAR - pts[0][0]
        return n, "since %d – ongoing" % pts[0][0], True
    if len(pts) == 2:
        (y1, m1), (y2, m2) = pts
        months = (y2 - y1) * 12 + ((m2 or 0) - (m1 or 0)) + (1 if m1 is not None else 0)
    elif len(pts) == 1 and lead and lead.group(1)[:3].lower() in MON and pts[0][1] is not None:
        months = pts[0][1] - MON.index(lead.group(1)[:3].lower()) + 1
    else:
        return None
    return months / 12, ("%d months" % months if months < 12 else "1 year" if round(months / 12) == 1 else "%d years" % round(months / 12)), False


def _tl_meta(e):
    """Place (to the 3D map), "Read the story" / "See the program" link and source line of a timeline entry."""
    it = map_item(e["pin"]) if e.get("pin") else None
    link = map_link(it) if it else _tl_link(e["place"])
    pin = ICON["pin"]
    place = ((f'<a class="tlp" href="{link}" title="See it on the 3D map">{pin}{E(e["place"])}</a>' if link else f'<span class="tlp">{pin}{E(e["place"])}</span>') if e["place"] else "")
    go = e.get("link") or ""
    place += (f'<a class="tlr" href="{go}">{"Read the story" if go.startswith("u-") else "See the program" if go.startswith("p-") else "Read more"} →</a>' if go else "")
    return f'<div class="tlm">{place}<small>{E(e["src"])}</small></div>'


def _tl_kids(es):
    """A project's own events, folded: "Show N events" opens them under the project."""
    if not es:
        return ""
    n = "%d event%s" % (len(es), "" if len(es) == 1 else "s")
    items = "".join(f'<li><b>{E(e["when"])}</b><h4>{E(e["title"])}</h4><p>{E(e["text"])}</p>{_tl_meta(e)}</li>' for e in es)
    return f'<details class="tlk"><summary><span class="s">Show {n}</span><span class="h">Hide {n}</span></summary><ol>{items}</ol></details>'


def timeline_html(entries, nest=False):
    """The timeline, in date order. nest=True (About page): an event with under= is not on the line itself; it is listed,
    folded, inside the project it belongs to."""
    kids = {}
    if nest:
        for e in entries:
            if e.get("under"):
                kids.setdefault(e["under"], []).append(e)
        entries = [e for e in entries if not e.get("under")]
    out = []
    for i, e in enumerate(entries):
        sp = _tl_span(e)
        bar = (f'<span class="tlsw" aria-hidden="true"><i class="tls{" on" if sp[2] else ""}" style="--w:{max(24, min(190, round(sp[0] * 13)))}px"></i><small>{sp[1]}</small></span>' if sp else "")
        sub = _tl_kids(kids.get(e["title"], []))
        scene = f'<span class="tla a-{e["anim"]}" aria-hidden="true"><svg viewBox="0 0 64 64">{TL_SCENES[e["anim"]]}</svg></span>' if e.get("anim") in TL_SCENES else ""
        out.append(f'<div class="ev reveal{" alt" if i % 2 == 0 else ""}" data-t="{e["type"]}"{" data-k" if sub else ""}>{scene}<b>{E(e["when"])}</b>{bar}'
                   f'<span class="tlt t-{e["type"]}">{"Project" if e["type"] == "project" else "Event"}</span><h3>{E(e["title"])}</h3><p>{E(e["text"])}</p>'
                   f'{_tl_meta(e)}{sub}</div>')
    return "".join(out)


TL_JS = r"""
(()=>{const w=document.getElementById('timeline');if(!w)return;const chips=[...w.querySelectorAll('.fchips button')],evs=[...w.querySelectorAll('.ev')];
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches,EZ='cubic-bezier(.2,.8,.2,1)';let run=null,fading=[];
const vis=(e,f)=>f==='all'||e.dataset.t===f||(f==='event'&&e.hasAttribute('data-k'));
const apply=f=>{let k=0;evs.forEach(e=>{const s=vis(e,f),d=e.querySelector('.tlk');e.hidden=!s;if(d&&f!=='all')d.open=f==='event';if(s)e.classList.toggle('alt',k++%2===0)});dispatchEvent(new Event('scroll'))};
w.querySelectorAll('.tlk').forEach(d=>d.addEventListener('toggle',()=>dispatchEvent(new Event('scroll'))));
const near=e=>{const r=e.getBoundingClientRect();return r.bottom>-300&&r.top<innerHeight+300};
chips.forEach(c=>c.onclick=()=>{const f=c.dataset.f;chips.forEach(x=>{x.classList.toggle('on',x===c);x.setAttribute('aria-pressed',x===c?'true':'false')});
 fading.forEach(a=>a.cancel());fading=[];
 if(RM||!c.animate){run=null;apply(f);return}
 const shown=evs.filter(e=>!e.hidden),keep=shown.filter(e=>vis(e,f)),leave=shown.filter(e=>!keep.includes(e)&&near(e));
 const first=new Map(keep.filter(near).map(e=>[e,e.getBoundingClientRect()])),me=run={};
 const outs=fading=leave.map(e=>e.animate([{opacity:1,transform:'none'},{opacity:0,transform:'scale(.9)'}],{duration:230,easing:'ease-in',fill:'forwards'}));
 Promise.all(outs.map(a=>a.finished.catch(()=>{}))).then(()=>{if(run!==me)return;apply(f);outs.forEach(a=>a.cancel());fading=[];
  first.forEach((r0,e)=>{const r1=e.getBoundingClientRect(),dx=r0.left-r1.left,dy=r0.top-r1.top;if(Math.abs(dx)+Math.abs(dy)>1)e.animate([{transform:`translate(${dx}px,${dy}px)`},{transform:'none'}],{duration:560,easing:EZ})});
  evs.filter(e=>!e.hidden&&!first.has(e)&&e.classList.contains('in')&&near(e)).forEach((e,i)=>e.animate([{opacity:0,transform:'scale(.85)'},{opacity:1,transform:'none'}],{duration:480,delay:140+i*50,easing:EZ,fill:'backwards'}))})})})();
"""

def slide(img, kick, head, text, btns, fx="", on=False, first=False):
    b = " &nbsp; ".join('<a class="btn%s" href="%s">%s</a>' % (" alt" if k else "", h, t) for k, (h, t) in enumerate(btns))
    return f'<div class="slide{" on" if on else ""}"><img src="img/{img}.jpg" alt=""{"" if first else " loading=\"lazy\""}>{fx}<div class="wrap"><div class="kick">{kick}</div><h1>{words(head)}</h1><p>{text}</p><p style="margin-top:26px">{b}</p></div></div>'

_wave2 = lambda c: '<svg viewBox="0 0 1440 40" preserveAspectRatio="none"><path fill="%s" d="M0 20c120 18 240 18 360 0s240-18 360 0 240 18 360 0 240-18 360 0v20H0z"/></svg>' % c
FX_RISE = '<div class="fx fx-rise">%s%s</div>' % (_wave2("rgba(95,168,211,.5)"), _wave2("rgba(140,200,230,.5)"))
FX_LEAVES = '<div class="fx fx-leaves">' + "".join('<span class="lf" style="--x:%d%%;--s:%dpx;--t:%.1fs;--d:%.1fs;--c:%s"></span>' % ((i * 37 + 8) % 96, 12 + (i * 7) % 16, 8 + (i * 5) % 7, -((i * 3) % 11), ["#6fa95f", "#c98a2b", "#8fbf5a", "#e0b04f"][i % 4]) for i in range(18)) + "</div>"
FX_GRASS = '<div class="fx grass">' + "".join('<i style="--x:%.1f%%;--h:%dpx;--t:%.1fs;--d:%.1fs;--g:%s"></i>' % (i * 1.35, 60 + (i * 53) % 110, 2.4 + (i % 5) * .5, -(i % 7) * .4, ["#7fb04e", "#9fcb5f", "#5f9a45"][i % 3]) for i in range(75)) + "</div>"
FX_NET = '<div class="fx fx-shade"></div><canvas class="net" aria-hidden="true"></canvas>'
SLIDES = "".join([
    slide("hero", "Bhuj · Kutch · Gujarat · Since 1989", "Bringing water, green <br> and livelihood back to Kutch.", "Kutch Fodder Fruit &amp; Forest Development Trust helps village communities manage their own natural resources – in 250+ villages.", [("projects.html", "Our programs"), ("contact.html", "Contact us")], '<canvas class="rain"></canvas>', on=True, first=True),
    slide("g11", "Kutch Jal Mandir Abhiyan", "392 village tanks, <br> brought back to life.", "Traditional drinking-water tanks revived in 196 villages with the villagers' own tractors – who paid 45% of the cost.", [("p-kutch-jal-mandir-abhiyan.html", "See the project"), ("activities.html", "Our impact")], FX_RISE),
    slide("g17", "Agriculture Development", "Seeds of a <br> greener tomorrow.", "Anmol Beej Bank, chemical-free farming and fodder security for rainfed farmers.", [("p-agriculture-development.html", "Explore agriculture"), ("projects.html", "All programs")], FX_LEAVES),
    slide("g13", "Animal Health Care · Grazing Land", "Healthy herds, <br> richer grazing lands.", "Pashupalak Mitra care centres and Gauchar land development keep Kutch's pastoral families thriving.", [("p-animal-health-care.html", "Animal health care"), ("p-agriculture-development.html", "Grazing land")], FX_GRASS),
    slide("hero-community", "Community · Since 1989", "Built by villages, <br> together.", "In 250+ villages, people lead – from the 2001 earthquake rebuild to today's water, farm and school projects.", [("about.html", "Our story"), ("contact.html", "Join us")], FX_NET),
])
SLIDER = '<div class="hero slider" aria-roledescription="carousel" aria-label="Featured programs">%s<div class="hctl"><button class="pv" aria-label="Previous slide">&#8249;</button><span class="dts">%s</span><button class="nx" aria-label="Next slide">&#8250;</button></div>%s</div>' % (SLIDES, "".join('<button aria-label="Slide %d"%s></button>' % (k + 1, ' class="on"' if k == 0 else "") for k in range(5)), WAVE("#f7f1e3"))

TILES = [("t1", "g03", "Revived village pond", "Kutch Jal Mandir Abhiyan"), ("t2", "g16", "Krishi Seva Kendra", "Farmers' meeting"), ("", "g09", "Inauguration", "With the community"), ("", "g17", "Tree plantation", "Greener Kutch"), ("t3", "g13", "Livestock at the village pond", "Animal health care"), ("", "g11", "Traditional step-well tank", "Heritage revived"), ("more", "g07", "View all photos", "Open the full gallery")]
TILE_HASH = {"g03": "#aerial", "g16": "#ksk", "g09": "#gauchar", "g17": "#gauchar", "g13": "#animal", "g11": "#jal"}
MOSAIC = '<div class="mosaic reveal">' + "".join('<a class="%s" href="gallery.html%s" style="--i:%d"><img src="img/%s.jpg" alt="%s" loading="lazy"><span class="cap"><b>%s</b>%s</span></a>' % (c, TILE_HASH.get(g, ""), i, g, t, t, sub) for i, (c, g, t, sub) in enumerate(TILES)) + "</div>"
TICK = "".join("<span>Water</span><span>Green</span><span>Livelihood</span><span>Fodder</span><span>Fruit</span><span>Forest</span>" for _ in range(2))
BANNER = ('<div class="banner">' + WAVE("#f7f1e3").replace('class="wave"', 'class="wave top"') + '<div class="tick"><div>' + TICK + '</div></div>'
          '<div class="wrap reveal"><div class="dropi"><i></i><i></i><i></i><svg viewBox="0 0 40 52"><path fill="#9fd3ee" d="M20 2C20 2 4 22 4 33a16 16 0 0 0 32 0C36 22 20 2 20 2z"/></svg></div>'
          '<h2>Every drop counts.<br>Every village matters.</h2><p>Join us in bringing water, green and livelihood back to Kutch.</p>'
          '<a class="btn" href="contact.html">Partner with us</a> &nbsp; <a class="btn alt" href="projects.html">See our programs</a></div>' + WAVE("#efe5cf") + '</div>')

MONTHS = [("Jan", 31), ("Feb", 28), ("Mar", 31), ("Apr", 30), ("May", 31), ("Jun", 30), ("Jul", 31), ("Aug", 31), ("Sep", 30), ("Oct", 31), ("Nov", 30), ("Dec", 31)]
RAIN = {"Jun": [24, 28], "Jul": [3, 8, 14, 19, 27], "Aug": [2, 9, 16, 23], "Sep": [6, 15]}  # 13 days, illustrative monsoon spread
_rk = iter(range(13))
YR = "".join('<span class="m">%s</span><div class="mo">%s</div>' % (m, "".join('<i class="r" style="--d:%.2fs"></i>' % (.18 * next(_rk)) if day in RAIN.get(m, []) else "<i></i>" for day in range(1, n + 1))) for m, n in MONTHS)

# ---- Gallery page: photos grouped by project / event ----
GROUPS = [
    ("jal", "Kutch Jal Mandir Abhiyan", "p-kutch-jal-mandir-abhiyan.html", "Reviving traditional village tanks with the community – 392 tanks in 196 villages since 2012."),
    ("aerial", "Aerial views · 2024", "p-water-conservation.html", "Drone photos of village tanks, Aug–Sep 2024."),
    ("watershed", "Watershed & check dams", "p-water-conservation.html", "Check dams and watershed works holding monsoon water."),
    ("wasmo", "WASMO – drinking water", "p-decentralized-drinking-water-supply-scheme-project.html", "Community-managed drinking water schemes."),
    ("ksk", "Krishi Seva Kendra & Bio Resource Centre", "p-agriculture-development.html", "Farmer meetings, soil testing and chemical-free farming."),
    ("seed", "Anmol Beej Bank & green fodder", "p-agriculture-development.html", "Traditional seeds and Napier fodder for rainfed farmers."),
    ("gauchar", "Gauchar land & tree plantation", "p-agriculture-development.html", "Grazing land pilot at Nani Khakhar and plantation drives."),
    ("animal", "Livestock & animal health", "p-animal-health-care.html", "Vaccination camps, vet care and water for herds."),
    ("edu", "Education – Van Shala", "p-primary-education-for-unreached-community.html", "Van Shala at Kalara Wandh, Lakhpat, and village schools."),
    ("community", "Community & awards", "about.html", "Women's meetings, village gatherings and recognition."),
]
PHOTOS = [
    ('jal', 'jal-01.jpg', 'Cracked, dry tank bed', 720, 332),
    ('jal', 'jal-02.jpg', 'Villagers gather on the dry bed', 720, 498),
    ('jal', 'jal-03.jpg', 'Puja before work begins', 720, 540),
    ('jal', 'jal-04.jpg', 'Blessings at the excavation site', 720, 540),
    ('jal', 'jal-05.jpg', "Excavator and the village's tractors", 720, 298),
    ('jal', 'jal-06.jpg', 'Desilting the tank', 720, 540),
    ('jal', 'jal-07.jpg', 'Students visit a work site', 720, 416),
    ('jal', 'jal-08.jpg', 'Water drums for families', 720, 400),
    ('jal', 'jal-09.jpg', 'Traditional step-well tank', 720, 504),
    ('jal', 'jal-10.jpg', 'Overflowing after rain', 720, 338),
    ('jal', 'jal-11.jpg', 'Full tank at the weir', 720, 348),
    ('jal', 'jal-12.jpg', 'Evening at a revived tank', 720, 332),
    ('jal', 'jal-13.jpg', 'Revived tank below the hills', 720, 340),
    ('jal', 'jal-14.jpg', 'Tank full after monsoon', 720, 330),
    ('jal', 'jal-15.jpg', 'Women at the filled tank', 720, 406),
    ('jal', 'jal-16.jpg', 'Cattle drinking at the tank', 720, 332),
    ('jal', 'jal-17.jpg', 'A revived talav, full after the rains', 720, 720),
    ('jal', 'jal-18.jpg', 'Still water at a revived talav', 720, 720),
    ('aerial', 'aerial-01.jpg', 'Revived tank from the air', 720, 406),
    ('aerial', 'aerial-02.jpg', 'Tank and embankment, aerial view', 720, 406),
    ('aerial', 'aerial-03.jpg', 'Village tanks after monsoon', 720, 406),
    ('aerial', 'aerial-04.jpg', 'Full tank in green surroundings', 720, 406),
    ('aerial', 'aerial-05.jpg', 'Chain of ponds, aerial view', 720, 406),
    ('aerial', 'aerial-06.jpg', 'Tank beside farmland', 720, 406),
    ('aerial', 'aerial-07.jpg', 'Wetland after the rains', 720, 406),
    ('aerial', 'aerial-08.jpg', 'Pond by the highway', 720, 406),
    ('watershed', 'watershed-01.jpg', 'Check dam holding water', 720, 404),
    ('watershed', 'watershed-02.jpg', 'Piyoni, post-monsoon', 720, 540),
    ('watershed', 'watershed-03.jpg', 'Watershed project, Lathedi – Abdasa', 720, 540),
    ('watershed', 'watershed-04.jpg', 'Check dam overflowing, Lathedi', 720, 540),
    ('wasmo', 'wasmo-01.jpg', 'Village water tower', 464, 498),
    ('wasmo', 'wasmo-02.jpg', 'Household water point', 621, 400),
    ('wasmo', 'wasmo-03.jpg', 'Women at the village water point', 652, 322),
    ('wasmo', 'wasmo-04.jpg', 'Drinking-water intake', 720, 476),
    ('ksk', 'ksk-01.jpg', 'Meeting at Krishi Seva Kendra', 720, 324),
    ('ksk', 'ksk-02.jpg', 'Field visit with farmers', 720, 404),
    ('ksk', 'ksk-03.jpg', 'Soil health check', 720, 540),
    ('ksk', 'ksk-04.jpg', 'Soil testing support', 720, 322),
    ('ksk', 'ksk-05.jpg', 'Bio-inputs at the resource centre', 720, 540),
    ('ksk', 'ksk-06.jpg', 'Farmer with his harvest', 720, 480),
    ('seed', 'seed-01.jpg', 'Traditional millet seed', 433, 560),
    ('seed', 'seed-02.jpg', 'Seed stock', 668, 402),
    ('seed', 'seed-03.jpg', 'Anmol Beej Rath seed van', 720, 408),
    ('seed', 'seed-04.jpg', 'Napier green-fodder cuttings', 720, 480),
    ('seed', 'seed-05.jpg', 'Farmers with fodder cuttings', 720, 636),
    ('seed', 'seed-06.jpg', 'Tall fodder crop', 720, 550),
    ('gauchar', 'gauchar-01.jpg', 'Preparing Gauchar land', 694, 376),
    ('gauchar', 'gauchar-02.jpg', 'Seed drill on grazing land', 662, 334),
    ('gauchar', 'gauchar-03.jpg', 'Plantation on Gauchar land', 617, 410),
    ('gauchar', 'gauchar-04.jpg', 'Pilot project inauguration', 705, 366),
    ('gauchar', 'gauchar-05.jpg', 'Tree plantation drive', 720, 474),
    ('gauchar', 'gauchar-06.jpg', 'Trees and grass on restored common land', 720, 400),
    ('animal', 'animal-01.jpg', 'Livestock health camp', 720, 646),
    ('animal', 'animal-02.jpg', 'Checking sheep', 720, 404),
    ('animal', 'animal-03.jpg', 'Ear tag and vaccine', 475, 338),
    ('animal', 'animal-04.jpg', 'Treating a buffalo', 450, 338),
    ('animal', 'animal-05.jpg', 'Vet care for goats', 569, 338),
    ('animal', 'animal-06.jpg', 'Advising a herder family', 717, 432),
    ('animal', 'animal-07.jpg', 'Mobile animal-health van', 557, 538),
    ('animal', 'animal-08.jpg', 'Herd at a village pond', 720, 324),
    ('animal', 'animal-09.jpg', 'Cattle at the water trough', 720, 324),
    ('edu', 'edu-01.jpg', 'Building the Van Shala shelter', 403, 238),
    ('edu', 'edu-02.jpg', 'Van Shala classroom', 346, 238),
    ('edu', 'edu-03.jpg', 'Mid-day meal at Van Shala', 372, 230),
    ('edu', 'edu-04.jpg', 'Open-air class', 415, 242),
    ('edu', 'edu-05.jpg', 'Learning under the sky', 419, 242),
    ('edu', 'edu-06.jpg', 'School sanitation block', 437, 256),
    ('community', 'community-01.jpg', "Women's meeting", 720, 526),
    ('community', 'community-02.jpg', 'Village gathering', 477, 222),
    ('community', 'community-03.jpg', "Women's group meeting", 720, 338),
    ('community', 'community-04.jpg', 'Awards received by the Trust', 720, 558),
]

GAL_JS = r"""
(()=>{const sec=document.querySelector('.gsec');if(!sec)return;sec.classList.add('js');sec.dataset.f='all';
const G=[...sec.querySelectorAll('.pgrp')],chips=[...sec.querySelectorAll('.fchips button')],rm=matchMedia('(prefers-reduced-motion:reduce)').matches;
G.forEach(g=>g.querySelectorAll('.ph').forEach((p,k)=>p.style.setProperty('--k',k%12)));
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){io.unobserve(e.target);e.target.classList.add('in')}}),{threshold:.05});G.forEach(g=>io.observe(g));
const setF=(f,scroll)=>{sec.dataset.f=f;chips.forEach(c=>c.classList.toggle('on',c.dataset.f===f));
 G.forEach(g=>{const s=f==='all'||g.dataset.g===f;g.classList.toggle('hide',!s);g.classList.remove('in');if(s)io.observe(g)});
 const on=chips.find(c=>c.dataset.f===f);if(on)on.scrollIntoView({block:'nearest',inline:'center',behavior:rm?'auto':'smooth'});
 if(scroll){const t=sec.querySelector('.fchips');scrollTo({top:t.getBoundingClientRect().top+scrollY-70,behavior:rm?'auto':'smooth'})}
 try{history.replaceState(null,'',f==='all'?location.pathname:'#'+f)}catch(e){}};
chips.forEach(c=>c.onclick=()=>setF(c.dataset.f,true));
sec.querySelectorAll('.seeall').forEach(b=>b.onclick=()=>setF(b.dataset.f,true));
const h=location.hash.slice(1);if(h&&G.some(g=>g.dataset.g===h))setF(h,true);
const lb=document.querySelector('.lbx'),im=lb.querySelector('img'),cap=lb.querySelector('.lcap'),cnt=lb.querySelector('.lcnt'),tag=lb.querySelector('.ltag');let L=[],at=0;
im.onload=()=>im.classList.add('in');
const show=i=>{at=(i+L.length)%L.length;const p=L[at];im.classList.remove('in');im.src=p.getAttribute('href');if(im.complete)im.classList.add('in');im.alt=p.dataset.cap;
 cap.textContent=p.dataset.cap;tag.textContent=p.dataset.g;cnt.textContent=(at+1)+' / '+L.length;[1,-1].forEach(d=>{(new Image).src=L[(at+d+L.length)%L.length].getAttribute('href')})};
const open=p=>{L=[...p.closest('.pgrp').querySelectorAll('.ph')];lb.classList.add('on');lb.setAttribute('aria-hidden','false');document.body.style.overflow='hidden';show(L.indexOf(p))};
const close=()=>{lb.classList.remove('on');lb.setAttribute('aria-hidden','true');document.body.style.overflow=''};
sec.querySelectorAll('.ph').forEach(p=>p.onclick=e=>{e.preventDefault();open(p)});
lb.querySelector('.lp').onclick=()=>show(at-1);lb.querySelector('.ln').onclick=()=>show(at+1);lb.querySelector('.lx').onclick=close;
lb.onclick=e=>{if(e.target===lb||e.target.classList.contains('lstage'))close()};
addEventListener('keydown',e=>{if(!lb.classList.contains('on'))return;if(e.key==='Escape')close();if(e.key==='ArrowLeft')show(at-1);if(e.key==='ArrowRight')show(at+1)});
let sx=null;lb.addEventListener('touchstart',e=>sx=e.touches[0].clientX,{passive:true});lb.addEventListener('touchend',e=>{if(sx===null)return;const d=e.changedTouches[0].clientX-sx;if(Math.abs(d)>50)show(d<0?at+1:at-1);sx=null});
const v=document.querySelector('.vwrap video'),snd=document.querySelector('.vwrap .snd');if(v&&!rm)new IntersectionObserver(([e])=>{if(e.isIntersecting)v.play().catch(()=>{});else v.pause()},{threshold:.4}).observe(v);if(v&&snd){snd.onclick=()=>{v.muted=false;v.currentTime=0;v.play().catch(()=>{})};v.addEventListener('volumechange',()=>snd.classList.toggle('gone',!v.muted))}
})();
"""

def gallery_body():
    count = lambda k: sum(1 for p in PHOTOS if p[0] == k)
    chips = '<button class="on" data-f="all">All projects <small>%d</small></button>' % len(PHOTOS) + "".join(
        '<button data-f="%s">%s <small>%d</small></button>' % (k, E(t), count(k)) for k, t, _, _ in GROUPS)
    secs = ""
    for k, t, link, intro in GROUPS:
        ps = [p for p in PHOTOS if p[0] == k]
        tiles = "".join('<a class="ph%s" href="img/gal/%s" data-cap="%s" data-g="%s"><img src="img/gal/t/%s" alt="%s" width="%d" height="%d" loading="lazy"><span class="cap2">%s</span></a>'
                        % (" extra" if i >= 6 else "", n, E(c), E(t), n, E(c), w, h, E(c)) for i, (_, n, c, w, h) in enumerate(ps))
        more = '<button class="seeall" type="button" data-f="%s">See all %d photos →</button>' % (k, len(ps)) if len(ps) > 6 else ""
        secs += (f'<div class="pgrp" id="g-{k}" data-g="{k}"><div class="pgh"><div><h2>{E(t)}</h2><p>{E(intro)}</p></div>'
                 f'<div class="pgl"><span>{len(ps)} photos</span><a href="{link}">About this project →</a></div></div><div class="pgrid">{tiles}</div>{more}</div>')
    video = ('<section class="vsec"><div class="wrap"><div class="vhead"><div><div class="kick">Story video · Kutch Jal Mandir Abhiyan</div><h2>From dry beds to full tanks</h2>'
             '<p>How Kutch&#8217;s villages bring their old tanks back to life – a 75-second story with voice-over, made from our own field photos.</p></div>'
             '<a class="more" href="p-kutch-jal-mandir-abhiyan.html">About Jal Mandir Abhiyan →</a></div>'
             '<div class="vwrap"><video controls muted playsinline loop preload="none" poster="video/jal-mandir-story-poster.jpg">'
             '<source src="video/jal-mandir-story.mp4" type="video/mp4"></video><button class="snd" type="button">&#128266; Sound on</button></div></div></section>')
    lbx = ('<div class="lbx" aria-hidden="true"><button class="lx" type="button" aria-label="Close">&times;</button><button class="lp" type="button" aria-label="Previous photo">&#8249;</button>'
           '<figure class="lstage"><img alt=""><figcaption><span class="lcnt"></span><b class="lcap"></b><span class="ltag"></span></figcaption></figure>'
           '<button class="ln" type="button" aria-label="Next photo">&#8250;</button></div>')
    return (hero_page("Gallery", "Photos and video from our projects across Kutch, grouped by project.", "g03") + video +
            f'<section class="gsec"><div class="wrap"><div class="fchips">{chips}</div>{secs}</div></section>{lbx}<script>{GAL_JS}</script>')

# ---- Contact page: photo + floating form, 5 offices ----
OFFICES = [
    ("Head office", "Administrative office, Bhuj", "102, Kaushik Apartment, Bhanushali Nagar, Bhuj – Kutch, Gujarat 370001", "Kaushik Apartment Bhanushali Nagar Bhuj Kutch 370001", "Bhuj (HQ)", 15),
    ("Registered office", "Kothara", "At Kothara, Taluka Abdasa – Kutch", "Kothara Abdasa Kutch Gujarat", "Kothara", 13),
    ("Field centre", "Samriddhi Krishi Seva Kendra", "At Nani Khakhar, Taluka Mandvi – Kutch", "Nani Khakhar Mandvi Kutch Gujarat", "Nani Khakhar", 13),
    ("Field centre", "Wel Netrutva Krishi Seva Kendra", "At Nani Nagalpar, Taluka Anjar – Kutch", "Nani Nagalpar Anjar Kutch Gujarat", "Nani Nagalpar", 13),
    ("Field centre", "Khadir Vistar Vikas Kendra", "At Ratanpar (Khadir), Taluka Bhachau – Kutch", "Ratanpar Khadir Bhachau Kutch Gujarat", "Ratanpar", 12),
]
ICON = {
    "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z"/><path d="m22 6-10 7L2 6"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13S3 17 3 10a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>',
}
CONTACT_JS = r"""
(()=>{const f=document.getElementById('cf');if(!f)return;const card=document.querySelector('.cx-card');
const rules={'your-name':v=>v.trim().length>=2||'Please enter your name',
 'your-email':v=>/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim())||'Please enter a valid email address',
 'your-phone':v=>{const d=v.replace(/\D/g,'');return d.length===10||(d.length===11&&d.startsWith('0'))||(d.length===12&&d.startsWith('91'))||'Please enter a mobile number, or a landline with its STD code'},
 'your-message':v=>true};
const fields=[...f.querySelectorAll('input,textarea')];
const check=(el,show)=>{const r=rules[el.name](el.value),ok=r===true,b=el.closest('.fl');b.classList.toggle('ok',ok&&el.value.trim()!=='');if(show||ok)b.classList.toggle('bad',!ok);b.querySelector('.err').textContent=b.classList.contains('bad')?r:'';return ok};
fields.forEach(el=>{el.addEventListener('input',()=>check(el,false));el.addEventListener('blur',()=>{if(el.value.trim())check(el,true)})});
f.onsubmit=e=>{e.preventDefault();let first=null;fields.forEach(el=>{if(!check(el,true)&&!first)first=el});
 if(first){first.focus();card.classList.remove('shake');void card.offsetWidth;card.classList.add('shake');return}
 const v=n=>f[n].value.trim();card.querySelector('.nm').textContent=v('your-name').split(' ')[0];card.classList.add('sending');
 setTimeout(()=>{location.href='mailto:kfffdt@gmail.com?subject='+encodeURIComponent('Website enquiry from '+v('your-name'))+'&body='+encodeURIComponent(v('your-message')+'\n\nName: '+v('your-name')+'\nEmail: '+v('your-email')+'\nPhone: '+v('your-phone'));card.classList.add('sent')},1500)};
card.querySelector('.again').onclick=()=>{f.reset();f.querySelectorAll('.fl').forEach(b=>{b.classList.remove('ok','bad');b.querySelector('.err').textContent=''});card.classList.remove('sending','sent');f.querySelector('input').focus()};
document.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>{document.querySelectorAll('.map .tabs button')[+b.dataset.tab].click();document.querySelector('.map').scrollIntoView({behavior:'smooth',block:'center'})});
})();
"""

def contact_body():
    from urllib.parse import quote_plus
    def fl(name, label, typ="text", area=False):
        el = (f'<textarea id="{name}" name="{name}" rows="5" maxlength="2000" placeholder=" "></textarea>' if area else
              f'<input id="{name}" name="{name}" type="{typ}" placeholder=" " autocomplete="{ {"your-name": "name", "your-email": "email", "your-phone": "tel"}.get(name, "off") }">')
        return f'<div class="fl">{el}<label for="{name}">{label}</label><i class="okmark"></i><span class="err" aria-live="polite"></span></div>'
    p1, p2 = PHONE1.replace(" ", ""), PHONE2.replace(" ", "")
    hero = (f'<section class="cx"><img src="img/gal/jal-12.jpg" alt="">'
            '<div class="cx-intro"><div class="kick" style="color:#f0c46f">Contact us</div><h1>Let\'s talk.</h1><p>Questions, partnerships, CSR or a field visit – write to us and the team will get back to you.</p></div>'
            '<div class="cx-card"><div class="cx-stack">'
            '<form id="cf" class="cx-form" novalidate><h2>Send us a message</h2>'
            f'<div class="fr">{fl("your-name", "Name *")}{fl("your-email", "Email *", "email")}</div>{fl("your-phone", "Phone No. *", "tel")}{fl("your-message", "Message", area=True)}'
            '<button class="btn send" type="submit">Send Message</button></form>'
            '<div class="cx-done" aria-live="polite"><svg viewBox="0 0 90 90"><circle cx="45" cy="45" r="40"/><path d="M27 46l12 12 24-26"/></svg>'
            f'<h2>Thank you, <span class="nm"></span>!</h2><p>Your email app has opened with your message filled in – press <b>Send</b> there to reach us.</p>'
            f'<p class="small">No email app? Write to <a href="mailto:{MAIL}">{MAIL}</a> or call <a href="tel:{p1}">{PHONE1}</a>.</p>'
            '<button class="btn ghost again" type="button">Send another message</button></div></div>'
            '<div class="splash" aria-hidden="true"><svg viewBox="0 0 40 52"><path fill="#5fa8d3" d="M20 2C20 2 4 22 4 33a16 16 0 0 0 32 0C36 22 20 2 20 2z"/></svg><i></i><i></i><i></i></div></div>'
            f'<div class="cx-chips"><a href="tel:{p1}">{ICON["phone"]}{PHONE1}</a><a href="tel:{p2}">{ICON["phone"]}{PHONE2}</a><a href="mailto:{MAIL}">{ICON["mail"]}{MAIL}</a>'
            f'<a href="#offices">{ICON["pin"]}Bhuj – Kutch</a><span>{ICON["clock"]}Mon–Sat 9:00–18:00 · Sunday closed</span></div>{WAVE("#f7f1e3")}</section>')
    maps = ["https://maps.google.com/maps?q=%s&z=%d&output=embed" % (quote_plus(q), z) for _, _, _, q, _, z in OFFICES]
    cards = "".join(
        f'<div class="off reveal{" hq" if i == 0 else ""}" style="transition-delay:{i * 0.08:.2f}s"><span class="tag">{E(t)}</span><h3>{E(n)}</h3><p>{E(a)}</p>'
        f'<div class="acts"><button type="button" data-tab="{i}">Show on map</button><a href="https://www.google.com/maps/dir/?api=1&amp;destination={quote_plus(q)}" target="_blank" rel="noopener">Directions ↗</a></div></div>'
        for i, (t, n, a, q, _, _) in enumerate(OFFICES))
    tabs = "".join('<button class="%s" type="button" data-src="%s">%s</button>' % ("on" if i == 0 else "", u, E(o[4])) for i, (o, u) in enumerate(zip(OFFICES, maps)))
    offices = (f'<section id="offices"><div class="wrap"><div class="sh reveal"><div><div class="kick">Visit us</div><h2 style="margin:0">Our offices across Kutch</h2>'
               f'<p style="margin:.5em 0 0;color:var(--muted)">Head office in Bhuj, registered office at Kothara and three field centres serving farmers and herders.</p></div></div>'
               f'<div class="offices">{cards}</div>'
               f'<div class="map reveal" style="margin-top:28px"><div class="tabs">{tabs}</div><iframe src="{maps[0]}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" title="Office map"></iframe></div>'
               '<p style="color:var(--muted);font-size:.88rem;margin-top:10px">Field-centre pins point to the village; call ahead before visiting.</p></div></section>')
    return hero + offices + "<script>" + CONTACT_JS + "</script>"

# ---- Home: partners section (logos from the original site, list from the Legal page) ----
FUNDING_LOGOS = [("aarti-foundation-eng", "Aarti Foundation"), ("kutch-nav-nirman-abhiyan-logo", "Kutch Nav Nirman Abhiyan"),
    ("wasmo-logo", "WASMO – Water and Sanitation Management Organisation"), ("ministry-of-rural-development-logo", "Ministry of Rural Development, Government of India"),
    ("mitsu-logo", "Mitsu"), ("le-shark-logo", "Le Shark"), ("reliance-foundation-logo", "Reliance Foundation"), ("powerica-logo", "Powerica"),
    ("galaxy-supplier-logo", "Galaxy Surfactants"), ("welspun-foundation-for-health-knowledge", "Welspun Foundation for Health & Knowledge"),
    ("hmel-logo", "HMEL – HPCL-Mittal Energy"), ("adani-foundation-logo", "Adani Foundation"), ("cgpl-logo", "CGPL – Coastal Gujarat Power Limited"),
    ("tpcdt-logo", "TPCDT – Tata Power Community Development Trust"), ("concern-india-logo", "Concern India Foundation")]
IMPL_LOGOS = [("setu-logo", "Setu Abhiyan"), ("gss-logo", "Shri Gram Swaraj Sangh"), ("logo-bt", "Shri Bhojay Sarvodaya Trust"), ("satvik-web-logo", "Satvik")]
ALL_SUPPORTERS = ["Ministry of Rural Development, GoI", "Ministry of Wasteland Development, GoI", "Ministry of Water Resources, GoG", "Castrol Oil India",
    "Water & Sanitation Management Organisation", "Kutch Nav Nirman Abhiyan", "National Dairy Development Board – NDDB", "Indian Immunological Laboratory – IIL",
    "Tata Power", "Coastal Gujarat Power Limited", "Aarti Foundation, Mumbai", "Concern India Foundation, Mumbai", "Adani Foundation", "HPCL Mittal Foundation",
    "Welspun Foundation", "Galaxy Surfactants Pvt Ltd", "Indian Military – Bhuj Station", "Mitsu Foundation", "Bhojay Sarvodaya Trust", "SPM Foundation",
    # added from the Trust's 2026 brochure, website notes and Jal Mandir records
    "Reliance Foundation", "Powerica Renewable Infra Pvt Ltd", "Leshark Global LLP", "JNK Lifters Pvt Ltd", "Agrocel Industries, Bhuj", "Meghdhar Welfare Foundation",
    "Kutchi Jain Foundation, Mumbai", "Save the Children", "Gujarat Energy Development Agency – GEDA", "Forest Department, Kutch", "Military Engineering Services, Kutch",
    "Head Held High, Bangalore", "Setu Abhiyan", "Shri Gram Swaraj Sangh", "MANSI, Bidada", "SATVIK", "Shri Pravinbhai Chheda, SPM Group", "Shri Vishrambhai Patel, Surya Varsani Academy"]

def partners_html():
    card = lambda f, n, hidden=False: '<div class="pl"%s title="%s"><img src="img/partners/%s.png" alt="%s" loading="lazy"></div>' % (' aria-hidden="true"' if hidden else "", E(n), f, "" if hidden else E(n))
    track = "".join(card(f, n) for f, n in FUNDING_LOGOS) + "".join(card(f, n, True) for f, n in FUNDING_LOGOS)
    impl = "".join('<div class="pi reveal" style="transition-delay:%.2fs"><div class="pi-logo"><img src="img/partners/%s.png" alt="" loading="lazy"></div><b>%s</b></div>' % (i * .1, f, E(n)) for i, (f, n) in enumerate(IMPL_LOGOS))
    chips = "".join('<span style="--i:%d">%s</span>' % (i, E(n)) for i, n in enumerate(ALL_SUPPORTERS))
    return ('<section class="alt-bg partners"><div class="wrap">'
            '<div class="sh reveal"><div><div class="kick">Supporters</div><h2 style="margin:0">Funding &amp; implementing partners</h2>'
            '<p style="margin:.5em 0 0;color:var(--muted);max-width:560px">Government bodies, foundations and CSR partners who have worked with the Trust across Kutch.</p></div>'
            f'<div class="pstats"><div><b data-count="{len(ALL_SUPPORTERS)}">0</b><span>supporters</span></div><div><b data-count="{len(FUNDING_LOGOS)}">0</b><span>funding partners</span></div><div><b data-count="{len(IMPL_LOGOS) + 2}">0</b><span>implementing partners</span></div></div></div>'
            '<div class="plabel reveal"><span>Funding partners</span><small>Hover to pause</small></div>'
            f'<div class="marquee reveal"><div class="mq-track">{track}</div></div>'
            '<div class="plabel reveal"><span>Implementing partners</span></div>'
            f'<div class="pimpl">{impl}</div>'
            f'<details class="allsup reveal"><summary><span>View all {len(ALL_SUPPORTERS)} supporters</span><i></i></summary><div class="supchips">{chips}</div></details>'
            '</div></section>')

# ---- Latest updates (news, events, milestones, media) ----
# To add an update: put a new dict at the TOP of this list and run  python3 build_new.py
#   date: "YYYY-MM-DD" for sorting (None if unknown)   when: what visitors see
#   type: story | milestone | event | media             img: card image under new/img (no .jpg)
#   clip: newspaper clipping under new/img/updates (media posts)   link/link_label: optional button
UPDATES = [
    # ---- from the Trust's press clippings and papers (rawdataforkfffdtwebsite/), December 2026 ----
    dict(slug="bhada-self-reliant-in-fodder", date="2026-08-03", when="3 Aug 2026", type="media", source="Kutchmitra (Krushimitra)",
         title="Bhada becomes self-reliant in fodder", img="updates/kutchmitra-2026-bhada-fodder", clip="kutchmitra-2026-bhada-fodder",
         summary="Kutchmitra's farm page tells how Bhada brought 125 acres of its grazing land back to life with the Trust, the panchayat and donors.",
         body=["Kutchmitra's Krushimitra page called Bhada, in Mandvi taluka, 'self-reliant in cow fodder'. With the Trust, the Gram Panchayat, donors and other organisations working together, 125 acres of the village's common grazing land (gauchar) have been brought back to life.",
               "For four years Napier grass and jowar have been grown on 40 acres, and 200 gunda trees have been planted around the fodder plots. Micro-drip irrigation on 15 acres was set up with the support of Concern India Foundation and Reliance Foundation.",
               "Bhada no longer has to buy fodder from outside for its cattle – a model, the paper says, of what a village, its panchayat and its donors can do together."],
         link="p-agriculture-development.html", link_label="Grazing land development"),
    dict(slug="native-seed-season-nani-nagalpar", date="2026-07-24", when="24 Jul 2026", type="media", source="Divya Bhaskar",
         title="Native seed distribution begins at Nani Nagalpar", img="updates/bhaskar-2026-native-seed-nani-nagalpar", clip="bhaskar-2026-native-seed-nani-nagalpar",
         summary="With Welspun Foundation, the Wel Netrutva Krishi Seva Kendra began giving out native seed: 6,000 kg from Nani Nagalpar this year, and over 12,000 kg across all centres.",
         body=["Divya Bhaskar reported that the distribution of native (desi) seed began at the Wel Netrutva Krishi Seva Kendra at Nani Nagalpar, Anjar taluka – organised by KFFFDT with the support of Welspun Foundation – to bring back traditional seeds that were disappearing.",
               "The Trust has run this campaign on a large scale since 2018. According to the report, more than one lakh kg of native seed has been shared so far, and more than 160 dryland farmers now grow native seed themselves.",
               "This year 6,000 kg is to go out from Nani Nagalpar and more than 12,000 kg through all the centres – seeds such as Gundri jowar, Gulabi guvar, til, desi bajra, moong and math that suit Kutch's rainfed farms."],
         link="p-agriculture-development.html", link_label="Anmol Beej Bank"),
    dict(slug="jal-mandir-392-tanks", date="2026-01-01", when="2026", type="milestone", source="KFFFDT brochure 2026",
         title="Kutch Jal Mandir Abhiyan: 392 tanks in 196 villages", img="gal/jal-17",
         summary="The campaign has now revived 392 village tanks in 196 villages, for ₹650.05 lakh – 45% of it paid by the villagers themselves.",
         body=["According to the Trust's 2026 brochure, the Kutch Jal Mandir Abhiyan has revived 392 traditional village tanks in 196 villages since 2012.",
               "The total cost is ₹650.05 lakh: ₹356.55 lakh as project support (54.85%) and ₹293.5 lakh from the communities (45.15%), mostly as tractors, labour and cash. The brochure counts more than 4 lakh animals and 3 lakh people who benefit.",
               "Season by season, from the Jal Mandir records: 112 tanks from 2012 to 2021, 160 in 2022, 61 in 2023–24 and 56 between December 2024 and June 2025."],
         link="p-kutch-jal-mandir-abhiyan.html", link_label="See the project"),
    dict(slug="water-warriors-of-kutch", date="2025-10-04", when="4 Oct 2025", type="media", source="Indian Masterminds",
         title="'Water Warriors of Kutch' – Indian Masterminds", img="gal/jal-15",
         summary="Indian Masterminds told the Jal Mandir story with former Kutch Collector Remya Mohan and the Trust's director Jayesh Lalka: nearly 390 ponds since 2012, and a goal of 500.",
         body=["Indian Masterminds wrote about the Kutch Jal Mandir Abhiyan as a people-led answer to drought: since 2012 nearly 390 ponds have been built or renovated across Kutch, with a goal of more than 500.",
               "“When we started this program in 2012, we called upon people to support us,” the Trust's director Jayesh Lalka told the magazine. “All excavation material, transportation, support of tractors, everything came from the people – villagers, farmers, and livestock owners.”",
               "Former Kutch Collector Remya Mohan recalled the drought of 2017, “like one that occurs once in 30 years”, when the administration extended the community campaign into a drive for a drought-free Kutch. Villagers said that when bore wells run dry the ponds still hold water, so herds no longer have to migrate far in search of it."],
         link="p-kutch-jal-mandir-abhiyan.html", link_label="See the project"),
    dict(slug="389-tanks-across-kutch", date="2025-08-04", when="4 Aug 2025", type="media", source="Divya Bhaskar",
         title="389 tanks across Kutch, built with the villages", img="updates/bhaskar-2025-389-tanks", clip="bhaskar-2025-389-tanks",
         summary="Divya Bhaskar counted 389 Jal Mandir tanks built across Kutch from 2012 to 2025 – ₹6.50 crore in all, 45% paid by the villagers – and a next target of 501.",
         body=["In its 'Monday Positive' feature, Divya Bhaskar reported that from 2012 to 2025 the Kutch Jal Mandir Abhiyan built 389 tanks across the district for people, herds and wildlife, working every month from March to July with machines, engineering help and voluntary labour from nearby villages.",
               "The villagers trusted the campaign and paid ₹2.93 crore – 45% of the ₹6.50 crore cost – while donors gave ₹3.57 crore.",
               "Lakhpat, declared 'no source' for drinking water, got the most tanks. In Bhuj taluka 22 were built at Sedata, Bharapar, Surajpar and Sanosara; two serve camels, one at Hanuman Bet in Khadir serves wild asses, and one at Malu Wandh – 49 km from Rapar, near the border – serves families far from any town. The next target is 501 tanks."],
         link="p-kutch-jal-mandir-abhiyan.html", link_label="See the project"),
    dict(slug="pest-traps-at-pantiya", date="2025-08-04", when="4 Aug 2025", type="media", source="Kutchmitra (Krushimitra)",
         title="Pheromone traps instead of pesticide at Pantiya", img="updates/kutchmitra-2025-ipm-pantiya", clip="kutchmitra-2025-ipm-pantiya",
         summary="With Welspun Foundation, the Trust brought integrated pest management to 350 acres at Pantiya in Anjar – a first in Kutch.",
         body=["Kutchmitra's farm page reported that at Pantiya village in Anjar taluka the Trust and Welspun Foundation set up pheromone traps and sticky pads on 350 acres – the first such effort in Kutch.",
               "The traps catch pests before they multiply, so farmers need far less chemical pesticide – part of the Trust's push for chemical-free farming through its Bio Resource Centres."],
         link="p-agriculture-development.html", link_label="Agriculture development"),
    dict(slug="kalara-wandh-pupils-plant-trees", date="2025-06-02", when="2 Jun 2025", type="media", source="Divya Bhaskar",
         title="Kalara Wandh's pupils plant 2,000 trees", img="updates/bhaskar-2025-kalara-wandh-trees", clip="bhaskar-2025-kalara-wandh-trees",
         summary="Before their new school building opened, the teacher and pupils of Kalara Wandh in Lakhpat planted 2,000 trees as the 'Sundar Van Bal Vatika'.",
         body=["Divya Bhaskar reported that the children of Kalara Wandh, a small herders' settlement in Lakhpat taluka, spent their summer holiday planting about 2,000 trees around their school with its only teacher and the villagers, before the building was inaugurated.",
               "The primary school started in 2017. After years of studying in the open, the children now have three rooms; 60 pupils study in classes 1 to 8.",
               "The planting – palms, neem, tamarind, date palms, jamun, gulmohar and more – was supported by Concern India Foundation, with KFFFDT and Setu Abhiyan. A fence, a gate and a pipeline from the nearby tank keep the young trees safe and watered."],
         link="p-primary-education-for-unreached-community.html", link_label="Education"),
    dict(slug="bhada-stores-rain-grows-fodder", pin="bhada-gauchar", date="2024-12-09", when="9 Dec 2024", type="media", source="Divya Bhaskar",
         title="Bhada stores 4 crore litres of rain and grows its own fodder", img="updates/bhaskar-2024-bhada-gauchar", clip="bhaskar-2024-bhada-gauchar",
         summary="Divya Bhaskar told how Bhada cleared 100 acres of its gauchar, grew 1,500 maund of fodder and now sells 700 litres of milk a day.",
         body=["In its 'Monday Positive' feature, Divya Bhaskar described how the small village of Bhada in Mandvi taluka, working together, deepened its tank to hold about 4 crore litres more rainwater and cleared 100 acres of its 400-acre gauchar of Gando Baval with a JCB, with the help of the Trust's Jayesh Lalka.",
               "For three years about 1,500 maund of fodder has grown there each year, and the village now sells about 700 litres of milk a day.",
               "Gifts from villagers and supporters pay for the work. Reliance Foundation set up drip irrigation on three acres, and Concern India Foundation fenced 20 acres."],
         link="p-agriculture-development.html", link_label="Grazing land development"),
    dict(slug="handbook-for-herders", date="2024-08-19", when="19 Aug 2024", type="media", source="Divya Bhaskar",
         title="A handbook on traditional animal care", img="updates/bhaskar-2024-herders-handbook", clip="bhaskar-2024-herders-handbook",
         summary="With Welspun Foundation, the Trust prepared a booklet on traditional remedies, vaccination and good animal husbandry for the milk collection centres of 20 villages.",
         body=["Under Welspun Foundation's Wel-Netrutva programme, KFFFDT prepared a booklet on traditional veterinary remedies, vaccination and good animal husbandry. Anjar MLA Trikambhai Chhanga released it, with Welspun's Sanjeev Ranjan and Girish Mathur and the Trust's Jayesh Lalka present.",
               "Copies are kept at the milk collection centres of 20 villages, so herders can treat common ailments at home with plants they already have, vaccinate on time and save on costly treatment."],
         link="p-animal-health-care.html", link_label="Animal health care"),
    dict(slug="jangi-women-plant-trees", date="2024-08-07", when="7 Aug 2024", type="media", source="Divya Bhaskar",
         title="70 women plant trees at Jangi", img="updates/bhaskar-2024-jangi-plantation", clip="bhaskar-2024-jangi-plantation",
         summary="Jangi Gram Panchayat held a plantation at the Meghwal community's Nirvan Dham: 70 women planted 250 saplings, with fencing from the Trust.",
         body=["Divya Bhaskar reported a tree-planting programme by Jangi Gram Panchayat (Bhachau taluka) at the Meghwal community's Nirvan Dham. Led by the sarpanch and to the beat of the dhol, about 70 women planted some 250 saplings – banyan, neem, tamarind, umaro, gulmohar and more.",
               "The Trust, with Concern India Foundation, provided the wire fencing that protects them; drip irrigation is to follow after the rains. Setu Abhiyan and Unnati also took part."],
         link="p-agriculture-development.html", link_label="Tree plantation"),
    dict(slug="bio-resource-centre-nani-nagalpar", date="2024-07-01", when="2024", type="media", source="Kutchmitra (Krushimitra)",
         title="Bio Resource Centre at Nani Nagalpar: feeding the soil", img="updates/kutchmitra-2024-brc-nani-nagalpar", clip="kutchmitra-2024-brc-nani-nagalpar",
         summary="Kutchmitra's farm page visited the Trust's second Bio Resource Centre, at Nani Nagalpar, which serves farmers of about 20 villages.",
         body=["Kutchmitra's Krushimitra page described the Trust's work to bring the soil back to life with chemical-free farming. The first Bio Resource Centre opened at Nani Khakhar in Mandvi taluka – the first in Gujarat – and a second at Nani Nagalpar in Anjar taluka in August 2023, now used by farmers of about 20 villages.",
               "The centres make bio-inputs such as Micro BX for soil microbes, Micro BXP for crop protection and Bhu Shakti granular manure, along with micronutrient mixes. A litre of Micro BX, enough for an acre, costs about ₹1,500 in the market but ₹120 at the centre.",
               "Project manager Rajubhai Chavda and agriculture expert Dhruti Panchani guide the farmers, under the direction of the Trust's Jayesh Lalka."],
         link="p-agriculture-development.html", link_label="Bio Resource Centres"),
    dict(slug="krishi-seva-kendra-nani-nagalpar", date="2024-04-07", when="Apr 2024", type="media", source="Newspaper clipping",
         title="Krishi Seva Kendra opens at Nani Nagalpar", img="updates/clipping-2024-ksk-nani-nagalpar", clip="clipping-2024-ksk-nani-nagalpar",
         summary="With Welspun Foundation, the Wel Netrutva Krishi Seva Kendra opened at Nani Nagalpar (Anjar), aiming to build Gujarat's largest native seed bank.",
         body=["A newspaper report from Anjar described the opening of the Wel Netrutva Krishi Seva Kendra at Nani Nagalpar, set up by Welspun Foundation with the Gram Panchayat and KFFFDT. Welspun Foundation's director Harishchandra Gupta, sarpanch Shamjibhai Hirani and Welspun's Sanjeev Ranjan inaugurated it.",
               "The centre promotes native seeds and chemical-free farming, and its Bio Resource Centre trains farmers in using beneficial bacteria, integrated pest management and soil and water testing. Welspun Foundation spoke of building Gujarat's largest native seed bank, and the guests planted trees by the village tank."],
         link="p-agriculture-development.html", link_label="Agriculture development"),
    dict(slug="native-seeds-lifeline-of-dry-farming", pin="fruit", date="2022-02-28", when="28 Feb 2022", type="media", source="Kutchmitra",
         title="Native seeds: a lifeline for dry farming", img="updates/kutchmitra-2022-native-seeds", clip="kutchmitra-2022-native-seeds",
         summary="Kutchmitra wrote about the Trust's campaign with Aarti Foundation to bring native seeds back to the dry farms of the Khadir area.",
         body=["Kutchmitra's farm column called native seed 'the lifeline of dry farming' and reported on a new campaign by KFFFDT and Aarti Foundation in the villages of the Khadir area, where farmers growing native seed were pleased with their harvests.",
               "Native varieties of millet, sorghum, pulses and oilseeds need little water and no chemical inputs, and give fodder as well as grain – which is why the Trust's Anmol Beej Bank keeps and shares them."],
         link="p-agriculture-development.html", link_label="Anmol Beej Bank"),
    dict(slug="story-video-dry-beds-to-full-tanks", prog="kutch-jal-mandir-abhiyan", date="2026-11-21", when="Nov 2026", type="story", source="KFFFDT",
         title="New story video: From dry beds to full tanks", img="updates/story-video",
         summary="A 75-second film, with voice-over, on how Kutch's villages bring their old tanks back to life – made from our own field photos.",
         body=["Kutch gets just 312 mm of rain a year, on about 13 days, and roughly 70% of it runs off to the sea. Our new short film follows one Kutch Jal Mandir Abhiyan story from a cracked, dry tank bed to a full village tank.",
               "It shows how each village decides together, how the project funds the excavator while villagers bring their own tractors, and what changes when the monsoon arrives."],
         link="gallery.html", link_label="Watch the video"),
    dict(slug="jal-mandir-332-tanks", date="2024-12-31", when="2024", type="milestone", source="Project profile 2012–2024",
         title="Kutch Jal Mandir Abhiyan: 332 village tanks revived", img="gal/jal-14",
         summary="Between 2012 and 2024, 332 traditional village tanks were revived, adding 8,835.93 lakh litres of water storage.",
         body=["Since 2012 the Kutch Jal Mandir Abhiyan has revived 332 existing storage tanks (Jal Mandirs) with community participation, increasing water storage capacity by 8,835.93 lakh litres.",
               "The total project expenditure was ₹525.32 lakh: ₹297.49 lakh came as project support and ₹227.83 lakh as the villagers' own contribution in the form of tractors – about 43% of the cost.",
               "Every site needs a Gram Panchayat resolution and people's participation. Excavated silt is used to strengthen existing bunds and for agriculture."],
         link="p-kutch-jal-mandir-abhiyan.html", link_label="See the project profile"),
    dict(slug="monsoon-2024-aerial-views", prog="water-conservation", date="2024-09-02", when="Aug – Sep 2024", type="event", source="Drone survey",
         title="Monsoon 2024: village tanks seen from the air", img="gal/aerial-01",
         summary="Drone photos taken in August and September 2024 show village tanks across our working area holding monsoon water.",
         body=["In August and September 2024 we photographed village tanks from the air after the monsoon rains.",
               "The aerial views show tanks, embankments and the surrounding farmland – a record of how much water the revived structures hold after the rains."],
         link="gallery.html#aerial", link_label="View the aerial photos"),
    dict(slug="mann-ki-baat-jal-mandir", prog="kutch-jal-mandir-abhiyan", date="2022-03-31", when="31 Mar 2022", type="media", source="Kutchmitra",
         title="Jal Mandir mentioned in the Prime Minister's 'Mann Ki Baat'", img="updates/kutchmitra-2022-mann-ki-baat", clip="kutchmitra-2022-mann-ki-baat",
         summary="Kutchmitra reported that Prime Minister Narendra Modi spoke about rainwater harvesting in 'Mann Ki Baat' and mentioned Jal Mandirs for village ponds.",
         body=["Kutchmitra (Main Edition, 31 March 2022, page 10) reported that in 'Mann Ki Baat' the Prime Minister gave special emphasis to rainwater harvesting and mentioned Jal Mandirs for village ponds.",
               "The report notes that folk singer Lal Rambhiya's 'Jal Mandir Dayra' programmes had raised awareness in hundreds of Kutch villages, and that in Kantisen Shroff's centenary year Kutch Nav Nirman Abhiyan resolved to revive 100 Jal Mandirs with about 45% people's participation.",
               "At the time, work on 66 Jal Mandirs in 10 talukas of Kutch was complete, with campaign head Jayesh Lalka guiding the effort."]),
    dict(slug="world-water-day-2022-article", prog="kutch-jal-mandir-abhiyan", date="2022-03-22", when="World Water Day 2022", type="media", source="Article by Jayesh Lalka",
         title="World Water Day 2022: Jal Mandir Abhiyan – protecting Kutch's water culture", img="updates/world-water-day-2022-article", clip="world-water-day-2022-article",
         summary="On World Water Day 2022, our Managing Trustee Jayesh Lalka wrote about how villages, donors and panchayats are reviving Kutch's traditional tanks.",
         body=["For World Water Day 2022, Jayesh Lalka – Managing Trustee & Director of the Trust – wrote a newspaper article titled 'Jal Mandir Abhiyan: a commendable effort to protect our water culture'.",
               "The article describes how the campaign grew with the support of villagers, donors and gram panchayats across Kutch, and calls on village leaders to join it. The full article (in Gujarati) is shown below."]),
    dict(slug="anmol-beej-rath-launch", date=None, when="", type="media", source="Sandesh",
         title="Anmol Beej Rath sets out from Nani Khakhar", img="updates/sandesh-anmol-beej-rath", clip="sandesh-anmol-beej-rath",
         summary="Sandesh reported the launch of the Anmol Beej Rath to promote native (desi) seeds in 26 villages of Mandvi and Mundra talukas.",
         body=["Sandesh reported that Samriddhi Krishi Seva Kendra at Nani Khakhar (Mandvi taluka) – through the Bio Resource Centre, Anmol Beej Bank and Pashupalak Mitra – started promoting native seeds in 26 villages of Mandvi and Mundra talukas with the Anmol Beej Rath.",
               "Native-seed distribution centres were started at Nani Khakhar, Kathda, Bag, Gundiyali and Faradi (Mandvi taluka), Lodai (Bhuj), Dador (Nakhatrana), Siyot (Lakhpat) and Ratanpar (Khadir)."],
         link="p-agriculture-development.html", link_label="Agriculture programme"),
    dict(slug="brucellosis-vaccination-mundra", date=None, when="", type="media", source="Divya Bhaskar",
         title="Brucellosis vaccination for livestock in 11 villages of Mundra", img="updates/bhaskar-brucellosis-vaccination", clip="bhaskar-brucellosis-vaccination",
         summary="Divya Bhaskar reported a vaccination drive to protect dairy animals from brucellosis in 11 villages, with the support of Adani Foundation and other organisations.",
         body=["Divya Bhaskar reported that, under Adani Foundation's CSR programme in Mundra, dairy animals in 11 villages were being vaccinated against brucellosis – a bacterial disease that can cause abortion in cattle and buffaloes and can also spread to people.",
               "The work is carried out by Kutch Fodder Fruit & Forest Development Trust in the foundation's villages. According to the report, Kutch's brucellosis programme with the National Dairy Development Board, Kutch Nav Nirman Abhiyan and partner NGOs has run since 2012 in about 200 villages and has vaccinated more than 45,000 female animals; the Trust has also done this work for five years in 19 villages of Mandvi taluka with Tata Power."],
         link="p-animal-health-care.html", link_label="Animal health care"),
    dict(slug="pabasari-jal-mandir-kumbhardi", date=None, when="", type="event", source="Newspaper report",
         title="Pabasari Jal Mandir revival begins at Kumbhardi, Bhachau", img="updates/pabasari-kumbhardi-jal-mandir", clip="pabasari-kumbhardi-jal-mandir",
         summary="Work to deepen and clean the Pabasari tank at Kumbhardi village began with support from Aarti Foundation, Setu Abhiyan and the Gram Panchayat.",
         body=["Revival of the Pabasari Jal Mandir (village tank) at Kumbhardi in Bhachau taluka began as part of the Kutch Jal Mandir Abhiyan, with support from Aarti Foundation.",
               "The idea to deepen the tank and clear the surrounding waste and babool came from the village sarpanch, Devshibhai Rabari. Setu Abhiyan and the Gram Panchayat supported the work, and villagers contributed tractors. Jayesh Lalka praised the community's participation."],
         link="p-kutch-jal-mandir-abhiyan.html", link_label="Kutch Jal Mandir Abhiyan"),
]
UPDATES.sort(key=lambda u: u["date"] or "", reverse=True)   # newest first; undated clippings last
UPD = {u["slug"]: u for u in UPDATES}


# ---- links between programs, the timeline, updates and the 3D map ----
def u_prog(u):
    """Program page key (PROGRAMS) an update belongs to: prog=, else the program its button opens."""
    l = u.get("link") or ""
    return u.get("prog") or (l[2:-5] if l.startswith("p-") else "")


def tl_prog(e):
    """Program page key for a timeline entry, from its link= (a program page, or an update's program)."""
    l = e.get("link") or ""
    return l[2:-5] if l.startswith("p-") else u_prog(UPD[l[2:-5]]) if l.startswith("u-") and l[2:-5] in UPD else ""


def map_item(item_id):
    return next((it for it in X3D_ITEMS if it["id"] == item_id), None)


def map_link(it):
    """3D-map deep link for a map row: events open in the Events view, the rest inside their first program."""
    return "explore.html#events/" + it["id"] if it["type"] == "event" else "explore.html#%s/%s" % (it["program"][0], it["id"])


def u_map(u):
    """3D-map link for an update: pin= (a map row ID or a map program ID), else the map row that links to this update
    (an event before a project), else its program on the map when the program page has just one there. "" for none."""
    if u.get("pin"):
        it = map_item(u["pin"])
        return map_link(it) if it else "explore.html#" + u["pin"] if any(d["id"] == u["pin"] for d in X3D) else ""
    rows = sorted((it for it in X3D_ITEMS if it.get("link") == "u-%s.html" % u["slug"]), key=lambda it: it["type"] != "event")
    if rows:
        return map_link(rows[0])
    maps = [d["id"] for d in X3D if d["link"] == "p-%s.html" % u_prog(u)]
    return "explore.html#" + maps[0] if len(maps) == 1 else ""


def prog_links(k):
    """Program page: its projects and events from the timeline, its updates, and its programs on the 3D map."""
    tl = [e for e in TIMELINE if tl_prog(e) == k]
    ups = [u for u in UPDATES if u_prog(u) == k]
    maps = [d for d in X3D if d["link"] == "p-%s.html" % k]
    out = ""
    if tl:   # date order, like the timeline: an event with under= is folded inside its project ("Show 2 events")
        titles = {e["title"] for e in tl if e["type"] == "project"}
        kids = {}
        for e in tl:
            if e.get("under") in titles:
                kids.setdefault(e["under"], []).append(e)
        read = lambda e: f'<a class="more" href="{e["link"]}">Read the story →</a>' if e.get("link", "").startswith("u-") else ""
        def fold(es):
            if not es:
                return ""
            n = "%d event%s" % (len(es), "" if len(es) == 1 else "s")
            return (f'<details class="tlk"><summary><span class="s">Show {n}</span><span class="h">Hide {n}</span></summary><ol>'
                    + "".join(f'<li><b>{E(e["when"])}</b><span class="tlt t-event">Event</span><span class="pjt">{E(e["title"])}</span>{read(e)}</li>' for e in es) + "</ol></details>")
        items = "".join(f'<li><b>{E(e["when"])}</b><span class="tlt t-{e["type"]}">{"Project" if e["type"] == "project" else "Event"}</span><span class="pjt">{E(e["title"])}</span>'
                        f'{read(e)}{fold(kids.get(e["title"], []))}</li>' for e in tl if e.get("under") not in titles)
        out += ('<div class="sh reveal"><div><div class="kick">Our journey</div><h2 style="margin:0">Projects and events</h2></div>'
                f'<a class="more" href="about.html#timeline">Full timeline →</a></div><ul class="list pjl">{items}</ul>')
    if ups:
        out += ('<div class="sh reveal" style="margin-top:50px"><div><div class="kick">What&#8217;s new</div><h2 style="margin:0">News and updates</h2></div>'
                f'<a class="more" href="updates.html">All updates →</a></div><div class="ugrid">{"".join(ucard(u, delay=(i % 3) * .1) for i, u in enumerate(ups[:6]))}</div>')
    if maps:
        out += '<p class="pmap">' + "".join(f'<a class="btn ghost" href="explore.html#{d["id"]}">{E(d["short"])} on the 3D map</a>' for d in maps) + "</p>"
    return out


def check_links():
    """Every timeline/update link and map pin must exist; returns the problems (printed by the build)."""
    bad = []
    for e in TIMELINE:
        l = e.get("link") or ""
        if l and not os.path.exists(os.path.join(OUT, l)) and not (l.startswith("u-") and l[2:-5] in UPD) and not (l.startswith("p-") and l[2:-5] in PROGRAMS):
            bad.append("timeline %r: link %s not found" % (e["title"], l))
        if e.get("under") and not any(p["title"] == e["under"] and p["type"] == "project" for p in TIMELINE):
            bad.append("timeline %r: under=%r is not a project in the timeline" % (e["title"], e["under"]))
        if e.get("pin") and not map_item(e["pin"]):
            bad.append("timeline %r: map pin %s not on the map" % (e["title"], e["pin"]))
    bad += ["update %s: prog %s is not a program" % (u["slug"], u["prog"]) for u in UPDATES if u.get("prog") and u["prog"] not in PROGRAMS]
    bad += ["update %s: map pin %s not on the map" % (u["slug"], u["pin"]) for u in UPDATES if u.get("pin") and not u_map(u)]
    return bad
UTYPE = {"story": "Story", "milestone": "Milestone", "event": "Event", "media": "In the media"}

def ucard(u, cls="ucard reveal", delay=0.0):
    tag = UTYPE[u["type"]] + (" · " + E(u["source"]) if u["type"] == "media" else "")
    date = '<span class="udate">%s</span>' % E(u["when"]) if u["when"] else ""
    return (f'<a class="{cls}" data-t="{u["type"]}" href="u-{u["slug"]}.html" style="transition-delay:{delay:.2f}s">'
            f'<div class="uimg{" clip" if u.get("clip") else ""}"><img src="img/{u["img"]}.jpg" alt="" loading="lazy">{date}</div>'
            f'<div class="ub"><span class="utag t-{u["type"]}">{tag}</span><h3>{E(u["title"])}</h3><p>{E(u["summary"])}</p><span class="more">Read more →</span></div></a>')

def updates_home():
    cards = "".join(ucard(u, delay=i * .1) for i, u in enumerate(UPDATES[:3]))
    return ('<section><div class="wrap"><div class="sh reveal"><div><div class="kick">What&#8217;s new</div><h2 style="margin:0">Latest updates</h2>'
            '<p style="margin:.5em 0 0;color:var(--muted)">News, events, milestones and media coverage from our work across Kutch.</p></div>'
            f'<a class="more" href="updates.html">All updates →</a></div><div class="ugrid">{cards}</div></div></section>')

UPD_JS = r"""
(()=>{const sec=document.querySelector('.upd');if(!sec)return;const chips=[...sec.querySelectorAll('.fchips button')],cards=[...sec.querySelectorAll('.ugrid .ucard')],feat=sec.querySelector('.ufeat');
const set=f=>{chips.forEach(c=>c.classList.toggle('on',c.dataset.f===f));sec.dataset.f=f;let k=0;
 cards.forEach(c=>{const show=(f==='all'&&!c.classList.contains('dup'))||(f!=='all'&&c.dataset.t===f);c.classList.toggle('hide',!show);if(show){c.style.setProperty('--k',k++);c.classList.remove('pop');void c.offsetWidth;c.classList.add('pop')}});
 if(feat)feat.classList.toggle('hide',f!=='all')};
chips.forEach(c=>c.onclick=()=>set(c.dataset.f));})();
"""

def updates_page():
    f = UPDATES[0]
    feat = (f'<a class="ufeat reveal" href="u-{f["slug"]}.html"><div class="ufi"><img src="img/{f["img"]}.jpg" alt=""><span class="unew">Latest</span></div>'
            f'<div class="uft"><span class="utag t-{f["type"]}">{UTYPE[f["type"]]}</span><time>{E(f["when"])}</time><h2>{E(f["title"])}</h2><p>{E(f["summary"])}</p><span class="btn">Read more</span></div></a>')
    counts = {t: sum(1 for u in UPDATES if u["type"] == t) for t in UTYPE}
    chips = '<button class="on" data-f="all">All <small>%d</small></button>' % len(UPDATES) + "".join(
        '<button data-f="%s">%s <small>%d</small></button>' % (t, n, counts[t]) for t, n in UTYPE.items() if counts[t])
    cards = ucard(f, "ucard dup hide") + "".join(ucard(u, delay=(i % 3) * .1) for i, u in enumerate(UPDATES[1:]))
    return (hero_page("Latest updates", "News, events, milestones and media coverage from our work across Kutch.", "gal/jal-12") +
            f'<section class="upd" data-f="all"><div class="wrap">{feat}<div class="fchips">{chips}</div><div class="ugrid">{cards}</div>'
            '<p class="unote">Have news or a press clipping about our work? <a href="contact.html">Send it to us</a>.</p></div></section><script>' + UPD_JS + '</script>')

def update_page(i):
    u = UPDATES[i]
    newer, older = (UPDATES[i - 1] if i > 0 else None), (UPDATES[i + 1] if i + 1 < len(UPDATES) else None)
    k = u_prog(u)
    meta = (f'<div class="umeta"><span class="utag t-{u["type"]}">{UTYPE[u["type"]]}</span>' + (f'<time>{E(u["when"])}</time>' if u["when"] else "") + f'<span>{E(u["source"])}</span>'
            + (f'<a class="uprog" href="p-{k}.html">{E(PROGRAMS[k]["title"])}</a>' if k else "") + '</div>')
    body = "".join("<p>%s</p>" % E(x) for x in u["body"])
    clip = (f'<figure class="uclip"><a href="img/updates/{u["clip"]}.jpg" target="_blank" rel="noopener"><img src="img/updates/{u["clip"]}.jpg" alt="Newspaper clipping: {E(u["title"])}" loading="lazy"></a>'
            f'<figcaption>Original clipping{" – " + E(u["source"]) if u["source"] else ""} (Gujarati). Click to open full size.</figcaption></figure>') if u.get("clip") else ""
    to_map = u_map(u)
    btns = ((f'<a class="btn" href="{u["link"]}">{E(u["link_label"])}</a> ' if u.get("link") else "")
            + (f'<a class="btn ghost" href="{to_map}">See it on the 3D map</a>' if to_map else ""))
    btn = f'<p class="ubtns" style="margin-top:26px">{btns}</p>' if btns else ""
    same = [x for x in UPDATES if x is not u and k and u_prog(x) == k][:3]
    more = (f'<section class="alt-bg"><div class="wrap"><div class="sh reveal"><div><div class="kick">More from this program</div><h2 style="margin:0">{E(PROGRAMS[k]["title"])}</h2></div>'
            f'<a class="more" href="p-{k}.html">The program →</a></div><div class="ugrid">{"".join(ucard(x, delay=j * .1) for j, x in enumerate(same))}</div></div></section>') if same else ""
    nav = '<div class="unav">' + (f'<a href="u-{newer["slug"]}.html"><small>← Newer</small>{E(newer["title"])}</a>' if newer else "<span></span>") + \
          (f'<a class="r" href="u-{older["slug"]}.html"><small>Older →</small>{E(older["title"])}</a>' if older else "<span></span>") + '</div>'
    hero_img = None if u.get("clip") else u["img"]
    return hero_page(u["title"], u["summary"], hero_img) + (f'<section><div class="wrap" style="max-width:820px">{meta}<div class="ubody">{body}</div>{clip}{btn}'
            f'<p style="margin-top:34px"><a class="more" href="updates.html">← All updates</a></p>{nav}</div></section>{more}')

# ---- Rain section: lives on the Water Conservation page (was on home) ----
RAIN_SECTION = f"""<section class="alt-bg"><div class="wrap"><div class="sub-h reveal"><div class="kick">The problem we solve</div><h2>Where does Kutch's rain go?</h2><p>Just 312 mm falls in about 13 rainy days a year – and about 70% of it runs off to the sea.</p></div>
<div class="opt reveal"><button class="on" data-v="v1">Where the rain goes</button><button data-v="v2">When it rains</button></div>
<div class="rain-box reveal" id="rb"><div class="views">
<div class="view on" id="v1"><div class="dots">{DOTS}</div>
<div class="bigs"><div><b data-count="70" data-suffix="%">0</b><span>runs off to the sea</span></div><div class="g"><b data-count="30" data-suffix="%">0</b><span>stays on the land – what tanks &amp; check dams hold</span></div></div>
<div class="legend"><span><b style="background:#5fa8d3"></b>every drop = 1% of the rain</span><button class="replay" type="button">↻ Replay</button></div></div>
<div class="view" id="v2"><div class="yr">{YR}</div>
<div class="bigs"><div class="g"><b data-count="13">0</b><span>rainy days in a typical year</span></div><div><b data-count="352">0</b><span>days with no rain at all</span></div></div>
<div class="legend"><span><b style="background:#2f86c0"></b>rainy day (monsoon; dates illustrative)</span><span><b style="background:#d9cdb0"></b>dry day · one row per month</span><button class="replay" type="button">↻ Replay</button></div></div>
</div>
<div class="tankcol">{TANK}<div class="tbig"><b data-count="392">0</b> <small>village tanks</small></div><p style="margin:.2em 0 .6em"><b style="color:var(--green)">in <span data-count="196">0</span> villages</b> revived since 2012</p>
<p style="color:var(--muted);font-size:.95rem">Every Jal Mandir gets a name plate with the donor's name.</p>
<a class="btn" href="support.html?program=jal">Fund a Jal Mandir tank</a> &nbsp; <a class="btn ghost" href="p-kutch-jal-mandir-abhiyan.html">See the project</a></div></div></div></section>"""


# ---- Home: Fodder, Fruit & Forest – what the Trust's name stands for ----
# Figures come from the Agriculture & fodder rows of ACT and the agriculture program page.
def _sky(gid, cloud_x):
    return (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4ecd6"/><stop offset="1" stop-color="#fbf7ec"/></linearGradient></defs>'
            f'<rect width="400" height="300" fill="url(#{gid})"/><circle class="sun" cx="334" cy="58" r="24" fill="#f2c46b"/>'
            f'<g transform="translate({cloud_x} 52)" opacity=".9"><g class="cl"><ellipse rx="28" ry="9" fill="#fff"/><ellipse cx="12" cy="-7" rx="15" ry="10" fill="#fff"/></g></g>')


def _fodder():
    import random
    R = random.Random(7)
    rows = [(170, .5, 15, "#a3c78b"), (194, .65, 13, "#86b571"), (220, .8, 12, "#66a05e"), (248, .95, 10, "#4f8f55"), (282, 1.12, 9, "#3f7a4f")]
    g = []
    for r, (y, sc, n, col) in enumerate(rows):
        step = 400 / n
        for c in range(n):
            x = step * (c + .5) + R.uniform(-step * .25, step * .25)
            g.append('<g transform="translate(%.0f %.0f) scale(%s)"><g class="gr" style="--d:%.2fs"><path class="bl" style="--s:%.2fs;fill:%s" d="M-2 0Q-6-12-13-22Q-5-15 1 0ZM-2.4 0Q-2-20 0-36Q2-20 2.4 0ZM-1 0Q5-13 13-20Q4-10 2.5 0ZM-3 0Q-9-8-15-11Q-7-6-1 0Z"/></g></g>'
                     % (x, y + R.uniform(-3, 3), sc, .25 + r * .22 + c * .045, R.uniform(0, 2), col))
    bales = "".join('<g transform="translate(%d %d)"><g class="pp" style="--d:%.1fs"><rect x="-27" y="-24" width="54" height="26" rx="9" fill="#e4b65c" stroke="#b8862f" stroke-width="2"/><path d="M-14-24v26M0-24v26M14-24v26" stroke="#c4913a" stroke-width="1.6"/></g></g>' % b
                    for b in [(320, 288, 2.5), (368, 292, 2.7), (344, 268, 2.9)])
    return ('<svg class="sc" viewBox="0 0 400 300" role="img" aria-label="Grass growing row by row across a field, with fodder bales">' + _sky("skF", 80)
            + '<path class="gnd" d="M0 162Q90 142 200 154T400 150V300H0Z" fill="#e2cf9f" style="--g:#bcd597"/>' + "".join(g) + bales + "</svg>")


FRUITS = [(-60, -110), (-35, -142), (-10, -104), (15, -150), (40, -120), (62, -98), (-48, -172), (5, -182), (38, -176), (-20, -128), (25, -94), (-72, -88), (72, -132), (-4, -160), (52, -150), (-38, -96)]


def _fruit():
    orchard = "".join('<g transform="translate(%d %d) scale(%s)"><g class="gw" style="--d:%.2fs"><rect x="-2.5" y="-16" width="5" height="17" rx="2" fill="#8a6440"/><circle cy="-25" r="13" fill="#7fab69"/><circle cx="7" cy="-21" r="9" fill="#70a05e"/></g></g>' % t
                      for t in [(30, 160, .8, .2), (78, 154, .7, .3), (118, 158, .6, .45), (276, 156, .6, .4), (322, 152, .75, .35), (366, 158, .85, .25)])
    fruits = "".join('<g transform="translate(%d %d)"><g class="fp" style="--d:%.2fs"><circle r="8" fill="#e98b2a"/><circle cx="-2.6" cy="-2.6" r="2.4" fill="#f8c37f"/><path d="M0-8q4-5 9-4q-3 5-9 4" fill="#6fae5a"/></g></g>' % (x, y, .9 + k * .12)
                     for k, (x, y) in enumerate(FRUITS))
    tree = ('<g transform="translate(170 272)"><path d="M-12 0Q-7-46-5-92L5-92Q8-46 14 0Z" fill="#7a5634"/><path d="M-3-60Q-26-80-40-96M3-70Q24-88 40-100" stroke="#7a5634" stroke-width="7" stroke-linecap="round" fill="none"/>'
            '<g class="cn"><circle cy="-130" r="62" fill="#3f7a4f"/><circle cx="-54" cy="-104" r="42" fill="#4a8756"/><circle cx="54" cy="-106" r="44" fill="#4a8756"/><circle cx="-28" cy="-166" r="38" fill="#4f8d5b"/><circle cx="30" cy="-164" r="40" fill="#4f8d5b"/></g>'
            + fruits + "</g>")
    basket = ('<g transform="translate(300 274)">' + "".join('<g transform="translate(%d %d)"><g class="fp" style="--d:%.1fs"><circle r="8" fill="#e98b2a"/><circle cx="-2.6" cy="-2.6" r="2.4" fill="#f8c37f"/></g></g>' % f for f in [(-12, -24, 4.1), (12, -24, 4.3), (0, -28, 4.5)])
              + '<path d="M-30-22H30L22 4H-22Z" fill="#c4904f" stroke="#9c6b33" stroke-width="2" stroke-linejoin="round"/><path d="M-27-12H27M-25-2H25" stroke="#9c6b33" stroke-width="1.5"/></g>')
    drop = '<g transform="translate(232 174)"><g class="fd"><circle r="8" fill="#e98b2a"/><circle cx="-2.6" cy="-2.6" r="2.4" fill="#f8c37f"/></g></g>'
    return ('<svg class="sc" viewBox="0 0 400 300" role="img" aria-label="Fruit appearing on a tree, one dropping into a basket">' + _sky("skR", 250)
            + '<path class="gnd" d="M0 168Q120 148 220 162T400 158V300H0Z" fill="#e2cf9f" style="--g:#bcd597"/>' + orchard + tree + drop + basket + "</svg>")


def _tree(x, y, sc, d, tall, back):
    c1, c2 = ("#8ab474", "#7aa865") if back else ("#3f7a4f", "#4f8d5b")
    if tall:
        shape = f'<rect x="-3.5" y="-46" width="7" height="48" rx="3" fill="#7a5634"/><ellipse cy="-78" rx="20" ry="40" fill="{c1}"/><ellipse cx="-6" cy="-68" rx="11" ry="25" fill="{c2}"/>'
    else:
        shape = f'<rect x="-4" y="-38" width="8" height="40" rx="3" fill="#7a5634"/><circle cy="-60" r="30" fill="{c1}"/><circle cx="-22" cy="-45" r="20" fill="{c2}"/><circle cx="22" cy="-47" r="21" fill="{c2}"/>'
    return f'<g transform="translate({x} {y}) scale({sc})"><g class="gw" style="--d:{d:.2f}s">{shape}</g></g>'


def _forest():
    back = [(40, 168, .55, 0), (118, 160, .62, 1), (205, 166, .5, 0), (292, 158, .6, 1), (372, 166, .55, 0)]
    front = [(78, 264, 1, 0), (170, 274, 1.15, 1), (262, 266, .95, 0), (348, 272, 1.05, 1)]
    trees = "".join(_tree(x, y, sc, .3 + k * .14, tall, True) for k, (x, y, sc, tall) in enumerate(back))
    seeds = trees_f = ""
    for k, (x, y, sc, tall) in enumerate(front):
        d = .9 + k * .28
        seeds += f'<circle class="sd" cx="{x}" cy="{y - 4}" r="4.5" fill="#8a6a45" style="--d:{d - .8:.2f}s"/>'
        trees_f += _tree(x, y, sc, d, tall, False)
    birds = '<g transform="translate(0 92)"><g class="bd"><path d="M0 0q6-7 12 0q6-7 12 0"/><path d="M30-12q5-6 10 0q5-6 10 0"/></g></g>'
    return ('<svg class="sc" viewBox="0 0 400 300" role="img" aria-label="Seed balls falling and trees growing across dry land">' + _sky("skT", 120)
            + '<path class="gnd" d="M0 172Q100 148 210 164T400 156V300H0Z" fill="#e6d6ab" style="--g:#c6dba3"/>' + trees
            + '<path class="gnd" d="M0 236Q120 214 240 232T400 226V300H0Z" fill="#dcc794" style="--g:#a9c987"/>' + seeds + trees_f + birds + "</svg>")


FFF_ICON = {
    "fodder": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 21V9M12 21c-1-5-4-8-8-9M12 21c1-5 4-8 8-9M12 13c-1-3-3-5-5-6M12 13c1-3 3-5 5-6"/></svg>',
    "fruit": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="14" r="7"/><path d="M12 7c0-2 1-4 3-4M12 7c-2-2-5-2-6 0"/></svg>',
    "forest": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 22v-6M6 16h12l-6-7zM8 11h8l-4-7z"/></svg>',
}
FFF_TABS = [
    dict(key="fodder", label="Fodder", scene=_fodder, tag="Fodder security", h="Green fodder for the dry months",
         p="Livestock needs fodder all year, even when the rain fails. We give fodder seeds to rainfed farmers and Napier (NB21) green-fodder cuttings to irrigated farmers, develop village grazing land (gauchar) and help families build fodder storage sheds.",
         big=("1800000", 0, "Napier green-fodder cuttings given out – 18 lakh and counting"),
         mini=[("1464", "farmers growing Napier"), ("160", "acres of grazing land in 4 villages"), ("278", "farmers with fodder storage sheds")],
         links=[("p-agriculture-development.html", "See agriculture &amp; fodder")]),
    dict(key="fruit", label="Fruit", scene=_fruit, tag="Horticulture", h="Fruit trees on dry farms",
         p="Fruit plants give rainfed farms a crop that lasts for years. Alongside saplings, farmers get soil and water testing at our Krishi Seva Kendra and chemical-free farming support from the Bio Resource Centre.",
         big=("21725", 0, "fruit plants promoted with farmers"),
         mini=[("2860", "farmers at our 3 Bio Resource Centres"), ("1400", "farmers in agriculture extension"), ("1", "Krishi Seva Kendra with a soil &amp; water lab")],
         links=[("p-agriculture-development.html", "See agriculture")]),
    dict(key="forest", label="Forest", scene=_forest, tag="Tree plantation", h="Bringing the trees back",
         p="The Trust began in 1989 because trees were disappearing from Kutch, and rainfall and harvests suffered with them. Today villages plant native trees on panchayat land with our help, we plant with the Indian Army in Bhuj, and we broadcast seed balls on open land.",
         big=("12000", 0, "native trees planted at 15 sites"),
         mini=[("35000", "seed balls broadcast on open land"), ("26.25", "Rs. lacs invested in plantation", 2), ("=1989", "the year we began, to bring the green back")],
         links=[("about.html", "Why we began"), ("p-agriculture-development.html", "See tree plantation")]),
]


def fff_section():
    btns = views = ""
    for i, t in enumerate(FFF_TABS):
        on = i == 0
        btns += '<button type="button" role="tab" id="ft-%s" aria-controls="f-%s" aria-selected="%s" data-v="f-%s"%s>%s%s</button>' % (
            t["key"], t["key"], "true" if on else "false", t["key"], ' class="on"' if on else "", FFF_ICON[t["key"]], t["label"])
        minis = ""
        for m in t["mini"]:
            val, label = m[0], m[1]
            if val.startswith("="):
                minis += '<div><b class="%s">%s</b><span>%s</span></div>' % ("t" if not val[1:].isdigit() else "", val[1:], label)
            else:
                minis += '<div><b data-count="%s"%s>0</b><span>%s</span></div>' % (val, ' data-dec="%d"' % m[2] if len(m) > 2 else "", label)
        links = "".join('<a class="btn%s" href="%s">%s</a>' % ("" if k == 0 else " ghost", h, l) for k, (h, l) in enumerate(t["links"]))
        n, dec, blabel = t["big"]
        views += ('<div class="view%s" id="f-%s" role="tabpanel" aria-labelledby="ft-%s"><div class="scene">%s</div>'
                  '<div class="finfo"><div class="ftag">%s</div><h3>%s</h3><p>%s</p>'
                  '<div class="fbig"><b data-count="%s"%s>0</b><span>%s</span></div><div class="fmini">%s</div>'
                  '<div class="fact">%s<button class="replay" type="button">↻ Replay</button></div></div></div>') % (
            " on" if on else "", t["key"], t["key"], t["scene"](), t["tag"], t["h"], t["p"], n, ' data-dec="%d"' % dec if dec else "", blabel, minis, links)
    return ('<section class="alt-bg fff" id="fff"><div class="wrap"><div class="sub-h reveal"><div class="kick">What our name stands for</div><h2>Fodder, Fruit &amp; Forest</h2>'
            "<p>Three words in our name, three kinds of work that keep Kutch's villages, livestock and land green.</p></div>"
            '<div class="opt reveal" role="tablist" aria-label="Fodder, fruit and forest">' + btns + "</div>"
            '<div class="views reveal">' + views + "</div></div></section>")


FFF = fff_section()


# ---- Explore Kutch in 3D (three.js scene in new/js/explore.js, vendored three.js r187 in new/vendor/three) ----
# lat/lon place each program on the real map (taluka level where the site or news names a place; "shown near" otherwise).
X3D_ICON = {
    "jal": '<path d="M12 3c3 4 6 7.5 6 11a6 6 0 0 1-12 0c0-3.5 3-7 6-11z"/>',
    "water": '<path d="M3 9c2-2 4-2 6 0s4 2 6 0 4-2 6 0M3 15c2-2 4-2 6 0s4 2 6 0 4-2 6 0"/>',
    "drink": '<path d="M4 9h9a3 3 0 0 1 3 3v2M8 9V5h5M16 18v2M4 6v6"/>',
    "fodder": '<path d="M12 21V9M12 21c-1-5-4-8-8-9M12 21c1-5 4-8 8-9M12 13c-1-3-3-5-5-6M12 13c1-3 3-5 5-6"/>',
    "fruit": '<circle cx="12" cy="14" r="7"/><path d="M12 7c0-2 1-4 3-4M12 7c-2-2-5-2-6 0"/>',
    "forest": '<path d="M12 22v-6M6 16h12l-6-7zM8 11h8l-4-7z"/>',
    "animal": '<path d="M7 8h10l1 5a6 6 0 0 1-12 0zM4 6l3 2M20 6l-3 2M10 15h4"/>',
    "rebuild": '<path d="M4 11l8-6 8 6v9H4zM10 20v-5h4v5"/>',
    "school": '<path d="M4 5h6a2 2 0 0 1 2 2v12a2 2 0 0 0-2-2H4zM20 5h-6a2 2 0 0 0-2 2v12a2 2 0 0 1 2-2h6z"/>',
    "centres": '<path d="M12 21s-7-6.2-7-12a7 7 0 0 1 14 0c0 5.8-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/>',
    # item types
    "t-project": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/>',
    "t-event": '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M8 3v4M16 3v4M4 10h16"/>',
    "t-centre": '<path d="M4 21V8l8-4 8 4v13M9 21v-5h6v5M3 21h18"/>',
    # places and panel actions
    "village": '<path d="M3 21h18M5 21v-8l4-3 4 3v8M13 21v-11l3-2 3 2v11M8 21v-3h2v3"/>',
    "taluka": '<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2zM9 4v14M15 6v14"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
    "share": '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.6 13.5 6.8 4M15.4 6.5l-6.8 4"/>',
    "heart": '<path d="M12 20s-8-4.6-8-10.2A4.4 4.4 0 0 1 12 7a4.4 4.4 0 0 1 8 2.8C20 15.4 12 20 12 20z"/>',
    "chat": '<path d="M4 20l1.3-3.9A8 8 0 1 1 8 19z"/><path d="M9 10h6M9 13h4"/>',
    "link": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    "more": '<circle cx="5" cy="12" r="1.3"/><circle cx="12" cy="12" r="1.3"/><circle cx="19" cy="12" r="1.3"/>',
}
X3D_SVG = lambda k: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>' % X3D_ICON[k]

# Programs: one pin each on the 3D map. lat/lon is where the program's pin (and its 3D props) sit.
X3D = [
    dict(id="jal", short="Jal Mandir", kick="Kutch Jal Mandir Abhiyan", title="Village tanks, revived together", lat=23.343, lon=70.263, where="392 village tanks in 196 villages, 2012–2026", color="#3b97cf",
         stat=["392", "village tanks revived in 196 villages since 2012"],
         text="Old village tanks are desilted with the community: the project pays for an excavator, villagers bring their tractors, and the silt goes back to strengthen bunds and fields.",
         facts=[["₹650 lakh", "spent on the tanks so far"], ["45%", "of it paid by the villagers"]], link="p-kutch-jal-mandir-abhiyan.html", link_label="Open Jal Mandir"),
    dict(id="water", short="Check dams", kick="Water conservation", title="Holding the rain where it falls", lat=22.993, lon=69.026, where="Watershed works in Abdasa and across Kutch", color="#2f86c0",
         stat=["705", "water structures built"],
         text="Storage and percolation tanks, check dams, farm ponds and recharge wells keep rainwater in the village and push it back into the ground.",
         facts=[["141", "storage tanks"], ["134", "farm ponds"]], link="p-water-conservation.html", link_label="Open water conservation"),
    dict(id="drink", short="Drinking water", kick="Drinking water · WASMO", title="Water schemes run by the village", lat=23.350, lon=69.265, where="Abdasa, Nakhatrana and Lakhpat talukas", color="#4aa7bf",
         stat=["56+", "villages with community-run water schemes"],
         text="Under WASMO, village committees build and manage their own drinking-water schemes, with roof-top rainwater harvesting at schools.",
         facts=[["2007", "Kandhay: Abdasa's first Nirmal Gram"], ["9", "roof-top harvesting systems"]], link="p-decentralized-drinking-water-supply-scheme-project.html", link_label="Open drinking water"),
    dict(id="fodder", short="Fodder", kick="Fodder security", title="Green fodder for village cattle", lat=22.879, lon=69.516, where="Farmers across Kutch; grazing-land pilot at Nani Khakhar", color="#5f9e4f",
         stat=["18 lakh+", "Napier (NB21) green-fodder cuttings"],
         text="Fodder seeds for rainfed farmers, Napier cuttings for irrigated farms, grazing land for the village herd and sheds to store dry fodder.",
         facts=[["1,464", "farmers growing Napier"], ["160 acres", "grazing land in 4 villages"]], link="p-agriculture-development.html", link_label="Open agriculture"),
    dict(id="fruit", short="Fruit & seeds", kick="Agriculture development", title="Orchards, seeds and healthy soil", lat=22.843, lon=69.275, where="Krishi Seva Kendras, Bio Resource Centres and native-seed centres across Kutch", color="#e08326",
         stat=["84,800 kg", "native seed given to 3,360 farmers"],
         text="Anmol Beej Bank – Gujarat's largest traditional seed bank – keeps local seeds alive, and the Bio Resource Centre helps farmers move to chemical-free farming.",
         facts=[["2,860", "farmers at 3 Bio Resource Centres"], ["88%", "lower fertiliser cost for them"]], link="p-agriculture-development.html", link_label="Open agriculture"),
    dict(id="forest", short="Forest", kick="Tree plantation", title="Bringing the trees back", lat=23.30, lon=69.73, where="With villages, and with the Indian Army in Bhuj", color="#3f7a4f",
         stat=["12,000+", "native trees planted at 15 sites"],
         text="The Trust began in 1989 because trees were disappearing from Kutch. We plant with villages and with the Indian Army in Bhuj, and broadcast seed balls on open land.",
         facts=[["35,000+", "seed balls broadcast"], ["90%", "native trees in panchayat plantations"]], link="p-agriculture-development.html", link_label="Plantation & grazing land"),
    dict(id="animal", short="Animal health", kick="Animal health care", title="Healthy herds, healthy families", lat=22.839, lon=69.725, where="Pashupalak Mitra and livestock centres; 11 villages in Mundra", color="#a4492b",
         stat=["25,000+", "animals cared for in Mandvi and Mundra during the lumpy outbreak"],
         text="Pashupalak Mitra centres vaccinate female calves, test milk and blood for Brucella and run awareness camps with pastoral families.",
         facts=[["25", "Abdasa villages in brucellosis control with NDDB"], ["3", "livestock service centres"]], link="p-animal-health-care.html", link_label="Open animal health"),
    dict(id="rebuild", short="Rebuilding", kick="Disaster management", title="After the 2001 earthquake", lat=23.17, lon=70.12, where="Earthquake relief and a village rebuilt", color="#c98a2b",
         stat=["134", "permanent houses built"],
         text="After the 2001 earthquake the Trust put up temporary shelters, then rebuilt a village with a school, community centre, drinking water, sanitation and solar street lights.",
         facts=[["174", "temporary shelters"], ["24", "houses repaired and retrofitted"]], link="p-natural-disaster-management.html", link_label="Open disaster relief"),
    dict(id="school", short="Schools", kick="Primary education", title="A school where there was none", lat=23.66, lon=68.86, where="Lakhpat taluka, the edge of the Rann and Bidada", color="#7d63b0",
         stat=["2", "schools for children the system missed"],
         text="Reaching the unreached: a Van Shala (forest school) at Kalara Wandh in Lakhpat, and a school for the children of salt-pan workers at Kadol, on the edge of the Rann.",
         facts=[["60", "pupils at Kalara Wandh, classes 1–8"], ["2,000", "trees planted by the school, 2025"]], link="p-primary-education-for-unreached-community.html", link_label="Open education"),
    dict(id="centres", short="Our centres", kick="Offices & field centres", title="Where the Trust works from", lat=23.130, lon=68.940, where="Registered at Kothara, run from Bhuj, field centres in four places", color="#2e5b3b",
         stat=["250+", "villages in eight talukas of Kutch"],
         text="Field centres bring farm advice, native seeds and animal care close to the villages: Samriddhi Krishi Seva Kendra at Nani Khakhar, Wel Netrutva Krishi Seva Kendra at Nani Nagalpar, Khadir Vistar Vikas Kendra at Ratanpar and the SPM Farm Bio Resource Centre near Punadi.",
         facts=[["1989", "registered at Kothara, Abdasa"], ["6", "offices and field centres"]], link="contact.html", link_label="Addresses & contact"),
]
for _d in X3D:
    _d["icon"] = _d["id"]

# Projects, events and centres. They appear on the map only after you pick their program.
# They live in a spreadsheet: data-src/projects.csv is a copy of the Trust's Google Sheet (see README.md, "Updating the map").
# Each row gets its real outline from new/data/boundaries.json; rows with problems are left off and listed by build().
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "data-src"))
import projects_sheet
X3D_ITEMS, X3D_PROBLEMS = projects_sheet.load(X3D)
projects_sheet.write_check_list(X3D_ITEMS)   # data-src/pin-positions.csv: how each pin was placed, for the Trust to check
X3D_TYPES = {"project": "Project", "event": "Event", "centre": "Centre"}
X3D_ITEM_KEYS = ("id", "program", "type", "short", "title", "place", "taluka", "lat", "lon", "approx", "when", "month", "text", "img", "img_alt", "link", "link_label", "area")

X3D_SEASON = {"Winter": "#5b7fd1", "Summer": "#e09a2f", "Monsoon": "#3b97cf", "Post-monsoon": "#6a9f4f"}
X3D_MONTHS = [
    ("January", "Jan", "Winter", "Cool, clear days. The Rann is white salt, Rann Utsav tents stand at Dhordo and migratory birds winter in Banni."),
    ("February", "Feb", "Winter", "Rabi crops ripen on irrigated farms and the village tanks slowly drop."),
    ("March", "Mar", "Summer", "The heat builds, the rabi harvest comes in and the last winter visitors leave."),
    ("April", "Apr", "Summer", "Hot, dry winds. Tanks run low and mango fruit sets in the orchards."),
    ("May", "May", "Summer", "The hottest month. Many tanks are dry – the time to desilt them before the rains."),
    ("June", "Jun", "Summer", "Kesar mangoes are picked, the first showers arrive and farmers get ready to sow."),
    ("July", "Jul", "Monsoon", "The monsoon reaches Kutch: kharif sowing begins and the tanks start to fill."),
    ("August", "Aug", "Monsoon", "The heart of the monsoon. The Rann floods and the land turns green."),
    ("September", "Sep", "Monsoon", "The rains taper off; tanks and check dams are full."),
    ("October", "Oct", "Post-monsoon", "Kharif harvest. The Rann still holds water and migratory birds begin to arrive."),
    ("November", "Nov", "Winter", "The Rann dries to white salt, Rann Utsav begins at Dhordo and rabi crops are sown."),
    ("December", "Dec", "Winter", "Cool and bright: the white Rann at its best, with cranes and flamingos in Banni and the Rann."),
]

X3D_CSS = """
.x3d{--hh:67px;position:relative;height:calc(100svh - var(--hh));min-height:520px;overflow:hidden;background:linear-gradient(#b9d6ea,#cfe3ea 70%);isolation:isolate}
.x3d>canvas{position:absolute;inset:0;width:100%!important;height:100%!important;display:block;touch-action:none;outline:none}
.xg{background:rgba(255,252,244,.6);-webkit-backdrop-filter:blur(20px) saturate(1.6);backdrop-filter:blur(20px) saturate(1.6);border:1px solid rgba(255,255,255,.72);box-shadow:inset 0 1px 0 rgba(255,255,255,.85),0 22px 50px -22px rgba(25,45,30,.5)}
.xtitle{position:absolute;left:22px;top:22px;z-index:6;max-width:330px;padding:16px 20px;border-radius:24px}
.xtitle{transition:padding .4s}.xtitle.mini{padding:12px 18px}.xtitle.mini h1{font-size:1.35rem;margin:.1em 0 0}.xtitle.mini p{display:none}
.x2d{display:inline-block;margin-top:8px;font-size:.8rem;font-weight:600;color:var(--green)}.x2d:hover{text-decoration:underline}.xtitle.mini .x2d{margin-top:6px}.xtitle .kick{margin:0}.xtitle h1{font:700 1.75rem/1.1 Fraunces,serif;margin:.15em 0 .35em;color:var(--ink)}.xtitle p{margin:0;font-size:.86rem;line-height:1.45;color:#4c584d}
.xpins{position:absolute;inset:0;z-index:4;pointer-events:none;overflow:hidden}
.xlabels{position:absolute;inset:0;z-index:3;pointer-events:none;overflow:hidden}
.xlab{position:absolute;left:0;top:0;white-space:nowrap;transition:opacity .4s;will-change:transform}.xlab.off{opacity:0}
.xlab.town,.xlab.peak{font:600 .74rem/1.1 Inter,sans-serif;color:#1d2a1f;text-shadow:0 0 3px #fff,0 0 7px rgba(255,255,255,.95);translate:-50% -4px}
.xlab.town:before{content:"";display:block;width:7px;height:7px;margin:0 auto 3px;border-radius:50%;background:#1d2a1f;box-shadow:0 0 0 2px #fff}
.xlab.peak{color:#5a3d22}.xlab.peak:before{content:"▲";display:block;text-align:center;font-size:.7rem;margin-bottom:1px}
.xlab.region{font:600 .78rem/1 Inter,sans-serif;letter-spacing:.22em;text-transform:uppercase;color:rgba(70,62,44,.72);translate:-50% -50%;text-shadow:0 0 8px rgba(255,255,255,.7)}
.xlab.water{font:italic 500 .92rem/1 Inter,sans-serif;letter-spacing:.06em;color:rgba(255,255,255,.88);translate:-50% -50%;text-shadow:0 1px 4px rgba(10,50,80,.45)}
.xlegend{display:flex;flex-wrap:wrap;gap:6px 12px;margin-top:10px;font-size:.73rem;color:#4c584d}.xlegend span{display:inline-flex;align-items:center;gap:5px}
.xlegend i{width:11px;height:11px;border-radius:3px;background:var(--s);border:1px solid rgba(0,0,0,.14)}.xlegend .bd i{width:16px;height:0;border:0;border-top:2px dashed #d4932f;border-radius:0}
.xlegend .tb i,.xlegend .vb i{width:16px;height:0;border:0;border-radius:0;border-top:1.5px solid rgba(91,74,51,.75)}.xlegend .vb i{border-top:1px solid rgba(47,44,36,.5)}
.xcred{margin-top:9px;font-size:.64rem;line-height:1.4;color:#6b766c}.xtitle.mini .xlegend{display:none}.xtitle.mini .xcred{margin-top:4px}
.xpin{position:absolute;left:0;top:0;pointer-events:auto;display:flex;align-items:center;gap:7px;padding:5px 12px 5px 5px;border-radius:99px;border:1px solid rgba(255,255,255,.75);background:rgba(255,252,244,.74);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);font:600 .8rem/1 Inter,sans-serif;color:var(--ink);white-space:nowrap;cursor:pointer;transform-origin:50% 100%;box-shadow:0 10px 24px -12px rgba(0,0,0,.45);transition:opacity .3s,background .3s,box-shadow .3s;will-change:transform}
.xpin[hidden]{display:none}
.xpins.many .xpin{-webkit-backdrop-filter:none;backdrop-filter:none;background:rgba(255,252,244,.93)}.xpins.many .xpin.on,.xpins.many .xpin:hover{background:#fff}
.xpin i{width:26px;height:26px;border-radius:50%;display:grid;place-items:center;background:var(--c);color:#fff;flex:none}.xpin svg{width:15px;height:15px}
.xpin em{font-style:normal;min-width:20px;height:20px;padding:0 6px;margin:0 -5px 0 1px;border-radius:99px;background:color-mix(in srgb,var(--c) 16%,#fff);color:color-mix(in srgb,var(--c) 75%,#1d2a1f);font:700 .7rem/20px Inter,sans-serif;text-align:center}
.xpin:after{content:"";position:absolute;left:50%;top:100%;width:2px;height:calc(10px + var(--lift,0px));margin-left:-1px;background:linear-gradient(rgba(255,255,255,.95),rgba(255,255,255,.25))}
.xpin:hover,.xpin.on{background:#fff;box-shadow:0 0 0 4px color-mix(in srgb,var(--c) 35%,transparent),0 14px 30px -12px rgba(0,0,0,.5)}
.xpin.xi{gap:6px;padding:4px 10px 4px 4px;font-size:.74rem}.xpin.xi span{display:flex;flex-direction:column;align-items:flex-start;line-height:1.15}
.xpin.xi small{font:600 .68rem/1.2 Inter,sans-serif;color:#4c584d;margin-top:1px}.xpin.xi i{width:22px;height:22px}.xpin.xi svg{width:12px;height:12px}
/* pin shapes: projects round, events a flag with their year, centres a house; taluka bubbles group many pins */
.xpin.xi.k-event i{border-radius:4px 3px 3px 4px;clip-path:polygon(0 0,100% 0,78% 50%,100% 100%,0 100%)}.xpin.xi.k-centre i{border-radius:3px;clip-path:polygon(50% 0,100% 38%,100% 100%,0 100%,0 38%)}
.xpin .yr{order:-1;font:700 .62rem/1 Inter,sans-serif;font-style:normal;padding:3px 6px;margin:0 2px 0 -2px;border-radius:99px;background:#1d2a1f;color:#fff;min-width:0;height:auto}
.xpin.xi.later{opacity:.35}
.xpin.xc{gap:8px;padding:5px 12px 5px 5px;background:rgba(255,252,244,.95)}.xpin.xc i{width:34px;height:34px;font:700 .78rem/1 Inter,sans-serif;color:#fff;box-shadow:0 0 0 4px color-mix(in srgb,var(--c) 30%,transparent)}
.xpin.xc span{display:flex;flex-direction:column;align-items:flex-start;line-height:1.15;font-size:.8rem}.xpin.xc small{font:600 .68rem/1.2 Inter,sans-serif;color:#4c584d}
.xp-key{display:flex;flex-wrap:wrap;gap:4px 14px;margin:-2px 0 10px;font-size:.74rem;color:#5d6a5e}.xp-key span{display:inline-flex;align-items:center;gap:5px}
.xp-list .xp-key i,.xp-key i{width:12px;height:12px;border-radius:0;background:var(--c);box-shadow:none}.xp-key .k1 i{border-radius:50%}.xp-key .k2 i{clip-path:polygon(0 0,100% 0,78% 50%,100% 100%,0 100%)}.xp-key .k3 i{clip-path:polygon(50% 0,100% 38%,100% 100%,0 100%,0 38%)}
.xp-evbar{display:none;align-items:center;gap:10px;margin:10px 0 4px;padding:8px 12px 8px 8px;border-radius:99px;background:rgba(255,255,255,.55);border:1px solid rgba(255,255,255,.85)}.xpanel.evm .xp-evbar{display:flex}
.xe-play{flex:none;width:32px;height:32px;border-radius:50%;border:0;background:var(--c);color:#fff;display:grid;place-items:center;cursor:pointer}.xe-play svg{width:13px;height:13px}
.xe-year{flex:1;min-width:0;accent-color:var(--c)}.xe-out{flex:none;min-width:38px;text-align:right;font:700 .9rem Fraunces,serif;color:color-mix(in srgb,var(--c) 75%,#1d2a1f)}
.xp-list .yh{margin:8px 2px 2px;font:700 .72rem/1 Inter,sans-serif;letter-spacing:.08em;color:#6b766c;list-style:none}
.xd-events{flex:none;display:flex;align-items:center;gap:8px;height:48px;padding:0 14px;border:0;border-radius:18px;background:rgba(255,255,255,.5);font:600 .82rem Inter,sans-serif;color:var(--ink);cursor:pointer;transition:background .25s}
.xd-events[hidden]{display:none}.xd-events:hover{background:#fff}.xd-events svg{width:16px;height:16px}.xd-events[aria-pressed=true]{background:#c98a2b;color:#fff}
.xpin.crowd{gap:0;padding:4px}.xpin.crowd span,.xpin.crowd em{display:none}
.xpin.pop{animation:xpop .6s cubic-bezier(.2,.8,.2,1.35) var(--d,0s) both}@keyframes xpop{from{opacity:0;scale:.3}}
.xpin.off{opacity:0;pointer-events:none}
.xpanel{position:absolute;right:22px;top:22px;z-index:7;width:min(380px,calc(100% - 44px));perspective:1100px;opacity:0;transform:translateX(26px) scale(.97);pointer-events:none;transition:opacity .45s,transform .6s cubic-bezier(.2,.8,.2,1)}
.xpanel.open{opacity:1;transform:none;pointer-events:auto}
.xp-in{position:relative;overflow:hidden auto;max-height:calc(100svh - var(--hh) - 158px);border-radius:30px;padding:20px 24px;transform:rotateX(var(--rx,0deg)) rotateY(var(--ry,0deg));transition:transform .25s ease-out;scrollbar-width:thin}
.xp-in:before{content:"";position:absolute;right:-60px;top:-60px;width:200px;height:200px;border-radius:50%;background:radial-gradient(color-mix(in srgb,var(--c) 40%,transparent),transparent 70%);pointer-events:none}
.xpanel.swap .xp-body>*{animation:xswap .55s cubic-bezier(.2,.8,.2,1) both}.xpanel.swap .xp-body>:nth-child(2){animation-delay:.05s}.xpanel.swap .xp-body>:nth-child(3){animation-delay:.1s}.xpanel.swap .xp-body>:nth-child(4){animation-delay:.15s}.xpanel.swap .xp-body>:nth-child(5){animation-delay:.2s}.xpanel.swap .xp-body>:nth-child(n+6){animation-delay:.25s}
@keyframes xswap{from{opacity:0;transform:translateY(10px)}}
.xp-top{position:relative;display:flex;align-items:center;gap:10px;min-height:32px}
.xp-kick{font-weight:700;font-size:.74rem;letter-spacing:.13em;text-transform:uppercase;color:color-mix(in srgb,var(--c) 70%,#1d2a1f)}
.xp-back{display:none;align-items:center;gap:6px;max-width:62%;border:0;background:rgba(255,255,255,.65);border-radius:99px;padding:7px 13px 7px 9px;font:600 .8rem Inter,sans-serif;color:color-mix(in srgb,var(--c) 70%,#1d2a1f);cursor:pointer}
.xp-back span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.xp-back svg{width:15px;height:15px;flex:none}.xp-back:hover{background:#fff}
.xpanel.item .xp-back,.xpanel.place.from .xp-back{display:inline-flex}.xpanel.item .xp-kick,.xpanel.place.from .xp-kick{display:none}
.xp-count{margin-left:auto;font-size:.78rem;color:var(--muted);font-variant-numeric:tabular-nums;white-space:nowrap}
.xp-x{flex:none;width:32px;height:32px;border-radius:50%;border:0;background:rgba(0,0,0,.07);font-size:1.3rem;line-height:1;cursor:pointer;color:var(--ink)}.xp-x:hover{background:rgba(0,0,0,.13)}
.xp-title{position:relative;font:700 1.6rem/1.15 Fraunces,serif;margin:10px 0 12px;color:var(--ink)}
.xp-where{position:relative;display:flex;gap:8px;align-items:flex-start;margin:-4px 0 12px;font-size:.84rem;line-height:1.4;color:#4c584d}
.xp-where:before{content:"";flex:none;width:9px;height:9px;margin-top:4px;border-radius:50% 50% 50% 0;transform:rotate(-45deg);background:var(--c)}
.xp-2d{display:inline-block;margin:-8px 0 12px 17px;font-size:.78rem;font-weight:600;color:var(--green)}.xp-2d:hover{text-decoration:underline}
.xp-where em{font-style:normal;font-size:.72rem;padding:1px 8px;border-radius:99px;background:rgba(0,0,0,.06);white-space:nowrap}
.xp-bnd{display:flex;align-items:center;gap:8px;margin:-6px 0 12px;font-size:.78rem;color:#5d6a5e}.xp-bnd i{flex:none;width:16px;height:11px;border-radius:3px;border:2px solid var(--c);background:color-mix(in srgb,var(--c) 30%,transparent)}
.xtip{position:absolute;left:0;top:0;z-index:5;pointer-events:none;padding:7px 12px;border-radius:12px;opacity:0;transition:opacity .2s;white-space:nowrap;font:700 .8rem/1.25 Inter,sans-serif;color:var(--ink)}
.xtip.show{opacity:1}.xtip b{display:block}.xtip small{display:block;font-weight:500;font-size:.72rem;color:#5d6a5e}
.xp-stat{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;padding:12px 14px;border-radius:18px;background:rgba(255,255,255,.55);border:1px solid rgba(255,255,255,.85)}
.xp-stat b{font:700 2rem/1 Fraunces,serif;color:color-mix(in srgb,var(--c) 75%,#1d2a1f)}.xp-stat span{flex:1;min-width:140px;font-size:.86rem;color:#4c584d}
.xp-text{font-size:.92rem;line-height:1.55;color:#3d4a3f;margin:14px 0}
.xp-facts{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:16px}.xp-facts div{padding:10px 12px;border-radius:14px;background:rgba(255,255,255,.45);border:1px solid rgba(255,255,255,.75)}
.xp-facts b{display:block;font:700 1.1rem/1.2 Fraunces,serif;color:var(--ink)}.xp-facts span{display:block;font-size:.78rem;line-height:1.35;color:#5d6a5e}
.xp-list{margin:0 0 14px}
.xp-list h3{display:flex;align-items:center;gap:8px;margin:0 0 8px;font:700 .72rem/1 Inter,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#4c584d}
.xp-list h3 b{min-width:20px;height:20px;padding:0 6px;border-radius:99px;background:var(--c);color:#fff;font-size:.7rem;line-height:20px;text-align:center;letter-spacing:0}
.xp-list ul{list-style:none;margin:0;padding:0;display:grid;gap:5px}
.xp-list button{display:flex;align-items:center;gap:10px;width:100%;padding:8px 10px;border:1px solid rgba(255,255,255,.8);border-radius:14px;background:rgba(255,255,255,.45);font:inherit;text-align:left;color:var(--ink);cursor:pointer;transition:background .2s,transform .2s}
.xp-list button:hover{background:#fff;transform:translateX(2px)}
.xp-list i,.xp-type i{flex:none;width:28px;height:28px;border-radius:9px;display:grid;place-items:center;background:var(--c);color:#fff}.xp-list svg,.xp-type svg{width:14px;height:14px}
.xp-list b{display:block;font-size:.86rem;line-height:1.25}.xp-list small{display:block;margin-top:2px;font-size:.75rem;line-height:1.3;color:#5d6a5e}
.xp-list .none{padding:10px 12px;border-radius:14px;background:rgba(255,255,255,.4);font-size:.84rem;color:#5d6a5e}
.xp-type{display:flex;align-items:center;gap:9px;margin-top:8px;font:700 .72rem/1.2 Inter,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:color-mix(in srgb,var(--c) 70%,#1d2a1f)}
.xp-type span{font-weight:600;letter-spacing:.02em;text-transform:none;color:#5d6a5e;font-size:.8rem}
.xp-img{margin:0 0 4px;border-radius:18px;overflow:hidden;aspect-ratio:16/9;background:rgba(255,255,255,.45);border:1px solid rgba(255,255,255,.8)}.xp-img img{display:block;width:100%;height:100%;object-fit:cover}
.xp-month{display:inline-flex;align-items:center;gap:8px;margin:-4px 0 14px;padding:7px 13px;border:1px solid rgba(0,0,0,.1);border-radius:99px;background:rgba(255,255,255,.6);font:600 .8rem Inter,sans-serif;color:var(--ink);cursor:pointer}.xp-month:hover{background:#fff}.xp-month svg{width:15px;height:15px;color:var(--k)}
.xp-act{display:grid;gap:8px}.xp-row{display:flex;gap:8px;align-items:center}
.xp-give{display:flex;align-items:center;justify-content:center;gap:8px;padding:11px 16px;border-radius:99px;background:var(--ochre);color:#231a05;font-weight:700;font-size:.9rem;box-shadow:0 10px 22px -14px rgba(160,100,20,.9);transition:background .2s,transform .2s}
.xp-give:hover{background:#d8992f;transform:translateY(-1px)}.xp-give svg{width:17px;height:17px;flex:none}
.xpanel.place :is(.xp-prev,.xp-next,.xp-count){display:none}
.xp-share{flex:none;width:32px;height:32px;border-radius:50%;border:0;background:rgba(0,0,0,.07);display:grid;place-items:center;color:var(--ink);cursor:pointer}.xp-share:hover,.xp-share[aria-expanded=true]{background:rgba(0,0,0,.13)}.xp-share svg{width:15px;height:15px}
.xp-menu{position:absolute;right:0;top:calc(100% + 6px);z-index:3;min-width:200px;padding:6px;border-radius:16px;background:#fff;box-shadow:0 18px 40px -16px rgba(0,0,0,.45),0 0 0 1px rgba(0,0,0,.06)}.xp-menu[hidden]{display:none}
.xp-menu :is(a,button){display:flex;align-items:center;gap:10px;width:100%;padding:9px 10px;border:0;border-radius:10px;background:none;font:500 .86rem Inter,sans-serif;color:var(--ink);text-align:left;cursor:pointer}
.xp-menu :is(a,button):is(:hover,:focus-visible){background:var(--sand);outline:none}.xp-menu svg{width:16px;height:16px;flex:none;color:var(--green)}
.xp-note{margin:0 0 14px;padding:10px 12px;border-radius:14px;background:rgba(255,255,255,.4);font-size:.84rem;line-height:1.45;color:#4c584d}.xp-note a{font-weight:600}
.xsearch{position:relative;margin-top:12px}.xtitle.mini .xsearch{margin-top:9px}
.xsearch>svg{position:absolute;left:13px;top:50%;width:16px;height:16px;margin-top:-8px;color:#5d6a5e;pointer-events:none}
.xsearch input{width:100%;height:40px;padding:0 12px 0 37px;border:1px solid rgba(29,42,31,.16);border-radius:99px;background:rgba(255,255,255,.8);font:500 .88rem Inter,sans-serif;color:var(--ink);transition:border-color .2s,box-shadow .2s,background .2s}
.xsearch input::placeholder{color:#6b766c}.xsearch input:focus{outline:none;background:#fff;border-color:var(--green);box-shadow:0 0 0 4px rgba(46,91,59,.14)}
.xtitle:has(.xs-list:not([hidden])){z-index:9}
.xs-list{position:absolute;left:-10px;right:-10px;top:calc(100% + 8px);margin:0;padding:6px;list-style:none;border-radius:20px;background:rgba(255,252,244,.98);border:1px solid #fff;box-shadow:0 24px 50px -20px rgba(25,45,30,.6);max-height:min(372px,52svh);overflow:auto;scrollbar-width:thin}
.xs-list[hidden]{display:none}
.xs-list [role=option]{display:flex;align-items:center;gap:10px;padding:7px 9px;border-radius:13px;cursor:pointer}
.xs-list [role=option].on{background:#fff;box-shadow:0 4px 12px -8px rgba(0,0,0,.4)}
.xs-list i{flex:none;width:28px;height:28px;border-radius:9px;display:grid;place-items:center;background:var(--c);color:#fff}.xs-list svg{width:14px;height:14px}
.xs-list b{display:block;font:600 .86rem/1.25 Inter,sans-serif;color:var(--ink)}.xs-list small{display:block;font-size:.74rem;line-height:1.3;color:#5d6a5e}.xs-list small em{font-style:normal;font-weight:700;color:var(--green)}
.xs-list mark{background:none;color:inherit;text-decoration:underline 2px color-mix(in srgb,var(--c) 75%,transparent);text-underline-offset:2px}
.xs-list .xs-h{padding:7px 9px 4px;font:700 .64rem/1 Inter,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#6b766c}
.xs-list .xs-none{padding:10px;font-size:.84rem;line-height:1.45;color:#5d6a5e}
.xtip .w{color:var(--green)}.xtip.show.tap{pointer-events:auto;cursor:pointer;display:flex;align-items:center;gap:12px;padding-right:10px}.xtip.tap:after{content:"›";font-size:1.4rem;line-height:1;color:var(--green)}
.xp-go{flex:1;text-align:center;background:var(--green);color:#fff;font-weight:600;padding:11px 16px;border-radius:99px;font-size:.9rem}.xp-go:hover{background:#244a30}
.xp-prev,.xp-next{border:1px solid rgba(0,0,0,.1);background:rgba(255,255,255,.6);border-radius:99px;padding:10px 14px;font:600 .88rem Inter,sans-serif;cursor:pointer;color:var(--ink)}.xp-prev:hover,.xp-next:hover{background:#fff}
.xdock{position:absolute;left:50%;bottom:18px;transform:translateX(-50%);z-index:7;width:max-content;display:flex;align-items:center;gap:4px;padding:7px;border-radius:26px;max-width:calc(100% - 24px)}
.xd-places{display:flex;gap:2px;min-width:0;overflow-x:auto;scrollbar-width:none}.xd-places::-webkit-scrollbar{display:none}
.xd-places button{position:relative;flex:none;display:flex;flex-direction:column;align-items:center;gap:5px;width:76px;padding:8px 4px 7px;border:0;border-radius:18px;background:transparent;font:600 .7rem/1.15 Inter,sans-serif;color:var(--ink);cursor:pointer;transition:background .25s}
.xd-places button i{width:34px;height:34px;border-radius:12px;display:grid;place-items:center;background:var(--c);color:#fff;box-shadow:0 6px 14px -6px var(--c);transition:transform .3s cubic-bezier(.2,.8,.2,1.4)}.xd-places svg{width:18px;height:18px}
.xd-places em{position:absolute;top:4px;left:calc(50% + 9px);min-width:17px;height:17px;padding:0 4px;border-radius:99px;background:#fff;color:var(--ink);font:700 .62rem/17px Inter,sans-serif;font-style:normal;text-align:center;box-shadow:0 0 0 1.5px var(--c)}
.xd-places button:hover{background:rgba(255,255,255,.55)}.xd-places button:hover i{transform:translateY(-3px) scale(1.06)}.xd-places button.on{background:#fff;box-shadow:0 6px 16px -10px rgba(0,0,0,.4)}
.xd-sep{flex:none;width:1px;align-self:stretch;margin:8px 4px;background:rgba(29,42,31,.15)}
.xd-tour,.xd-reset{flex:none;display:flex;align-items:center;gap:8px;height:48px;padding:0 14px;border:0;border-radius:18px;background:rgba(255,255,255,.5);font:600 .82rem Inter,sans-serif;color:var(--ink);cursor:pointer;transition:background .25s}
.xd-tour:hover,.xd-reset:hover{background:#fff}.xd-tour svg,.xd-reset svg{width:16px;height:16px}
.xd-tour[aria-pressed=true]{background:var(--green);color:#fff}
.xmonths{position:absolute;left:22px;bottom:104px;z-index:6;width:120px;padding:8px;border-radius:22px;transition:opacity .35s}
.xm-head{display:grid;grid-template-columns:1fr auto;align-items:center;column-gap:2px;padding:0 0 6px}.xmonths.closed .xm-head{padding:0 0 3px}
.xm-toggle{min-width:0;display:flex;align-items:center;justify-content:space-between;gap:4px;padding:7px 5px 7px 8px;border:0;border-radius:13px;background:none;text-align:left;color:inherit;cursor:pointer;transition:background .2s}
.xm-toggle:hover{background:rgba(255,255,255,.55)}.xm-toggle:focus-visible{outline:2px solid var(--green);outline-offset:-2px}
.xm-toggle svg{flex:none;width:15px;height:15px;color:#4c584d;transition:transform .35s cubic-bezier(.2,.8,.2,1)}.xmonths.closed .xm-toggle svg{transform:rotate(180deg)}
.xm-wrap{display:grid;grid-template-rows:1fr;transition:grid-template-rows .4s cubic-bezier(.2,.8,.2,1)}.xmonths.closed .xm-wrap{grid-template-rows:0fr}
.xm-wrap>.xm-list{min-height:0;overflow:hidden}
.xmonths:not(.closed) .xm-cur,.xmonths:not(.closed) .xm-dot{display:none}
.xm-lab{font:700 .6rem/1 Inter,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#6b766c}
.xm-season{grid-column:1/-1;margin-top:1px;padding:0 8px;font:700 .82rem/1.15 Inter,sans-serif;color:color-mix(in srgb,var(--k) 72%,#1d2a1f);transition:color .4s}
.xm-play{flex:none;width:30px;height:30px;border-radius:50%;border:0;background:rgba(255,255,255,.7);display:grid;place-items:center;color:var(--ink);cursor:pointer}.xm-play:hover{background:#fff}.xm-play svg{width:13px;height:13px}
.xm-play[aria-pressed=true]{background:var(--green);color:#fff}
.xm-list{position:relative;display:flex;flex-direction:column}
.xm-glide{position:absolute;left:0;right:0;top:0;height:calc(100% / 12);border-radius:12px;background:#fff;box-shadow:0 4px 12px -6px rgba(0,0,0,.35);transform:translateY(calc(var(--i) * 100%));transition:transform .45s cubic-bezier(.2,.8,.2,1.15)}
.xm-list button{position:relative;display:flex;align-items:center;gap:9px;height:29px;padding:0 10px;border:0;border-radius:12px;background:none;font:600 .8rem Inter,sans-serif;color:#4c584d;cursor:pointer;transition:color .25s}
.xm-list button:before{content:"";flex:none;width:4px;height:13px;border-radius:2px;background:var(--k);opacity:.5;transition:height .3s,opacity .3s}
.xm-list button:hover{color:var(--ink)}.xm-list button[aria-checked=true]{color:var(--ink)}.xm-list button[aria-checked=true]:before{opacity:1;height:17px}
.xm-list button:focus-visible{outline:2px solid var(--green);outline-offset:-2px}
.xtoast{position:absolute;left:50%;top:22px;z-index:8;transform:translate(-50%,-14px);opacity:0;padding:10px 18px;border-radius:22px;font-weight:600;font-size:.88rem;line-height:1.4;color:var(--ink);pointer-events:none;transition:opacity .4s,transform .5s cubic-bezier(.2,.8,.2,1);max-width:min(560px,calc(100% - 40px));text-align:center}
.xtoast.show{opacity:1;transform:translate(-50%,0)}.xtoast b{color:color-mix(in srgb,var(--k,#2e5b3b) 75%,#1d2a1f)}
.xload{position:absolute;inset:0;z-index:9;display:grid;place-content:center;justify-items:center;gap:14px;background:linear-gradient(#b9d6ea,#cfe3ea 70%);color:var(--green);font-weight:600;transition:opacity .9s,visibility 0s .9s}
.x3d.ready .xload{opacity:0;visibility:hidden}.xl-ring{width:44px;height:44px;border-radius:50%;border:3px solid rgba(46,91,59,.2);border-top-color:var(--green);animation:spin 1s linear infinite}
.xfall{display:none}
.x3d.nogl{height:auto;min-height:0;background:var(--sand2)}.x3d.nogl>:not(.xfall){display:none!important}
.x3d.nogl .xfall{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:16px;max-width:1180px;margin:0 auto;padding:44px 20px 64px}
.xf-head{grid-column:1/-1}.xf-head h1{font:700 2.2rem/1.1 Fraunces,serif;margin:.2em 0}.xf-head p{color:var(--muted)}
.xf-card{display:block;background:var(--card);border:1px solid var(--line);border-top:5px solid var(--c);border-radius:18px;padding:18px 20px;color:var(--ink)}
.xf-card h3{font:700 1.2rem/1.2 Fraunces,serif;margin:.3em 0}.xf-card p{font-size:.92rem;color:var(--muted);margin:.4em 0}.xf-card b{color:var(--green)}
.xf-where{font-size:.82rem!important;color:var(--ochre)!important}
.xf-items{margin:.6em 0 .8em;padding-left:1.1em;font-size:.86rem;color:var(--muted)}.xf-items li{margin:.25em 0}.xf-items b{color:var(--ink)}
@media(max-height:800px) and (min-width:761px){.xmonths{bottom:96px}.xm-list button{height:25px;font-size:.76rem}.xtitle:not(.mini) .xlegend{display:none}}
@media(max-width:760px){
.xtitle{left:12px;top:12px;right:12px;max-width:none;padding:12px 16px;border-radius:20px}.xlegend{display:none}.xcred{font-size:.6rem}.xlab.region,.xlab.water{font-size:.66rem}.xtitle h1{font-size:1.3rem;margin:.1em 0 0}.xtitle p{display:none}
.xpanel{left:12px;right:12px;top:auto;bottom:100px;width:auto;transform:translateY(24px)}.xpanel.open{transform:none}
.xp-in{padding:16px 18px;border-radius:24px;max-height:calc((100svh - var(--hh)) * .48)}.xpanel:not(.item) :is(.xp-stat,.xp-text,.xp-facts){display:none}.xp-img{aspect-ratio:2/1}.xtitle{transition:opacity .35s}.x3d.pan .xtitle{opacity:0;pointer-events:none}
.xp-title{font-size:1.3rem;margin:6px 0 8px}.xp-stat b{font-size:1.5rem}.xp-text{font-size:.86rem;margin:10px 0}.xp-facts{margin-bottom:12px}
.xpin span,.xpin em,.xpin.xi span{display:none}.xpin,.xpin.xi{gap:0;padding:4px}.xpin.on span{display:inline}.xpin.xi.on span{display:flex}.xpin.xi .yr{display:block;margin:0 3px 0 1px}.xpin.xc span{display:none}.xpin.on{gap:6px;padding-right:10px}
.xdock{left:10px;right:10px;bottom:10px;transform:none;max-width:none;width:auto}.xd-places{flex:1}
.xd-places button{width:62px;font-size:.64rem}.xd-places em{left:calc(50% + 7px)}.xd-tour span,.xd-events span{display:none}.xd-events{padding:0 10px}.xd-tour,.xd-reset{padding:0 10px}
.xmonths{left:auto;right:8px;bottom:auto;top:50%;transform:translateY(-42%);width:auto;padding:5px;border-radius:18px}
.xm-head{display:flex;flex-direction:column;align-items:center;gap:3px;padding:0 0 4px}.xm-toggle{justify-content:center;padding:5px}.xm-season{order:1;padding:0}.xm-play{order:2}.xm-lab,.xm-season .xm-s,.xm-season .xm-dot{display:none}
.xmonths:not(.closed) .xm-cur{display:inline}.xm-season{margin:0;font-size:.68rem}.xm-play{width:28px;height:28px}
.xm-list button{height:25px;gap:5px;padding:0 8px 0 6px;font-size:.68rem}.xm-list button:before{width:3px;height:10px}.xm-list button[aria-checked=true]:before{height:13px}
.x3d.pan .xmonths{opacity:0;pointer-events:none}
.xtoast{top:auto;bottom:100px}
}
@media(prefers-reduced-motion:reduce){.xpanel,.xp-in,.xtoast,.xm-glide,.xm-wrap,.xm-toggle svg{transition:none}.xl-ring{animation:none}.xpin.pop{animation:none}}
"""


def _when_key(it):
    """yr: the year an item's date starts in (0 if undated); dk: YYYYMMDD for sorting events; tanks: Jal Mandir tanks in the row."""
    import re
    MON = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
    m = re.search(r"(?:(\d{1,2})\s+)?(?:([A-Za-z]{3,})\s+)?((?:19|20)\d\d)", it["when"])
    yr = dk = 0
    if m:
        d, mon, y = m.groups()
        mi = MON.index(mon[:3].lower()) + 1 if mon and mon[:3].lower() in MON else 0
        yr, dk = int(y), int(y) * 10000 + mi * 100 + (int(d) if d and mi else 0)
    return dict(yr=yr, dk=dk, tanks=it.get("tanks", 0))


def _pin_place(it):
    """The second line of a map pin: the village (as the sheet spells it), or "X taluka" for taluka-wide work."""
    import re
    p = it["place"]
    if (it["area"] and "t" in it["area"]) or re.match(r"(Villages|Milk centres) of", p):
        return it["taluka"] + " taluka" if it["taluka"] else p
    if len(p) > 18:
        p = re.sub(r"\s*\(.*?\)", "", p).strip()
    return p.split(",")[0] if len(p) > 24 else p


def explore_body():
    n = {d["id"]: sum(d["id"] in it["program"] for it in X3D_ITEMS) for d in X3D}
    places = "".join('<button type="button" style="--c:%s" aria-current="false" aria-label="%s – %d on the map"><i>%s</i><span>%s</span><em aria-hidden="true">%d</em></button>'
                     % (d["color"], E(d["kick"]), n[d["id"]], X3D_SVG(d["icon"]), E(d["short"]), n[d["id"]]) for d in X3D)
    data = dict(programs=[dict(d, svg=X3D_SVG(d["icon"]), n=n[d["id"]]) for d in X3D],
                items=[dict({k: it[k] for k in X3D_ITEM_KEYS}, vil=_pin_place(it), **_when_key(it)) for it in X3D_ITEMS],
                icons={k: X3D_SVG(k) for k in ("village", "taluka", "chat", "link", "mail", "more")},
                types={k: dict(label=v, svg=X3D_SVG("t-" + k)) for k, v in X3D_TYPES.items()},
                months=[dict(name=m, abbr=a, season=s, color=X3D_SEASON[s], text=t) for m, a, s, t in X3D_MONTHS])
    data = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    def fitems(pid):
        its = [it for it in X3D_ITEMS if pid in it["program"]]
        return '<ul class="xf-items">%s</ul>' % "".join('<li><b>%s</b> – %s%s</li>' % (E(it["title"]), E(it["place"]), (", " + E(it["taluka"]) + " taluka") if it.get("taluka") and it["taluka"] not in it["place"] else "") for it in its) if its else ""
    fall = "".join('<div class="xf-card" style="--c:%s"><div class="kick">%s</div><h3>%s</h3><p class="xf-where">%s</p><p><b>%s</b> %s</p><p>%s</p>%s<a class="more" href="%s">%s →</a></div>'
                   % (d["color"], E(d["kick"]), E(d["title"]), E(d["where"]), E(d["stat"][0]), E(d["stat"][1]), E(d["text"]), fitems(d["id"]), d["link"], E(d["link_label"])) for d in X3D)
    months = "".join('<button type="button" role="radio" aria-checked="false" tabindex="-1" style="--k:%s" aria-label="%s, %s"><span aria-hidden="true">%s</span></button>'
                     % (X3D_SEASON[s], m, s.lower(), a) for m, a, s, t in X3D_MONTHS)
    reset = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12a8 8 0 1 0 2.5-5.8M4 4v5h5"/></svg>'
    play = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z" fill="currentColor"/></svg>'
    back = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 6l-6 6 6 6"/></svg>'
    return ('<div class="x3d" id="x3d">'
            '<div class="xlabels" aria-hidden="true"></div><div class="xpins" aria-hidden="true"></div>'
            '<div class="xtitle xg"><div class="kick">Explore in 3D</div><h1>Kutch, up close</h1><p>The real shape of Kutch, from satellite data. Drag to look around and scroll or pinch to zoom. Pick a program to see its projects and events on the map, and a month to see the season.</p><a class="x2d" href="map2d.html">Flat 2D map with exact pins →</a>'
            '<div class="xsearch" role="search">' + X3D_SVG("search") + '<input id="xs-in" type="search" placeholder="Find your village" autocomplete="off" spellcheck="false" enterkeyhint="search" '
            'role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="xs-list" aria-label="Find a village, taluka or project">'
            '<ul class="xs-list" id="xs-list" role="listbox" aria-label="Places and projects" hidden></ul></div>'
            '<div class="xlegend"><span style="--s:#efece4"><i></i>Salt Rann</span><span style="--s:#cfae74"><i></i>Farmland</span><span style="--s:#a99a5e"><i></i>Scrub</span><span style="--s:#8fc2d6"><i></i>Wetland</span><span style="--s:#cbbfae"><i></i>Towns</span><span class="bd"><i></i>District boundary</span><span class="tb"><i></i>Taluka</span><span class="vb"><i></i>Village (zoom in)</span></div>'
            '<div class="xcred">Terrain: NASA SRTM (AWS Terrain Tiles) · Land cover: ESA WorldCover 2021, CC BY 4.0 · District, taluka boundaries, village and pond positions © OpenStreetMap contributors · Ponds seen from space: EC JRC/Google Global Surface Water · Village boundaries: Census of India 2001 via DataMeet (ODbL) · Heights ×32</div></div>'
            '<div class="xtoast xg" role="status"></div><div class="xtip xg" aria-hidden="true"></div>'
            '<aside class="xpanel" aria-hidden="true" aria-label="Details"><div class="xp-in xg">'
            '<div class="xp-top"><button class="xp-back" type="button">' + back + '<span></span></button><span class="xp-kick"></span><span class="xp-count"></span>'
            '<button class="xp-share" type="button" aria-label="Share" aria-haspopup="menu" aria-expanded="false" title="Share">' + X3D_SVG("share") + '</button>'
            '<button class="xp-x" type="button" aria-label="Close">×</button><div class="xp-menu" role="menu" hidden></div></div>'
            '<div class="xp-evbar"><button class="xe-play" type="button" aria-pressed="false" aria-label="Play the events in order" title="Play">' + play + '</button>'
            '<input class="xe-year" type="range" min="1989" max="2026" step="1" value="1989" aria-label="Year"><output class="xe-out">1989</output></div>'
            '<div class="xp-body"></div>'
            '<div class="xp-act"><a class="xp-give" href="support.html">' + X3D_SVG("heart") + '<span>Support this project</span></a>'
            '<div class="xp-row"><a class="xp-go" href="#"></a><button class="xp-prev" type="button" aria-label="Previous">←</button><button class="xp-next" type="button">Next →</button></div></div>'
            '</div></aside>'
            '<div class="xmonths xg"><div class="xm-head"><button class="xm-toggle" type="button" aria-expanded="true" aria-controls="xm-list" title="Show or hide the months">'
            '<span class="xm-lab">Month</span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 15l6-6 6 6"/></svg></button>'
            '<button class="xm-play" type="button" aria-pressed="false" aria-label="Play the year, month by month" title="Play the year">' + play + '</button><b class="xm-season"></b></div><div class="xm-wrap">'
            '<div class="xm-list" id="xm-list" role="radiogroup" aria-label="Month shown on the map" style="--i:0"><span class="xm-glide"></span>' + months + '</div></div></div>'
            '<div class="xdock xg" role="toolbar" aria-label="Programs and view controls"><div class="xd-places">' + places + '</div><span class="xd-sep"></span>'
            '<button class="xd-events" type="button" aria-pressed="false" title="All events, in date order"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V4M5 4h11l-2 4 2 4H5"/></svg><span>Events</span></button>'
            '<button class="xd-tour" type="button" aria-pressed="false">' + play + '<span>Tour</span></button>'
            '<button class="xd-reset" type="button" aria-label="Show all programs" title="Show all programs">' + reset + '</button></div>'
            '<div class="xload"><div class="xl-ring"></div><span>Building Kutch…</span></div>'
            '<div class="xfall"><div class="xf-head"><div class="kick">Explore</div><h1>Kutch, up close</h1><p>The 3D view needs WebGL 2, which this browser does not offer, so here are the same programs, projects and events as cards. The <a href="map2d.html">2D map</a> shows them all on a map.</p></div>' + fall + '</div>'
            '</div>'
            '<script type="application/json" id="x3d-data">' + data + '</script>'
            '<script type="importmap">{"imports":{"three":"./vendor/three/three.module.js","three/addons/":"./vendor/three/addons/"}}</script>'
            '<script type="module" src="js/explore.js"></script>'
            "<script>setTimeout(function(){var s=document.getElementById('x3d');if(!s.classList.contains('ready'))s.classList.add('nogl')},15000)</script>"
            '<noscript><style>.x3d>:not(.xfall){display:none!important}.x3d{height:auto}.xfall{display:grid!important;gap:16px;padding:40px 20px}</style></noscript>'
            '<style>' + X3D_CSS + '</style>')


X3D_TEASER = ('<section class="xteaser"><div class="wrap"><div class="xt-head reveal"><div class="kick">New · Two maps of our work</div><h2>Step into Kutch</h2>'
              '<p>Two ways to see where the Trust works: fly over the land in 3D, or zoom a flat map right down to the spot.</p></div><div class="xt-grid">'
              '<article class="xt-card reveal"><a class="xt-img xt-3d" href="explore.html"><span class="xt-badge">3D</span><img src="img/explore-poster.jpg" alt="3D view of Kutch built from real terrain data, with program pins" loading="lazy"></a>'
              '<div class="xt-body"><div class="kick">3D map</div><h3>Fly over Kutch</h3>'
              '<p>The real shape of Kutch, built from satellite terrain – the white salt Rann, Banni grassland and the Gulf coast. '
              'Pick a program, find your village, and step through the year as the Rann floods and the tanks fill.</p>'
              '<div class="xt-tags"><span>Real terrain</span><span>%d programs · %d places</span><span>Month by month</span></div>'
              '<p class="xt-btns"><a class="btn" href="explore.html">Explore in 3D →</a></p></div></article>'
              '<article class="xt-card reveal"><a class="xt-img xt-2d" href="map2d.html"><span class="xt-badge">2D</span><img src="img/map2d-poster.jpg" alt="Satellite photo of Kutch with the Trust\'s project pins grouped by area" loading="lazy"></a>'
              '<div class="xt-body"><div class="kick">2D map</div><h3>Find the exact spot</h3>'
              '<p>A satellite photo and street map, like the one on your phone. Every project, event and centre is pinned where it happens – '
              'search for a village, open a pin for the details, and get directions to it.</p>'
              '<div class="xt-tags"><span>Satellite &amp; street map</span><span>Search a village</span><span>Directions</span></div>'
              '<p class="xt-btns"><a class="btn" href="map2d.html">Open the 2D map →</a></p></div></article>'
              '</div></div></section>') % (len(X3D), len(X3D_ITEMS))


# ---- Kutch map (2D): new/map2d.html + new/js/map2d.js, Leaflet 1.9.4 and markercluster 1.5.3 vendored in new/vendor/leaflet ----
# The same programs and places as the 3D map, as pins on a street map or satellite photo. map2d.html#pin is pin mode for the
# Trust's team: drag a pin to its exact spot or add a new place, then copy the numbers into the sheet or download them as a CSV
# (data-src/apply_pin_changes.py puts that CSV into data-src/projects.csv).
M2D_ICON = {
    "dir": '<path d="M12 2 2 12l10 10 10-10z"/><path d="M8 13v-1.5a2 2 0 0 1 2-2h5M13 7l2.5 2.5L13 12"/>',
    "cube": '<path d="M12 2 3 7v10l9 5 9-5V7z"/><path d="m3 7 9 5 9-5M12 12v10"/>',
    "copy": '<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/>',
    "gps": '<circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/><circle cx="12" cy="12" r="8"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "home": '<path d="M3 11 12 4l9 7M5 10v10h14V10"/>',
    "down": '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
    "pin": '<path d="M12 21s-7-6.2-7-12a7 7 0 0 1 14 0c0 5.8-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/>',
    "cal": '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M8 3v4M16 3v4M4 10h16"/>',
    "undo": '<path d="M9 14 4 9l5-5"/><path d="M4 9h11a5 5 0 0 1 0 10h-3"/>',
    "edit": '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="m13 7 4 4"/>',
    "back": '<path d="M15 6l-6 6 6 6"/>',
}
M2D_SVG = lambda k: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>' % M2D_ICON[k]

M2D_CSS = """
.m2d{--hh:67px;position:relative;z-index:0;isolation:isolate;display:grid;grid-template-columns:390px minmax(0,1fr);grid-template-areas:"side map";height:calc(100svh - var(--hh));min-height:480px;background:var(--sand)}
.m2-side{grid-area:side;position:relative;z-index:2;display:flex;flex-direction:column;min-height:0;background:var(--card);border-right:1px solid var(--line);box-shadow:8px 0 26px -20px rgba(25,45,30,.5)}
.m2-head{padding:16px 20px 12px;border-bottom:1px solid var(--line)}
.m2-head .kick{margin:0}.m2-head h1{font:700 1.6rem/1.1 Fraunces,serif;margin:.12em 0 .3em}.m2-head p{margin:0 0 12px;font-size:.85rem;line-height:1.45;color:var(--muted)}
.m2-search{position:relative;display:flex;align-items:center}.m2-search svg{position:absolute;left:13px;width:17px;height:17px;color:var(--muted);pointer-events:none}
.m2-search input{width:100%;font:500 .92rem/1.2 Inter,sans-serif;color:var(--ink);padding:11px 36px 11px 39px;border-radius:99px;border:1px solid var(--line);background:#fff;box-shadow:0 1px 2px rgba(0,0,0,.05)}
.m2-search input:focus{outline:2px solid var(--green2);outline-offset:0;border-color:transparent}.m2-search input::-webkit-search-cancel-button{display:none}
.m2-qx{position:absolute;right:6px;width:28px;height:28px;border:0;border-radius:50%;background:none;color:var(--muted);font-size:1.2rem;line-height:1;cursor:pointer}.m2-qx:hover{background:var(--sand)}
.m2-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.m2-chip{display:inline-flex;align-items:center;gap:6px;padding:4px 10px 4px 4px;border-radius:99px;border:1px solid var(--line);background:#fff;font:500 .78rem/1 Inter,sans-serif;color:var(--ink);cursor:pointer;white-space:nowrap;transition:background .15s,border-color .15s}
.m2-chip i{flex:none;display:grid;place-items:center;width:22px;height:22px;border-radius:50%;background:var(--c);color:#fff}.m2-chip i svg{width:13px;height:13px}
.m2-chip em{font-style:normal;font-size:.7rem;color:var(--muted)}.m2-chip:hover{border-color:var(--c)}
.m2-chip[aria-pressed=true]{background:var(--c);border-color:var(--c);color:#fff}.m2-chip[aria-pressed=true] i{background:#fff;color:var(--c)}.m2-chip[aria-pressed=true] em{color:rgba(255,255,255,.85)}
.m2-chip:focus-visible,.m2-ty button:focus-visible,.m2-list button:focus-visible,.m2-c button:focus-visible,.m2-c a:focus-visible{outline:2px solid var(--ochre);outline-offset:2px}
.m2-ty{display:flex;gap:6px;margin-top:8px}.m2-ty button{display:inline-flex;align-items:center;gap:6px;padding:5px 10px;border-radius:9px;border:1px solid var(--line);background:none;font:500 .76rem/1 Inter,sans-serif;color:var(--muted);cursor:pointer}
.m2-ty button[aria-pressed=true]{background:var(--sand2);color:var(--ink);border-color:#d7c9a6}.m2-ty i{display:inline-block;width:12px;height:12px;border-radius:50% 50% 50% 0;transform:rotate(-45deg);background:var(--green2);border:2px solid var(--green2)}
.m2-ty em{font-style:normal;font-size:.7rem;opacity:.75}.m2-ty .m2-t-event i{background:#fff}.m2-ty .m2-t-centre i{border-radius:3px 3px 3px 0}.m2-ty button[aria-pressed=false] i{opacity:.35}
.m2d.m2-open .m2-head :is(p,.m2-chips,.m2-ty){display:none}.m2d.m2-open .m2-head h1{font-size:1.3rem;margin-bottom:.4em}
.m2-body{flex:1;min-height:0;overflow:auto;overscroll-behavior:contain;scrollbar-width:thin}
.m2-count{display:flex;justify-content:space-between;gap:10px;padding:10px 20px 4px;font-size:.78rem;color:var(--muted)}.m2-count button{border:0;background:none;padding:0;font:600 .78rem/1 Inter,sans-serif;color:var(--green2);cursor:pointer}
.m2-list h3{margin:12px 20px 4px;font:600 .72rem/1 Inter,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--ochre)}
.m2-list ul{list-style:none;margin:0;padding:0 8px 8px}.m2-list li{margin:0}
.m2-list button{display:flex;gap:12px;align-items:flex-start;width:100%;text-align:left;padding:9px 12px;border:0;border-radius:12px;background:none;font:inherit;color:inherit;cursor:pointer}
.m2-list button:hover{background:var(--sand)}.m2-list button[aria-current=true]{background:var(--sand2)}
.m2-ri{flex:none;display:grid;place-items:center;width:30px;height:30px;margin-top:1px;border-radius:50%;background:var(--c);color:#fff}.m2-ri svg{width:16px;height:16px}
.m2-ri.m2-t-event{background:#fff;color:var(--c);box-shadow:inset 0 0 0 2.5px var(--c)}.m2-ri.m2-t-centre{border-radius:9px}.m2-ri.vil{background:var(--sand2);color:var(--green)}
.m2-list span{min-width:0;flex:1}.m2-list b{display:block;font-size:.9rem;font-weight:600;line-height:1.3}.m2-list small{display:block;margin-top:2px;font-size:.76rem;line-height:1.35;color:var(--muted)}
.m2-list mark{background:none;color:inherit;text-decoration:underline 2px #e9c27a;text-underline-offset:2px}
.m2-tag{flex:none;align-self:center;padding:3px 7px;border-radius:99px;background:#fbe7c4;color:#7a4b06;font:600 .66rem/1 Inter,sans-serif;text-transform:uppercase;letter-spacing:.06em}.m2-tag.new{background:#d9ecd9;color:#24502f}.m2-tag.bad{background:#f6d4cb;color:#8a2c14}
.m2-empty{padding:20px;color:var(--muted);font-size:.88rem}.m2-empty button{border:0;background:none;padding:0;font:inherit;font-weight:600;color:var(--green);text-decoration:underline;cursor:pointer}
.m2-foot{display:flex;flex-wrap:wrap;align-items:center;gap:6px 16px;padding:10px 20px;border-top:1px solid var(--line);font-size:.8rem}
.m2-foot a,.m2-foot button{display:inline-flex;align-items:center;gap:6px;border:0;background:none;padding:0;font:600 .8rem/1.2 Inter,sans-serif;color:var(--green);cursor:pointer}.m2-foot svg{width:15px;height:15px}
.m2-foot [hidden]{display:none}.m2-foot .m2-pinon{margin-left:auto;color:var(--muted);font-weight:500}
/* the details card */
.m2-c{padding:0 0 20px}.m2-ctop{position:sticky;top:0;z-index:2;display:flex;align-items:center;gap:8px;padding:10px 12px;background:rgba(255,253,248,.94);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}
.m2-ctop button{display:inline-flex;align-items:center;gap:4px;border:0;background:none;padding:6px 10px 6px 4px;border-radius:99px;font:600 .82rem/1 Inter,sans-serif;color:var(--green);cursor:pointer}.m2-ctop button:hover{background:var(--sand)}.m2-ctop svg{width:18px;height:18px}
.m2-ctop .m2-x{margin-left:auto;padding:6px 10px;font-size:1.3rem;color:var(--muted)}
.m2-cimg{margin:0 0 4px;aspect-ratio:16/9;background:var(--sand2);overflow:hidden}.m2-cimg img{width:100%;height:100%;object-fit:cover;display:block}
.m2-cin{padding:6px 20px 0}
.m2-ck{display:flex;align-items:center;gap:7px;margin:8px 0 2px;font:600 .74rem/1.2 Inter,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:var(--c)}.m2-ck i{display:grid;place-items:center;width:20px;height:20px;border-radius:50%;background:var(--c);color:#fff}.m2-ck svg{width:12px;height:12px}
.m2-c h2{font:700 1.35rem/1.2 Fraunces,serif;margin:.2em 0 .45em}
.m2-line{display:flex;align-items:flex-start;gap:8px;margin:0 0 6px;font-size:.86rem;line-height:1.4;color:var(--ink)}.m2-line svg{flex:none;width:16px;height:16px;margin-top:1px;color:var(--muted)}
.m2-line em{margin-left:6px;padding:2px 7px;border-radius:99px;background:#fbe7c4;color:#7a4b06;font:600 .68rem/1.3 Inter,sans-serif;font-style:normal;white-space:nowrap}
.m2-ct{margin:12px 0 14px;font-size:.9rem;line-height:1.55;color:#3d4a3e}
.m2-acts{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:14px 0}
.m2-acts a,.m2-acts button{display:flex;flex-direction:column;align-items:center;gap:6px;padding:10px 4px 8px;border:1px solid var(--line);border-radius:14px;background:#fff;font:600 .76rem/1.1 Inter,sans-serif;color:var(--green);cursor:pointer;text-align:center}
.m2-acts a:hover,.m2-acts button:hover{background:var(--sand);border-color:#d7c9a6}.m2-acts svg{width:20px;height:20px}
.m2-more{display:inline-block;margin:2px 0 10px;font-weight:600;font-size:.9rem;color:var(--green)}
.m2-give{display:flex;align-items:center;justify-content:center;gap:8px;margin:6px 0 12px;padding:11px;border-radius:99px;background:var(--ochre);color:#231a05;font-weight:600;font-size:.9rem}.m2-give svg{width:17px;height:17px}.m2-give:hover{background:#dc9a37}
.m2-ll{display:flex;align-items:center;gap:8px;margin:8px 0 0;padding-top:12px;border-top:1px dashed var(--line);font:500 .78rem/1.3 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--muted)}
.m2-ll button{margin-left:auto;display:inline-flex;align-items:center;gap:5px;border:0;background:none;font:600 .76rem/1 Inter,sans-serif;color:var(--green);cursor:pointer;padding:4px}.m2-ll svg{width:14px;height:14px}
.m2-vlist{margin:8px 0 0;padding:0;list-style:none}.m2-vlist button{padding:8px 0}
/* pin mode: card tools and the form */
.m2-pt{margin:14px 0;padding:14px;border-radius:16px;background:var(--sand);border:1px solid var(--line)}
.m2-pt h3{margin:0 0 8px;font:600 .74rem/1 Inter,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--ochre)}
.m2-pt p{margin:0 0 8px;font-size:.82rem;line-height:1.45;color:var(--muted)}.m2-pt p b{color:var(--ink)}
.m2-pt label,.m2-f label{display:block;margin:10px 0 4px;font:600 .76rem/1.2 Inter,sans-serif;color:var(--ink)}
.m2-pt input,.m2-f input,.m2-f select,.m2-f textarea{width:100%;box-sizing:border-box;font:500 .88rem/1.3 Inter,sans-serif;color:var(--ink);padding:9px 11px;border-radius:10px;border:1px solid #d7c9a6;background:#fff}
.m2-pt input{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.86rem}.m2-pt input:focus,.m2-f :is(input,select,textarea):focus{outline:2px solid var(--green2);outline-offset:0;border-color:transparent}
.m2-pt input.bad{border-color:var(--clay);background:#fff4f1}
.m2-btns{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.m2-btns button,.m2-btns a{display:inline-flex;align-items:center;gap:6px;padding:8px 12px;border-radius:99px;border:1px solid #d7c9a6;background:#fff;font:600 .78rem/1 Inter,sans-serif;color:var(--green);cursor:pointer}.m2-btns svg{width:15px;height:15px}
.m2-btns .pri{background:var(--green);border-color:var(--green);color:#fff}.m2-btns .pri:hover{background:var(--green2)}.m2-btns .del{color:var(--clay)}
.m2-btns button:hover,.m2-btns a:hover{border-color:var(--green2)}
.m2-f{padding:0 20px}.m2-f textarea{min-height:84px;resize:vertical}.m2-f .row{display:grid;grid-template-columns:1fr 1fr;gap:10px}.m2-f .m2-req:after{content:" *";color:var(--clay)}
.m2-f .m2-chips{margin-top:2px}.m2-f small{display:block;margin-top:4px;font-size:.74rem;color:var(--muted)}
.m2-help{margin:10px 20px 0;padding:12px 14px;border-radius:14px;background:#eef4ec;font-size:.8rem;line-height:1.5;color:#2f4a35}.m2-help b{color:var(--green)}.m2-help ol{margin:4px 0 0;padding-left:18px}
/* the map */
.m2-mapw{grid-area:map;position:relative;min-width:0;min-height:0}
.m2-map{position:absolute;inset:0;background:#e8e3d6;font:inherit}
.m2-map:focus-visible{outline:3px solid var(--ochre);outline-offset:-3px}
.m2d .leaflet-control-attribution{font-size:10px;line-height:1.5;background:rgba(255,255,255,.75)}
.m2d .leaflet-bar a{width:34px;height:34px;line-height:34px;color:var(--ink)}
.m2d .leaflet-touch .leaflet-bar a{width:38px;height:38px;line-height:38px}
.m2-ov{position:absolute;z-index:900}
.m2-base{left:12px;bottom:22px;display:block;width:76px;height:76px;padding:0;border:2px solid #fff;border-radius:12px;overflow:hidden;background:#ddd center/cover;box-shadow:0 2px 10px rgba(0,0,0,.35);cursor:pointer}
.m2-base b{position:absolute;left:0;right:0;bottom:0;padding:16px 4px 5px;background:linear-gradient(transparent,rgba(0,0,0,.65));color:#fff;font:600 .72rem/1 Inter,sans-serif;text-align:center}
.m2-base:hover{box-shadow:0 0 0 3px var(--ochre),0 2px 10px rgba(0,0,0,.35)}.m2-base:focus-visible{outline:3px solid var(--ochre);outline-offset:2px}
.m2-tools{top:12px;right:12px;display:flex;flex-direction:column;gap:8px}
.m2-tools button{display:grid;place-items:center;width:38px;height:38px;border:0;border-radius:10px;background:#fff;color:var(--ink);box-shadow:0 1px 5px rgba(0,0,0,.3);cursor:pointer}.m2-tools button:hover{background:var(--sand)}.m2-tools svg{width:19px;height:19px}
.m2-toast{left:50%;bottom:28px;max-width:min(440px,calc(100% - 40px));padding:10px 16px;border-radius:12px;background:#1d2a1f;color:#fff;font-size:.86rem;line-height:1.4;box-shadow:0 8px 24px rgba(0,0,0,.3);transform:translate(-50%,12px);opacity:0;pointer-events:none;transition:opacity .25s,transform .25s}
.m2-toast.on{opacity:1;transform:translate(-50%,0)}
.m2-pinbar{top:12px;left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:10px;max-width:calc(100% - 120px);padding:8px 8px 8px 16px;border-radius:99px;background:#1d2a1f;color:#fff;box-shadow:0 8px 24px rgba(0,0,0,.35);font-size:.84rem}
.m2-pinbar[hidden]{display:none}.m2-pinbar>span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.m2-pinbar b{color:#f0c46f}
.m2-pinbar button{flex:none;display:inline-flex;align-items:center;gap:6px;padding:8px 13px;border:0;border-radius:99px;background:rgba(255,255,255,.12);color:#fff;font:600 .8rem/1 Inter,sans-serif;cursor:pointer;white-space:nowrap}
.m2-pinbar button:hover{background:rgba(255,255,255,.22)}.m2-pinbar svg{width:15px;height:15px}.m2-pinbar .add{background:var(--ochre);color:#231a05}.m2-pinbar .add:hover{background:#dc9a37}
.m2-pinbar .add[aria-pressed=true]{background:#fff;color:var(--ink)}
.m2-pinbar em{font-style:normal;display:inline-grid;place-items:center;min-width:18px;height:18px;padding:0 5px;border-radius:99px;background:#f0c46f;color:#231a05;font-size:.7rem}
.m2d.m2-adding .m2-map,.m2d.m2-adding .m2-map .leaflet-grab{cursor:crosshair}
/* pins, labels and clusters */
.m2-pin{background:none;border:0}
.m2-pin .m2-pp{position:absolute;left:1px;top:0;box-sizing:border-box;display:grid;place-items:center;width:28px;height:28px;border-radius:50% 50% 50% 0;transform:rotate(-45deg);transform-origin:50% 50%;background:var(--c);border:2px solid #fff;box-shadow:-1px 2px 6px rgba(0,0,0,.4);transition:transform .15s}
.m2-pin .m2-pp svg{width:15px;height:15px;transform:rotate(45deg);color:#fff}
.m2-pin.m2-t-event .m2-pp{background:#fff;border:3px solid var(--c)}.m2-pin.m2-t-event .m2-pp svg{color:var(--c)}
.m2-pin.m2-t-centre .m2-pp{border-radius:8px 8px 8px 0}
.m2-pin:hover .m2-pp,.m2-pin:focus-visible .m2-pp{transform:rotate(-45deg) scale(1.12)}.m2-pin.m2-on .m2-pp{transform:rotate(-45deg) scale(1.3);box-shadow:0 0 0 3px rgba(255,255,255,.6),-1px 3px 10px rgba(0,0,0,.5)}
.m2-pin:focus-visible{outline:none}.m2-pin:focus-visible .m2-pp{box-shadow:0 0 0 3px var(--ochre)}
.m2-pin .m2-pl{position:absolute;left:33px;top:2px;display:none;white-space:nowrap;padding:3px 8px 4px;border-radius:8px;background:rgba(255,255,255,.94);box-shadow:0 1px 5px rgba(0,0,0,.28);font:600 .74rem/1.2 Inter,sans-serif;color:var(--ink)}
.m2-pin .m2-pl small{display:block;font-weight:500;font-size:.66rem;color:var(--muted)}
.m2d.m2-lz .m2-pin .m2-pl,.m2-pin:hover .m2-pl,.m2-pin:focus-visible .m2-pl,.m2-pin.m2-on .m2-pl{display:block}.m2-pin.m2-on .m2-pl{background:#1d2a1f;color:#fff}.m2-pin.m2-on .m2-pl small{color:#d6dcd3}
.m2-pin.m2-mv .m2-pp{box-shadow:0 0 0 3px #f0c46f,-1px 2px 6px rgba(0,0,0,.4)}.m2-pin.m2-nw .m2-pp{background:#1d2a1f;border-style:dashed}
.leaflet-dragging .m2-pin .m2-pl{display:none}
.m2-cl{background:none}.m2-cl span{display:grid;place-items:center;width:100%;height:100%;border-radius:50%;box-shadow:0 2px 8px rgba(0,0,0,.35)}
.m2-cl b{display:grid;place-items:center;width:calc(100% - 9px);height:calc(100% - 9px);border-radius:50%;background:#fff;font:700 .8rem/1 Inter,sans-serif;color:var(--ink)}
.m2-cl:hover span{transform:scale(1.08)}
.m2-tal{background:none;border:0}.m2-tal span{position:absolute;transform:translate(-50%,-50%);white-space:nowrap;font:600 .72rem/1 Inter,sans-serif;letter-spacing:.2em;text-transform:uppercase;color:rgba(30,60,40,.72);text-shadow:0 0 3px #fff,0 0 8px #fff}
.m2d.m2-sat .m2-tal span{color:#fff;text-shadow:0 0 3px rgba(0,0,0,.9),0 0 8px rgba(0,0,0,.6)}.m2d:not(.m2-zlo) .m2-tal{display:none}
.m2-load{position:absolute;inset:0;z-index:950;display:grid;place-items:center;background:var(--sand);color:var(--muted);font-size:.9rem;transition:opacity .4s}.m2d.m2-ready .m2-load{opacity:0;pointer-events:none}
@media(max-width:820px){
 .m2d{grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(0,1fr) auto;grid-template-areas:"map" "side"}
 .m2-side{max-height:44svh;border-right:0;border-top:1px solid var(--line);box-shadow:0 -8px 24px -16px rgba(25,45,30,.5);border-radius:18px 18px 0 0;margin-top:-14px}
 .m2d.m2-open .m2-side{max-height:62svh}.m2d.m2-open .m2-head{display:none}
 .m2-head{padding:12px 14px 10px}.m2-head .kick,.m2-head h1,.m2-head p{display:none}
 .m2-chips{flex-wrap:nowrap;overflow-x:auto;margin:8px -14px 0;padding:0 14px 2px;scrollbar-width:none}.m2-chips::-webkit-scrollbar{display:none}
 .m2-ty{margin-top:6px}.m2-count{padding:8px 14px 2px}.m2-list h3{margin-left:14px}.m2-list ul{padding:0 4px 6px}.m2-cin,.m2-f{padding-left:16px;padding-right:16px}
 .m2-base{width:60px;height:60px;bottom:30px}.m2-toast{top:62px;bottom:auto;font-size:.8rem;transform:translate(-50%,-10px)}
 .m2-pinbar{top:8px;left:8px;right:54px;transform:none;max-width:none;gap:5px;padding:5px;overflow-x:auto;scrollbar-width:none}.m2-pinbar>span{display:none}.m2-pinbar button{padding:7px 10px;font-size:.74rem}
 .m2-tools{top:8px;right:8px;gap:6px}.m2-tools button{width:36px;height:36px}
 .m2d .leaflet-control-attribution{max-width:calc(100vw - 12px);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
 .m2d .leaflet-control-attribution:is(:hover,:focus-within,:focus){white-space:normal}
 .m2-foot{padding:8px 14px}
}
@media(prefers-reduced-motion:reduce){.m2-toast,.m2-load,.m2-pin .m2-pp,.m2-chip{transition:none}}
"""


def map2d_body():
    n = {d["id"]: sum(d["id"] in it["program"] for it in X3D_ITEMS) for d in X3D}
    nt = {k: sum(it["type"] == k for it in X3D_ITEMS) for k in X3D_TYPES}
    with open(os.path.join(OUT, "data", "kutch.json"), encoding="utf8") as f:
        geo = {k: v for k, v in json.load(f).items() if k in ("lonc", "latc", "kmx", "kmy")}
    data = dict(programs=[dict(id=d["id"], short=d["short"], kick=d["kick"], color=d["color"], svg=X3D_SVG(d["icon"]), link=d["link"], n=n[d["id"]]) for d in X3D],
                items=[dict({k: it[k] for k in X3D_ITEM_KEYS}, vil=_pin_place(it), how=it.get("how", ""), **_when_key(it)) for it in X3D_ITEMS],
                types={k: dict(label=v, svg=X3D_SVG("t-" + k)) for k, v in X3D_TYPES.items()},
                icons=dict({k: M2D_SVG(k) for k in M2D_ICON}, share=X3D_SVG("share"), heart=X3D_SVG("heart"), village=X3D_SVG("village"), taluka=X3D_SVG("taluka")),
                geo=geo, cols=[h for f, h in projects_sheet.COLUMNS])
    data = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    chips = "".join('<button class="m2-chip" type="button" style="--c:%s" data-p="%s" aria-pressed="false" title="%s"><i>%s</i>%s <em>%d</em></button>'
                    % (d["color"], d["id"], E(d["kick"]), X3D_SVG(d["icon"]), E(d["short"]), n[d["id"]]) for d in X3D if n[d["id"]])
    types = "".join('<button class="m2-t-%s" type="button" data-t="%s" aria-pressed="true"><i></i>%ss <em>%d</em></button>' % (k, k, v, nt[k]) for k, v in X3D_TYPES.items())
    return ('<div class="m2d" id="m2d">'
            '<aside class="m2-side" aria-label="Places on the map"><div class="m2-head"><div class="kick">Map of our work</div><h1>Kutch map</h1>'
            '<p>Every project, event and centre of the Trust, pinned where it happens. Pick a pin for the details and directions, or switch to the street map.</p>'
            '<div class="m2-search" role="search">' + X3D_SVG("search") + '<input id="m2-q" type="search" placeholder="Search a village, project or event" autocomplete="off" spellcheck="false" enterkeyhint="search" aria-label="Search a village, project or event" aria-controls="m2-body">'
            '<button class="m2-qx" type="button" aria-label="Clear the search" hidden>×</button></div>'
            '<div class="m2-chips" role="group" aria-label="Programs">' + chips + '</div>'
            '<div class="m2-ty" role="group" aria-label="Show">' + types + '</div></div>'
            '<div class="m2-body" id="m2-body"></div>'
            '<div class="m2-foot"><a href="explore.html">' + M2D_SVG("cube") + 'Open the 3D map</a>'
            '<a class="m2-pinon" href="#pin" title="For the Trust\'s team: put a pin on its exact spot">' + M2D_SVG("edit") + 'Fix a pin</a></div></aside>'
            '<div class="m2-mapw"><div class="m2-map" id="m2-map" aria-label="Map of Kutch with the Trust\'s projects, events and centres. Use the list beside it to pick a place."></div>'
            '<button class="m2-ov m2-base" type="button"><b>Satellite</b></button>'
            '<div class="m2-ov m2-tools"><button class="m2-home" type="button" aria-label="Show all of Kutch" title="Show all of Kutch">' + M2D_SVG("home") + '</button>'
            '<button class="m2-me" type="button" aria-label="Show where I am" title="Show where I am">' + M2D_SVG("gps") + '</button></div>'
            '<div class="m2-ov m2-pinbar" role="toolbar" aria-label="Pin mode" hidden><span><b>Pin mode</b> · drag a pin to its exact spot</span>'
            '<button class="add" type="button" aria-pressed="false">' + M2D_SVG("plus") + 'Add a place</button>'
            '<button class="chg" type="button">Changes <em>0</em></button><button class="done" type="button">Done</button></div>'
            '<div class="m2-ov m2-toast" role="status"></div><div class="m2-load">Loading the map…</div></div>'
            '</div>'
            '<script type="application/json" id="m2d-data">' + data + '</script>'
            '<script src="vendor/leaflet/leaflet.js"></script><script src="vendor/leaflet/leaflet.markercluster.js"></script>'
            '<script src="js/map2d.js"></script>'
            '<noscript><style>.m2-load{display:none}</style><p style="padding:20px">The map needs JavaScript. The same places are on the <a href="projects.html">program pages</a>.</p></noscript>')


# ---- Legal page: UPI QR beside the bank account (see pay_uri / check_pay_qr at the top) ----
PAYQR_CSS = """
.bankpay{display:grid;grid-template-columns:minmax(0,1fr) 290px;gap:24px;align-items:start}.bankpay .tw{margin:22px 0 0}
.payqr{margin:22px 0 0;padding:18px 18px 16px;border-radius:var(--r);background:var(--card);border:1px solid var(--line);text-align:center}
.payqr img{width:245px;height:245px;margin:0 auto 12px}   /* 5 px per QR module (49 with the border) keeps the edges sharp */
.payqr b{display:block;font:600 1.1rem Fraunces,serif;color:var(--ink);margin-bottom:6px}
.payqr p{margin:0 0 10px;font-size:.86rem;line-height:1.5;color:var(--muted)}.payqr p a{font-weight:600}
.payqr .more{font-size:.88rem;font-weight:600}
@media(max-width:860px){.bankpay{grid-template-columns:minmax(0,1fr)}.payqr{max-width:360px}}
"""

def pay_qr_fig():
    check_pay_qr()
    b = E(BANKS[0][0])
    return (f'<figure class="payqr"><img src="img/pay-qr.svg" width="245" height="245" alt="UPI QR code that pays the Trust\'s {b} account">'
            f'<figcaption><b>Scan to pay with UPI</b><p>Google Pay, PhonePe, Paytm, BHIM or your bank\'s app. The money goes straight to the Trust\'s {b} account – before you pay, check that your app shows the Trust\'s name.</p>'
            '<p>On your phone? <a href="img/pay-qr.png" download="KFFFDT-UPI-QR.png">Save the QR</a>, then open it from your UPI app\'s scanner.</p>'
            '<a class="more" href="support.html">Get your 80G receipt →</a></figcaption></figure>')

# ---- Support page: bank transfer, 80G, and a note to the Trust (opened from "Support this project" on the 3D map) ----
SUPPORT_CSS = """
.sup{display:grid;grid-template-columns:minmax(0,1fr) 330px;gap:40px;align-items:start}.sup-main,.sup-for>div{min-width:0}
.sup-main>h2{font-size:1.55rem;margin:1.7em 0 .35em;display:flex;align-items:center;gap:12px}.sup-main>h2 b{flex:none;width:34px;height:34px;border-radius:50%;display:grid;place-items:center;background:var(--green);color:#fff;font:700 1rem/1 Inter,sans-serif}
.sup-main>p{color:var(--muted);margin:.3em 0 1em}
.sup-for{--c:#2e5b3b;display:grid;grid-template-columns:168px minmax(0,1fr);gap:20px;align-items:center;padding:16px;border-radius:22px;background:var(--card);border:1px solid var(--line);border-left:6px solid var(--c);box-shadow:0 24px 44px -34px rgba(0,0,0,.45);transition:border-color .3s}
.sup-for .ph{aspect-ratio:4/3;border-radius:14px;overflow:hidden;background:color-mix(in srgb,var(--c) 16%,#fff);display:grid;place-items:center;color:var(--c)}.sup-for .ph img{width:100%;height:100%;object-fit:cover}.sup-for .ph svg{width:46px;height:46px}
.sup-for .kick{color:color-mix(in srgb,var(--c) 75%,#1d2a1f)}.sup-for h2{font-size:1.4rem;margin:.15em 0 .2em}.sup-for p{margin:0 0 12px;color:var(--muted);font-size:.94rem;line-height:1.5}
.sup-for label{display:flex;flex-wrap:wrap;align-items:center;gap:8px;font-size:.84rem;color:var(--muted)}
.sup-for select{flex:1 1 200px;width:100%;min-width:0;max-width:100%;text-overflow:ellipsis;font:500 .9rem Inter,sans-serif;padding:9px 12px;border:1.5px solid var(--line);border-radius:12px;background:#fff;color:var(--ink)}
.banks{display:grid;grid-template-columns:minmax(0,560px);gap:14px}
.bank{padding:16px 18px;border-radius:18px;background:var(--card);border:1px solid var(--line)}.bank h3{margin:0 0 2px;font-size:1.05rem}.bank .br{margin:0 0 10px;font-size:.84rem;color:var(--muted)}
.bank dl{margin:0;display:grid;grid-template-columns:auto minmax(0,1fr) auto;gap:8px 10px;align-items:center;font-size:.9rem}.bank dt{color:var(--muted)}.bank dd{margin:0;font-weight:600;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.cp{border:1px solid var(--line);background:#fff;border-radius:99px;padding:3px 11px;font:600 .74rem/1.6 Inter,sans-serif;color:var(--green);cursor:pointer}.cp:hover{border-color:var(--green)}.cp.ok{background:var(--green);border-color:var(--green);color:#fff}
.acct{margin:12px 0 0;font-size:.86rem;color:var(--muted)}
.sup-form{padding:22px 22px 18px;border-radius:22px;background:var(--card);border:1px solid var(--line)}.sup-form .fr{display:grid;grid-template-columns:1fr 1fr;gap:0 12px}
.sup-form .btn{border:0;cursor:pointer;font:inherit;font-weight:600;margin-top:6px}.sup-form .small{font-size:.84rem;color:var(--muted);margin:12px 0 0}
.sup-done{display:none;text-align:center;padding:10px 0}.sup-form.sent>:not(.sup-done){display:none}.sup-form.sent .sup-done{display:block}.sup-done h3{font-size:1.5rem;margin:.2em 0 .3em}
.sup-side{display:grid;gap:14px;position:sticky;top:92px}
.sup-card{padding:18px 20px;border-radius:18px;background:var(--card);border:1px solid var(--line)}.sup-card h3{font-size:1.08rem;margin:0 0 6px}.sup-card p{margin:0 0 8px;font-size:.9rem;line-height:1.55;color:var(--muted)}.sup-card p:last-child{margin:0}
.sup-card dl{margin:8px 0 0;font-size:.82rem;display:grid;grid-template-columns:auto 1fr;gap:4px 10px}.sup-card dt{color:var(--muted)}.sup-card dd{margin:0;font-weight:600}
.sup-card.tax{border-top:4px solid var(--ochre)}
@media(max-width:900px){.sup{grid-template-columns:minmax(0,1fr);gap:28px}.sup-side{position:static}.banks,.sup-form .fr{grid-template-columns:1fr}.sup-for{grid-template-columns:1fr}.sup-for .ph{aspect-ratio:16/8}}
"""
SUPPORT_JS = r"""
(()=>{const D=JSON.parse(document.getElementById('sup-data').textContent);
const sel=document.getElementById('sup-sel'),card=document.querySelector('.sup-for'),ph=card.querySelector('.ph');
const P=Object.fromEntries(D.programs.map(d=>[d.id,d])),I=Object.fromEntries(D.items.map(i=>[i.id,i]));
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
let label='Where it is needed most';
function target(v){const[k,id]=v.split(':');
 if(k==='project'&&I[id]){const it=I[id],d=P[it.program];return{label:it.title+' ('+it.place+')',kick:'You are supporting · '+d.short,title:it.title,text:it.place+'. '+it.text,color:d.color,img:it.img,svg:d.svg}}
 if(k==='program'&&P[id]){const d=P[id];return{label:d.kick,kick:'You are supporting · a program',title:d.kick,text:d.title+'. '+d.where+'.',color:d.color,img:d.img,svg:d.svg}}
 return null}
function show(v,save){
 let T=target(v);if(!T)v='';
 if(v&&![...sel.options].some(o=>o.value===v))sel.add(new Option(T.label,v),1);
 sel.value=v;T=T||{label:'Where it is needed most',kick:'You are supporting',title:'Where it is needed most',text:'The Trust puts your gift to work where the villages need it most.',color:'#2e5b3b',img:'',svg:D.heart};
 label=T.label;card.style.setProperty('--c',T.color);card.querySelector('.kick').textContent=T.kick;card.querySelector('h2').textContent=T.title;card.querySelector('p').textContent=T.text;
 ph.innerHTML=T.img?'<img src="'+esc(T.img)+'" alt="">':T.svg;
 if(save){const u=new URL(location.href);u.searchParams.delete('project');u.searchParams.delete('program');if(v){const[a,b]=v.split(':');u.searchParams.set(a,b)}history.replaceState(null,'',u)}}
const qs=new URLSearchParams(location.search);
show(qs.get('project')?'project:'+qs.get('project'):qs.get('program')?'program:'+qs.get('program'):'',false);
sel.onchange=()=>show(sel.value,true);
document.querySelectorAll('.cp').forEach(b=>b.onclick=async()=>{try{await navigator.clipboard.writeText(b.dataset.copy);b.textContent='Copied';b.classList.add('ok');setTimeout(()=>{b.textContent='Copy';b.classList.remove('ok')},1600)}catch(e){}});
const f=document.getElementById('sf'),box=f.closest('.sup-form');
const rules={'d-name':v=>v.trim().length>=2||'Please enter your name',
 'd-email':v=>/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim())||'Please enter a valid email address',
 'd-phone':v=>{const d=v.replace(/\D/g,'');return!d||d.length===10||(d.length===11&&d.startsWith('0'))||(d.length===12&&d.startsWith('91'))||'Please enter a mobile number, or a landline with its STD code'},
 'd-amount':v=>!v.trim()||/^[\d,]+(\.\d{1,2})?$/.test(v.trim())||'Please enter the amount in rupees, like 5000',
 'd-pan':v=>!v.trim()||/^[A-Za-z]{5}\d{4}[A-Za-z]$/.test(v.trim())||'A PAN looks like ABCDE1234F',
 'd-ref':v=>true,'d-msg':v=>true};
const fields=[...f.querySelectorAll('input,textarea')];
const check=(el,showErr)=>{const r=rules[el.name](el.value),ok=r===true,b=el.closest('.fl');b.classList.toggle('ok',ok&&el.value.trim()!=='');if(showErr||ok)b.classList.toggle('bad',!ok);b.querySelector('.err').textContent=b.classList.contains('bad')?r:'';return ok};
fields.forEach(el=>{el.addEventListener('input',()=>check(el,false));el.addEventListener('blur',()=>{if(el.value.trim())check(el,true)})});
f.onsubmit=e=>{e.preventDefault();let first=null;fields.forEach(el=>{if(!check(el,true)&&!first)first=el});if(first){first.focus();return}
 const v=n=>f[n].value.trim(),line=(k,x)=>x?k+': '+x+'\n':'';
 const body='I would like to support: '+label+'\n'+line('Amount',v('d-amount')&&'Rs. '+v('d-amount'))+line('Bank transfer reference (UTR)',v('d-ref'))+(v('d-msg')?'\n'+v('d-msg')+'\n':'')
  +'\n'+line('Name',v('d-name'))+line('Email',v('d-email'))+line('Phone',v('d-phone'))+line('PAN (for the 80G receipt)',v('d-pan').toUpperCase());
 box.querySelector('.nm').textContent=v('d-name').split(' ')[0];box.classList.add('sent');
 location.href='mailto:'+D.mail+'?subject='+encodeURIComponent('Donation: '+label)+'&body='+encodeURIComponent(body)};
box.querySelector('.again').onclick=()=>{box.classList.remove('sent');f.querySelector('input').focus()};
})();
"""


def _place(it):
    return it["place"] + (", %s taluka" % it["taluka"] if it.get("taluka") and it["taluka"] not in it["place"] else "")


def support_body():
    p1, p2 = PHONE1.replace(" ", ""), PHONE2.replace(" ", "")
    def fl(name, label, typ="text", area=False, ac="off", hint=""):
        el = (f'<textarea id="{name}" name="{name}" rows="3" maxlength="1500" placeholder=" "></textarea>' if area else
              f'<input id="{name}" name="{name}" type="{typ}" placeholder=" " autocomplete="{ac}"{hint}>')
        return f'<div class="fl">{el}<label for="{name}">{label}</label><i class="okmark"></i><span class="err" aria-live="polite"></span></div>'
    give = [it for it in X3D_ITEMS if it["type"] != "event"]
    def prog_img(d):   # the program page's own photo, else the first project photo
        k = d["link"][2:-5] if d["link"].startswith("p-") else ""
        return "img/%s.jpg" % PROGRAMS[k]["img"] if k in PROGRAMS else next((it["img"] for it in X3D_ITEMS if d["id"] in it["program"] and it["img"]), "")
    first_img = {d["id"]: prog_img(d) for d in X3D}
    data = dict(mail=MAIL, heart=X3D_SVG("heart"),
                programs=[dict(id=d["id"], kick=d["kick"], short=d["short"], title=d["title"], where=d["where"], color=d["color"], svg=X3D_SVG(d["icon"]), img=first_img[d["id"]]) for d in X3D],
                items=[dict(id=it["id"], title=it["title"], place=_place(it), text=it["text"], program=it["program"][0], img=it["img"]) for it in X3D_ITEMS])
    opts = ('<option value="">Where it is needed most</option><optgroup label="Programs">' + "".join('<option value="program:%s">%s</option>' % (d["id"], E(d["kick"])) for d in X3D)
            + '</optgroup><optgroup label="Projects and centres">' + "".join('<option value="project:%s">%s</option>' % (it["id"], E("%s (%s)" % (it["title"], _place(it)))) for it in give) + "</optgroup>")
    banks = "".join(f'<div class="bank"><h3>{E(b)}</h3><p class="br">{E(br)}</p><dl><dt>A/c no.</dt><dd>{ac}</dd><button class="cp" type="button" data-copy="{ac}" aria-label="Copy account number">Copy</button>'
                    f'<dt>IFSC</dt><dd>{ifsc}</dd><button class="cp" type="button" data-copy="{ifsc}" aria-label="Copy IFSC">Copy</button><dt>MICR</dt><dd>{micr}</dd><span></span></dl></div>' for b, br, ac, ifsc, micr in BANKS)
    regs = dict(LEGAL_REGS)
    return (hero_page("Support our work", "Your gift goes to work in Kutch's villages – reviving tanks, growing fodder and keeping herds healthy, with the villagers themselves.")
            + f'<section><div class="wrap sup"><div class="sup-main">'
            '<div class="sup-for"><div class="ph"></div><div><div class="kick">You are supporting</div><h2>Where it is needed most</h2><p></p>'
            f'<label>Change: <select id="sup-sel">{opts}</select></label></div></div>'
            '<h2><b>1</b>Transfer your gift</h2><p>By bank transfer (NEFT, RTGS or IMPS) to the Trust\'s savings account:</p>'
            f'<div class="banks">{banks}</div><p class="acct">Account name: <b>Kutch Fodder Fruit &amp; Forest Development Trust</b></p>'
            '<h2><b>2</b>Tell us about it</h2><p>So the Trust can thank you, put your gift to the work you chose and send your receipt.</p>'
            '<div class="sup-form"><form id="sf" novalidate>'
            f'<div class="fr">{fl("d-name", "Name *", ac="name")}{fl("d-email", "Email *", "email", ac="email")}</div>'
            f'<div class="fr">{fl("d-phone", "Phone", "tel", ac="tel")}{fl("d-amount", "Amount (₹)", hint=" inputmode=decimal")}</div>'
            f'<div class="fr">{fl("d-ref", "Transfer reference (UTR)")}{fl("d-pan", "PAN, for your 80G receipt", hint=" autocapitalize=characters maxlength=10")}</div>'
            f'{fl("d-msg", "Message", area=True)}<button class="btn" type="submit">Send to the Trust</button>'
            f'<p class="small">This opens your email app with the details filled in, addressed to {MAIL}. Nothing is sent until you press Send there.</p></form>'
            '<div class="sup-done" aria-live="polite"><h3>Thank you, <span class="nm"></span>!</h3><p>Your email app has opened with the details filled in – press <b>Send</b> there.</p>'
            f'<p class="small">No email app? Write to <a href="mailto:{MAIL}">{MAIL}</a> or call <a href="tel:{p1}">{PHONE1}</a>.</p>'
            '<button class="btn ghost again" type="button">Back to the form</button></div></div></div>'
            '<aside class="sup-side">'
            '<div class="sup-card tax"><h3>Tax benefit</h3><p>The Trust is registered under sections 80G and 12A of the Income Tax Act, so gifts to it qualify for deduction under section 80G. Send your PAN with your details to get your receipt.</p>'
            f'<dl><dt>80G</dt><dd>{E(regs["80G Certificate No."])}</dd><dt>12A</dt><dd>{E(regs["12AA Certificate No."])}</dd><dt>Renewed</dt><dd>80G {E(regs["80G(5) renewal"].split(" –")[0])} · 12AB {E(regs["12AB(1)(b) renewal"].split(" –")[0])}, valid AY 2027-28 to 2031-32</dd><dt>PAN</dt><dd>{E(regs["PAN"])}</dd></dl></div>'
            f'<div class="sup-card"><h3>Companies and CSR</h3><p>The Trust is CSR-1 registered ({E(regs["CSR-1 Registration No."].split(" /")[0])}) and plans projects with CSR partners and foundations. <a href="contact.html">Write to us</a> for a proposal or a field visit.</p></div>'
            '<div class="sup-card"><h3>Giving from outside India?</h3><p>Please <a href="contact.html">write to us</a> before you transfer.</p></div>'
            f'<div class="sup-card"><h3>Questions</h3><p><a href="tel:{p1}">{PHONE1}</a> · <a href="tel:{p2}">{PHONE2}</a><br><a href="mailto:{MAIL}">{MAIL}</a></p><p><a href="legal.html">Registrations, trustees and accounts →</a></p></div>'
            '</aside></div></section>'
            '<script type="application/json" id="sup-data">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + '</script>'
            f'<style>{SUPPORT_CSS}</style><script>{SUPPORT_JS}</script>')


def share_pages():
    """new/map/<id>/: one small page per program and project, so a shared link shows its own title, text and photo
    in WhatsApp, Facebook and others (they read these tags, not the 3D page). It sends people on to the 3D map."""
    import shutil
    root = os.path.join(OUT, "map")
    shutil.rmtree(root, ignore_errors=True)
    def img_ok(img):   # previews skip very large images
        return img and os.path.getsize(os.path.join(OUT, img)) < 400_000
    pages = [(d["id"], d["id"], "%s: %s" % (d["kick"], d["title"]), d["text"], "img/explore-poster.jpg") for d in X3D]
    pages += [(it["id"], "%s/%s" % (it["program"][0], it["id"]), it["title"], "%s – %s" % (_place(it), it["text"]), it["img"] if img_ok(it["img"]) else "img/explore-poster.jpg") for it in X3D_ITEMS]
    # a link shared once keeps working: an ID that is gone (renamed or removed row) still opens the 3D map.
    # data-src/published-ids.txt remembers every ID ever published.
    known = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data-src", "published-ids.txt")
    ever = set(open(known).read().split()) if os.path.exists(known) else set()
    now = {pid for pid, *_ in pages}
    pages += [(pid, "", "Explore Kutch in 3D", "The 3D map of Kutch Fodder Fruit & Forest Development Trust's work.", "img/explore-poster.jpg") for pid in sorted(ever - now)]
    open(known, "w").write("\n".join(sorted(ever | now)) + "\n")
    for pid, target, title, desc, img in pages:
        target = target and "#" + target
        os.makedirs(os.path.join(root, pid))
        open(os.path.join(root, pid, "index.html"), "w", encoding="utf8").write(
            f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            + ('<meta name="robots" content="noindex">' if NOINDEX else "") +
            f'<title>{E(title)} · KFFFDT</title><meta name="description" content="{E(desc)}">'
            f'<meta property="og:type" content="website"><meta property="og:site_name" content="Kutch Fodder Fruit &amp; Forest Development Trust">'
            f'<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{SITE}map/{pid}/">'
            f'<meta property="og:image" content="{SITE}{img}"><meta name="twitter:card" content="summary_large_image">'
            f"<script>location.replace('../../explore.html'+location.search+'{target}')</script>"
            '<style>body{font:17px/1.6 Inter,system-ui,sans-serif;margin:0;display:grid;place-content:center;min-height:100vh;background:#f7f1e3;color:#1d2a1f;text-align:center}a{color:#2e5b3b;font-weight:600}</style></head>'
            f'<body><p>Opening the 3D map of Kutch…<br><a href="../../explore.html{target}">{E(title)} →</a></p></body></html>')
    return len(pages)


def hero_page(title, sub, img=None):
    im = f'<img src="img/{img}.jpg" alt="">' if img else ""
    return f'<div class="page-hero{" img" if img else ""}">{im}<div class="wrap"><div class="kick" style="color:#f0c46f">KFFFDT</div><h1>{E(title)}</h1><p>{E(sub)}</p></div>{WAVE("#f7f1e3")}</div>'

def table(head, rows, num_from=2):
    th = "".join('<th class="%s">%s</th>' % ("n" if i >= num_from else "", E(h)) for i, h in enumerate(head))
    tr = "".join("<tr>" + "".join('<td class="%s">%s</td>' % ("n" if i >= num_from else "", E(c)) for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="tw"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'

def prog_cards(keys):
    return "".join(f'<a class="card reveal" href="p-{k}.html"><img src="img/{PROGRAMS[k]["img"]}.jpg" alt="" loading="lazy"><div><h3>{E(PROGRAMS[k]["title"])}</h3><p>{E(PROGRAMS[k]["tag"])}</p><span class="more">Learn more →</span></div></a>' for k in keys)

def build():
    os.makedirs(OUT, exist_ok=True)
    W = lambda n, c: open(os.path.join(OUT, n), "w", encoding="utf8").write(c)

    # HOME
    home = f"""{SLIDER}
<div class="wrap"><div class="stats">
<a class="stat" href="about.html"><b data-count="250" data-suffix="+">0</b><span>villages reached</span><i class="go">Where we work →</i></a>
<a class="stat" href="p-kutch-jal-mandir-abhiyan.html"><b data-count="392">0</b><span>Jal Mandir tanks revived</span><i class="go">See the project →</i></a>
<a class="stat" href="activities.html"><b data-count="{round(ACT_TOTAL):d}" data-suffix=" lacs">0</b><span>rupees invested in field works</span><i class="go">Our impact →</i></a>
<a class="stat" href="about.html"><b data-count="{THIS_YEAR - 1989}">0</b><span>years of service (est. 1989)</span><i class="go">Our story →</i></a></div></div>
<section><div class="wrap split"><div class="reveal"><div class="kick">About the Trust</div><h2>Rooted in Kutch, led by the community</h2>
<p>Founded on 28 March 1989 at Kothara, Abdasa, the Trust began with a simple observation: as trees disappeared, rainfall fell and famine became common. We work to restore that balance – with villagers, not for them.</p>
<div class="mv"><div><h3>Our mission</h3>Self-reliant rural communities able to undertake the overall management of natural resources.</div><div><h3>Our vision</h3>Community-centric sustainable development, easily managed by the community for their well-being.</div></div>
<p style="margin-top:22px"><a class="btn" href="about.html">Read our story</a></p></div><a href="about.html" class="reveal"><img src="img/g16.jpg" alt="Community meeting at Krishi Seva Kendra"></a></div></section>
{BANNER}
{FFF}
<section><div class="wrap"><div class="sh reveal"><div><div class="kick">What we do</div><h2 style="margin:0">Our programs</h2></div><a class="more" href="projects.html">All programs →</a></div><div class="grid g3">{prog_cards(ORDER)}</div></div></section>
{X3D_TEASER}
<section class="alt-bg"><div class="wrap"><div class="sh reveal"><div><div class="kick">Results</div><h2 style="margin:0">Our impact since 1998</h2></div><a class="more" href="activities.html">Full activity report →</a></div>
<div class="grid g3"><a class="stat reveal" href="activities.html"><b data-count="{ACT_SUM['Water conservation']}" data-dec="2">0</b><span>Rs. lacs · water conservation · {ACT_WATER_N} structures</span><i class="go">View details →</i></a>
<a class="stat reveal" href="activities.html"><b data-count="{ACT_SUM['WASMO – village water supply schemes']}" data-dec="2">0</b><span>Rs. lacs · WASMO village water schemes · 37 villages</span><i class="go">View details →</i></a>
<a class="stat reveal" href="activities.html"><b data-count="{ACT_SUM['Agriculture & fodder development']}" data-dec="2">0</b><span>Rs. lacs · agriculture &amp; fodder · 1,400+ farmers</span><i class="go">View details →</i></a></div></div></section>
{updates_home()}
<section class="dark"><div class="wrap"><div class="sh reveal"><div><div class="kick">Gallery</div><h2 style="margin:0">Faces and places from the field</h2><p style="margin:.6em 0 0;opacity:.8;max-width:520px">Villagers, tanks, farms and herds – the people and places behind the numbers.</p></div><a class="more" href="gallery.html">Open gallery →</a></div>
{MOSAIC}</div></section>
<section class="alt-bg"><div class="wrap"><div class="sh reveal"><div><div class="kick">Trust &amp; transparency</div><h2 style="margin:0">Registered and accountable</h2></div><a class="more" href="legal.html">Legal details, trustees &amp; bank →</a></div>
<div class="grid" style="grid-template-columns:repeat(4,1fr)" id="bd">
<a class="stat reveal" href="legal.html"><b style="font-size:1.6rem">80G</b><span>AAATK 7287 RF 2021401</span></a><a class="stat reveal" href="legal.html"><b style="font-size:1.6rem">12A</b><span>AAATK 7287 RE 2021401</span></a>
<a class="stat reveal" href="legal.html"><b style="font-size:1.6rem">CSR-1</b><span>CSR00000198</span></a><a class="stat reveal" href="legal.html"><b style="font-size:1.6rem">NGO Darpan</b><span>GJ/2021/0288976</span></a></div></div></section>
<section><div class="wrap"><div class="sub-h reveal"><div class="kick">{SPROUT}Our journey</div><h2>35+ years of growing things</h2></div><div class="tl"><div class="fill"></div><i class="drop" aria-hidden="true"><svg viewBox="0 0 40 52"><path fill="#5fa8d3" d="M20 2C20 2 4 22 4 33a16 16 0 0 0 32 0C36 22 20 2 20 2z"/><path d="M13 32a7 7 0 0 0 5 8" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" opacity=".7"/></svg></i>{timeline_html([e for e in TIMELINE if e.get("key")])}</div>
<p class="tl-more"><a class="btn" href="about.html#timeline">See the full timeline – {len(TIMELINE)} projects and events</a></p></div></section><style>{TL_SCENES_CSS}</style>
{partners_html()}"""
    W("index.html", page("index.html", "Home", home))

    # ABOUT
    objs = ["Support the community in water conservation, groundwater recharge and wasteland / grazing land development.", "Establish laboratories, resource & training centres, workshops and demonstrations; publish related literature.", "Protect animals useful to humans; cattle breeding, animal husbandry and relief during calamities.", "Create employment opportunities through the Trust's activities.", "Carry out agricultural and allied activities.", "Maintain ecology and environment by protecting trees linked to water, land and ecology.", "Help communities use government / panchayat wasteland and cultivable land for trees and grasses under various schemes.", "Cultivate, store and distribute fodder grasses.", "Plant and maintain fruit-bearing, fuel-wood and fodder trees; promote agriculture, horticulture and processing."]
    brief = [("Name", "Kutch Fodder Fruit & Forest Development Trust – KFFFDT"), ("Type", "Registered under Charitable Trust Act, 1950"), ("Registration No.", "E-940 Kutch, 28.03.1989"), ("Registered office", "Kothara, Taluka Abdasa – Kutch"), ("Administrative office", "102, Kaushik Apartment, Bhanushali Nagar, Bhuj – Kutch"), ("Field offices", "Samriddhi Krishi Seva Kendra, Nani Khakhar (Mandvi) · Wel Netrutva Krishi Seva Kendra, Nani Nagalpar (Anjar) · Khadir Vistar Vikas Kendra, Ratanpar (Bhachau) · SPM Farm Bio Resource Centre, Punadi Road (Mandvi)"), ("Contact", f"{PHONE1} / 97277 68919 · {MAIL}")]
    n_tl = {t: sum(e["type"] == t for e in TIMELINE) for t in ("project", "event")}
    awards = "".join(f'<div class="stat reveal"><b>{y}</b><h3>{E(t)}</h3><span>{E(d)}</span></div>' for y, t, d in [
        ("2007", "Nirmal Gram Puraskar", "Won by Kandhay Juth Gram Panchayat in Abdasa, where the Trust worked for years on water and sanitation – Abdasa's first Nirmal Gram."),
        ("2022", "Mentioned in 'Mann Ki Baat'", "The Prime Minister spoke of rainwater harvesting and the Jal Mandirs of Kutch in his radio programme."),
        ("2023", "Kutch Ahimsa Ratna Award", "Given to the Trust's director Jayesh Lalka for animal health care."),
        ("2024", "Atulya Varso Identity Award", "For conserving Kutch's traditional talavs and wells.")])
    tl_chips = ('<button class="on" type="button" data-f="all" aria-pressed="true">All <small>%d</small></button>' % len(TIMELINE)
                + '<button type="button" data-f="project" aria-pressed="false">Projects <small>%d</small></button>' % n_tl["project"]
                + '<button type="button" data-f="event" aria-pressed="false">Events <small>%d</small></button>' % n_tl["event"])
    about = hero_page("About the Trust", "કચ્છ ઘાસચારા ફળઝાડ અને જંગલ વિકાસ ટ્રસ્ટ", "g19") + f"""<section><div class="wrap split"><div><h2>Why we began</h2>
<p>In 1988 the founders entered a dialogue with the government to allot cultivable wasteland for conservation, regeneration and afforestation. This led to a public charitable trust, registered on 28 March 1989 at Kothara, Abdasa Block, Kutch.</p>
<p>Trees were disappearing fast. Rainfall became insufficient, famines frequent, and the nature-based village economy fell out of balance – leaving people more vulnerable. The founders concluded that early action was needed to check this degradation.</p></div><img src="img/g23.jpg" alt=""></div></section>
<section class="alt-bg"><div class="wrap"><div class="grid g2"><div class="stat"><div class="kick">Our goal</div><h3>Well-being of people through environmental up-gradation and well management of natural resources.</h3></div>
<div class="stat"><div class="kick">Where we work</div><h3>250+ villages</h3>Abdasa, Lakhpat, Mandvi, Mundra, Anjar, Bhuj, Bhachau &amp; Rapar talukas of Kutch – and a few areas elsewhere in Gujarat and Rajasthan.</div></div>
<h2 style="margin-top:50px">Objectives</h2><ul class="list">{"".join("<li>%s</li>" % E(o) for o in objs)}</ul></div></section>
<section class="alt-bg"><div class="wrap"><div class="sub-h reveal"><div class="kick">Recognition</div><h2>Awards and recognition</h2></div>
<div class="pfig awards">{awards}</div><p class="psrc">Sources: KFFFDT brochure 2026; Brief about KFFFDT; Kutchmitra.</p></div></section>
<section id="timeline"><div class="wrap"><div class="sub-h reveal"><div class="kick">{SPROUT}Our journey</div><h2>Timeline, 1988 to today</h2>
<p>Projects and events from the Trust's records and the press, year by year. Open a project to see its events. Places link to the 3D map.</p></div>
<div class="fchips" role="group" aria-label="Show">{tl_chips}</div><div class="tl"><div class="fill"></div><i class="drop" aria-hidden="true"><svg viewBox="0 0 40 52"><path fill="#5fa8d3" d="M20 2C20 2 4 22 4 33a16 16 0 0 0 32 0C36 22 20 2 20 2z"/><path d="M13 32a7 7 0 0 0 5 8" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" opacity=".7"/></svg></i>{timeline_html(TIMELINE, nest=True)}</div></div></section>
<section class="alt-bg"><div class="wrap"><h2>Brief about the Trust</h2>{table(["", "Details"], brief, 9)}</div></section><script>{TL_JS}</script><style>{TL_SCENES_CSS}</style>"""
    W("about.html", page("about.html", "About", about))

    # PROJECTS
    W("projects.html", page("projects.html", "Programs", hero_page("Programs", "Seven thematic areas, one aim: community-managed natural resources.") + f'<section><div class="wrap"><div class="grid g3">{prog_cards(ORDER)}</div></div></section>'))

    # PROGRAM PAGES
    for k in ORDER:
        p = PROGRAMS[k]; b = ""
        if p.get("figures"):
            b += '<div class="pfig">' + "".join(f'<div class="stat"><b>{E(n)}</b><span>{E(l)}</span></div>' for n, l in p["figures"]) + "</div>"
            b += f'<p class="psrc">Figures: {E(p.get("figures_src", ""))}</p>'
        if p.get("bullets"): b += '<ul class="list">' + "".join("<li>%s</li>" % E(x) for x in p["bullets"]) + "</ul>"
        for h, items in p.get("sections", []): b += f'<h3 style="margin-top:34px">{E(h)}</h3><ul class="list">' + "".join("<li>%s</li>" % E(x) for x in items) + "</ul>"
        if p.get("note"): b += f'<p style="margin-top:20px;color:var(--muted)">{E(p["note"])}</p>'
        for t in ("table", "table2", "table3"):
            if p.get(t): b += table(*p[t], num_from=9 if t != "table" else 2)
            if t == "table" and p.get("table_note"): b += f'<p class="psrc tnote">{E(p["table_note"])}</p>'
        back = '<p style="margin-top:30px"><a class="btn" href="projects.html">← All programs</a></p>'
        links = prog_links(k)
        body = (hero_page(p["title"], p["intro"], p["img"]) + (RAIN_SECTION if k == "water-conservation" else "")
                + f'<section><div class="wrap" style="max-width:860px">{b or "<p>More details coming soon.</p>"}{"" if links else back}</div></section>'
                + (f'<section class="alt-bg"><div class="wrap">{links}{back}</div></section>' if links else ""))
        W(f"p-{k}.html", page(f"p-{k}.html", p["title"], body, p["intro"]))

    # ACTIVITIES
    rows = ""
    for name, qty, _, items in ACT:
        qty = str(ACT_WATER_N) if name == "Water conservation" else qty
        rows += f'<tr class="sub"><td colspan="2">{E(name)}</td><td class="n">{E(qty)}</td><td class="n">{lakh(ACT_SUM[name])}</td></tr>'
        rows += "".join(f'<tr><td>{E(a)}</td><td></td><td class="n">{E(b)}</td><td class="n">{E(c)}</td></tr>' for a, b, c in items)
    rows += f'<tr class="sub"><td colspan="3">TOTAL (Rs. in lacs)</td><td class="n">{lakh(ACT_TOTAL)}</td></tr>'
    W_ = ACT_SUM["Water conservation"]
    glance = [("392", "Jal Mandir tanks revived in 196 villages"), ("241", "rainwater harvesting structures"), ("84,800 kg", "native seed to 3,360 farmers"), ("2,860", "farmers at 3 Bio Resource Centres"),
              ("18 lakh+", "Napier cuttings to 1,464 farmers"), ("12,000+", "native trees planted at 15 sites"), ("2,98,450 m", "farm bunds for 585 families"), ("25,000+", "animals cared for in the lumpy outbreak")]
    jm = table(["Season", "Tanks", "Project support (Rs. lakh)", "Villagers' share (Rs. lakh)", "Total (Rs. lakh)"], PROGRAMS["kutch-jal-mandir-abhiyan"]["table"][1], 1)
    extra = (f'<section class="alt-bg"><div class="wrap"><div class="sh reveal"><div><div class="kick">2026</div><h2 style="margin:0">Programme figures at a glance</h2></div><a class="more" href="projects.html">All programs →</a></div>'
             '<div class="pfig g4">' + "".join(f'<div class="stat reveal"><b>{E(n)}</b><span>{E(l)}</span></div>' for n, l in glance) + '</div><p class="psrc">Source: KFFFDT brochure 2026.</p></div></section>'
             f'<section><div class="wrap"><div class="sh reveal"><div><div class="kick">Kutch Jal Mandir Abhiyan</div><h2 style="margin:0">Season by season, 2012 – 2025</h2></div><a class="more" href="p-kutch-jal-mandir-abhiyan.html">The project →</a></div>{jm}'
             f'<p class="psrc">Source: Jal Mandir records. Villagers paid 45% of the total – in tractors, labour and cash. {E(PROGRAMS["kutch-jal-mandir-abhiyan"]["table_note"])}</p></div></section>')
    act = hero_page("Our impact since 1998", "Activities implemented with the support of government agencies, CSR partners and foundations.") + f"""<section><div class="wrap"><div class="stats" style="margin-top:0"><div class="stat"><b data-count="{W_}" data-dec="2">0</b><span>Rs. lacs · water conservation</span></div><div class="stat"><b data-count="{ACT_SUM['WASMO – village water supply schemes']}" data-dec="2">0</b><span>Rs. lacs · WASMO schemes</span></div><div class="stat"><b data-count="{ACT_SUM['Agriculture & fodder development']}" data-dec="2">0</b><span>Rs. lacs · agriculture &amp; fodder</span></div><div class="stat"><b data-count="{ACT_TOTAL}" data-dec="2">0</b><span>Rs. lacs · total</span></div></div>
<div class="tw"><table><thead><tr><th>Activity</th><th></th><th class="n">Quantity</th><th class="n">Amount (Rs. lacs)</th></tr></thead><tbody>{rows}</tbody></table></div>
<p style="color:var(--muted)">Supporting projects &amp; agencies include Watershed Project, WASMO, Drought Proofing Project, UNDP–ABHIYAN, Sujalam Suflam Yojna, Kutch Jal Mandir Abhiyan and CSR projects.</p></div></section>""" + extra
    W("activities.html", page("activities.html", "Impact", act))

    # GALLERY
    gal = gallery_body()
    W("gallery.html", page("gallery.html", "Gallery", gal))

    # UPDATES
    W("updates.html", page("updates.html", "Latest updates", updates_page()))
    W("explore.html", page("explore.html", "Explore Kutch in 3D", explore_body(), "Fly over a 3D Kutch, find your village, see the Trust's projects and events where they happen, and step through the seasons month by month.", bare=True, og_img="img/explore-poster.jpg"))
    W("map2d.html", page("map2d.html", "Kutch map", map2d_body(), "Every project, event and centre of the Trust on a map of Kutch – find your village, see the work there and get directions.", bare=True, og_img="img/explore-poster.jpg",
                         head='<link rel="stylesheet" href="vendor/leaflet/leaflet.css"><link rel="stylesheet" href="vendor/leaflet/MarkerCluster.css"><style>' + M2D_CSS + '</style>'))
    W("support.html", page("support.html", "Support our work", support_body(), "Support the Trust's work in Kutch's villages: bank details, the 80G tax benefit and how to tell us about your gift."))
    n_share = share_pages()
    for i, u in enumerate(UPDATES):
        W(f"u-{u['slug']}.html", page(f"u-{u['slug']}.html", u["title"], update_page(i), u["summary"]))

    # LEGAL
    leg = LEGAL_REGS
    bank = [("Account name", "Kutch Fodder Fruit & Forest Development Trust")] + [(b, "%s · SB A/c %s · IFSC %s · MICR %s" % (br, ac, ifsc, micr)) for b, br, ac, ifsc, micr in BANKS]
    tr = [("1","Dhirubhai Dabhi","74","Trustee & Chairman","Bachelor of Rural Studies"),("2","Jayeshkumar Lalka","54","Managing Trustee & Director","M.Sc Geology, PG Diploma Ecology & Environment"),("3","Rajubhai Chavda","42","Trustee & Project Manager","Bachelor of Rural Studies"),("4","Rajubhai Chauhan","61","Trustee & Financial Controller","B.Com"),("5","Anand Thacker","60","Trustee","B.Com"),("6","Dalesh Meisheri","60","Trustee","B.E. Instrumentation"),("7","Vikram Lalka","52","Trustee","B.Sc Botany")]
    st = [("1","Jayeshkumar Lalka","Project Director","M.Sc","30 yrs"),("2","Rajubhai Chavda","Project Manager","B.R.S","19 yrs"),("3","Dhruti Panchani","Agri Expert","B.Sc Agri","2 yrs"),("4","Nimisha Pindoriya","Accountant","B.Com","2 yrs"),("5","Shivji Matang","Para Professional – Agriculture","10th","12 yrs"),("6","Nanandlal Bambhaniya","Para Professional – Animal Health","10th","3 yrs"),("7","Hirabhai Sosa","Office Assistant","8th","15 yrs")]
    legal = hero_page("Legal details", "Registrations, bank details, trustees and staff – transparency for donors and CSR partners.") + f"""<section><div class="wrap"><h2>Registrations</h2>{table(["", "Details"], leg, 9)}<h2 style="margin-top:44px">Bank accounts</h2><div class="bankpay">{table(["", "Details"], bank, 9)}{pay_qr_fig()}</div>
<h2 style="margin-top:44px">Trustees</h2>{table(["No.", "Name", "Age", "Designation", "Qualification"], tr, 9)}<h2 style="margin-top:44px">Staff</h2>{table(["No.", "Name", "Designation", "Qualification", "Experience"], st, 9)}</div></section>"""
    W("legal.html", page("legal.html", "Legal", legal, head=f"<style>{PAYQR_CSS}</style>"))

    # CONTACT
    ct = contact_body()
    W("contact.html", page("contact.html", "Contact", ct))
    root_redirect()
    print("built", len(os.listdir(OUT)), "files in", OUT, "+", n_share, "share pages in new/map/")
    left = sum(p[3] for p in X3D_PROBLEMS)
    print("projects.csv: %d on the map%s" % (len(X3D_ITEMS), ", %d left off" % left if left else ""))
    for row, title, msg, skip in X3D_PROBLEMS:   # "!" = left off the map (the update workflow flags these), "·" = shown, with a note
        print("  %s row %d%s: %s%s" % ("!" if skip else "·", row, ' "%s"' % title if title else "", "left off the map – " if skip else "", msg))
    for msg in check_links():   # timeline/update links and map pins that point nowhere
        print("  ! " + msg)

def root_redirect():
    """index.html at the top of the repo (the bare domain): sends visitors to new/ and gives link previews the home page's card.
    The old chooser (original site vs new design) is choose.html."""
    t = "Kutch Fodder Fruit & Forest Development Trust"
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{'<meta name="robots" content="noindex, nofollow">' if NOINDEX else ''}
<title>{E(t)}</title><meta name="description" content="{E(DEFAULT_DESC)}"><link rel="canonical" href="{SITE}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{E(t)}"><meta property="og:title" content="{E(t)}"><meta property="og:url" content="{SITE}">
<meta property="og:description" content="{E(DEFAULT_DESC)}"><meta property="og:image" content="{SITE}img/og.jpg"><meta name="twitter:card" content="summary_large_image">
<meta http-equiv="refresh" content="0; url=new/"><script>location.replace("new/" + location.search + location.hash)</script>
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#f7f1e3;font:17px/1.6 system-ui,sans-serif}}a{{color:#2e5b3b}}</style></head>
<body><p><a href="new/">{E(t)} – open the site</a></p></body></html>
"""
    open(os.path.join(os.path.dirname(OUT), "index.html"), "w", encoding="utf8").write(html)


if __name__ == "__main__":
    build()
