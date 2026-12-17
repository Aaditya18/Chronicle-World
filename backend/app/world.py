"""Deterministic fictional world simulator."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4

ERA_START = -4000
ERA_END = 2026
MAX_SURVIVING_POPULATION = 12_000_000_000
COLORS = ["#E07A5F", "#3D405B", "#81B29A", "#F2CC8F", "#5DA9E9", "#9B5DE5", "#F15BB5", "#00BBF9", "#00F5D4", "#FEE440"]
NAME_FAMILIES = [
    (["Aven", "Brena", "Cald", "Doria", "Etrin", "Feros"], ["ia", "on", "en", "os"]),
    (["Qad", "Mera", "Zafir", "Nash", "Ruma", "Taz"], ["an", "ir", "un", "esh"]),
    (["Vara", "Kesh", "Sura", "Mait", "Jalin", "Pava"], ["i", "a", "u", "ar"]),
    (["Lian", "Yoru", "Sena", "Kaito", "Mori", "Haku"], ["ko", "ra", "to", "mi"]),
    (["Kora", "Mbeni", "Tala", "Zuri", "Nemba", "Ayo"], ["ba", "re", "la", "do"]),
    (["Eira", "Skeld", "Varn", "Ost", "Runa", "Halv"], ["ic", "en", "a", "or"]),
    (["Makoa", "Taviri", "Sola", "Naru", "Vanu", "Okea"], ["ta", "na", "re", "u"]),
]
REGIONS = ["The Amber Basin", "The Cloudstep Coast", "The Deep Green", "The Ember Range", "The Glass Desert", "The Moonlit Vale", "The Northern Shelf", "The Rainward Isles"]
MAP_REGIONS = [
    {"name": "Aven Basin", "region": "The Amber Basin", "points": "70,210 145,160 225,148 300,165 330,240 312,286 235,345 155,330 110,320", "landmark": "The Seven-Window Hall", "terrain": ["river basin", "alluvial plains", "lake"]},
    {"name": "Cloudstep Coast", "region": "The Cloudstep Coast", "points": "305,160 370,128 450,115 500,145 545,180 525,230 510,295 430,300 350,285", "landmark": "The Windgate Cliffs", "terrain": ["coast", "mountains", "river delta"]},
    {"name": "Deep Green", "region": "The Deep Green", "points": "130,350 185,338 250,355 315,325 340,305 410,320 470,335 460,405 450,465 350,478 265,480 190,462 120,430", "landmark": "The Rootwater Grove", "terrain": ["rainforest", "river basin", "wetlands"]},
    {"name": "Ember Range", "region": "The Ember Range", "points": "470,335 520,300 575,310 660,350 645,410 620,475 540,480 450,465", "landmark": "Mount Veyal", "terrain": ["mountain range", "volcanic highlands", "plateau"]},
    {"name": "Glass Desert", "region": "The Glass Desert", "points": "550,175 620,145 700,130 760,165 790,200 770,255 735,325 670,340 620,345 510,295", "landmark": "The Mirror Salt Flats", "terrain": ["desert", "salt flats", "mesa"]},
    {"name": "Moonlit Vale", "region": "The Moonlit Vale", "points": "700,130 770,105 850,120 900,160 930,205 875,245 790,285 735,325", "landmark": "The Night Observatory", "terrain": ["high valley", "lake", "woodland"]},
    {"name": "Northern Shelf", "region": "The Northern Shelf", "points": "120,45 220,25 330,35 390,70 450,115 380,140 305,160 180,145", "landmark": "The White Steppe Stones", "terrain": ["tundra", "glacier", "mountain chain"]},
    {"name": "Rainward Isles", "region": "The Rainward Isles", "points": "850,120 915,80 965,85 990,145 980,220 950,265 930,300 850,290 790,285", "landmark": "The Blue Crescent Harbor", "terrain": ["islands", "lagoon", "coral shelf"]},
    {"name": "Western March", "region": "The Amber Basin", "points": "25,225 70,210 100,250 110,320 82,360 55,390 25,350 15,330", "landmark": "The Long Road Gate", "terrain": ["coastal flats", "cliffs", "grassland"]},
    {"name": "Southern Reach", "region": "The Deep Green", "points": "265,480 350,475 450,465 505,490 530,505 470,520 390,525 300,520 210,515", "landmark": "The Tide Shrine", "terrain": ["coastal flats", "marsh", "lagoon"]},
    {"name": "Eastern Steppe", "region": "The Glass Desert", "points": "790,285 875,290 930,300 975,350 975,390 915,415 850,430 790,380 735,325", "landmark": "The Red Caravan Tower", "terrain": ["steppe", "plateau", "river canyon"]},
    {"name": "Inland Sea", "region": "The Rainward Isles", "points": "510,295 565,310 620,345 735,325 790,375 850,430 775,465 700,485 620,475 545,420", "landmark": "The Sunken Crown", "terrain": ["inland sea", "lagoons", "coastal mountains"]},
]
LANGUAGES = ["Arunic", "Beloran", "Ciran", "Danuwe", "Eshari", "Faron", "Galic", "Hiran", "Ivon", "Joran"]
RELIGIONS = ["The Many Lights", "The Turning Path", "The Quiet Sky", "The River Covenant", "The First Breath", "The Open Hand"]
RACES = ["Aural", "Bren", "Cyth", "Doran", "Eliad", "Fenn", "Gorren", "Hessan"]
ROLES = ["farmer", "builder", "scholar", "trader", "healer", "artisan", "guardian", "navigator"]
CRADLES = [
    ("Avenia", "The First River", "Avenic", "The River Covenant"),
    ("Qadiran", "The Copper Crescent", "Qadiri", "The Many Lights"),
    ("Maitara", "The Green Floodplain", "Maitari", "The First Breath"),
    ("Yorukai", "The Red Plateau", "Yorukan", "The Turning Path"),
    ("Koralba", "The Eastern Monsoon", "Korali", "The Quiet Sky"),
    ("Vanuora", "The Inland Sea", "Vanuan", "The Open Hand"),
]
CRADLE_ANCHORS = [(27.0, 31.0), (32.0, 42.0), (23.0, 78.0), (35.0, 118.0), (20.0, -100.0), (8.0, 10.0)]
MIGRATION_WAVES = [
    {"year": -3950, "title": "The Western Grassland Migration", "route": "from warm southern corridors into western uplands and river valleys", "destination": "western peninsula and inland river systems", "anchors": [(48.0, 10.0), (42.0, 25.0)]},
    {"year": -3700, "title": "The Northern Steppe Migration", "route": "across open grasslands following seasonal herds and river headwaters", "destination": "the northern steppe belt", "anchors": [(50.0, 60.0), (48.0, 85.0)]},
    {"year": -3450, "title": "The Five-River Settlement", "route": "down mountain passes into a broad braided river plain", "destination": "the northwestern South Asian riverlands", "anchors": [(30.0, 72.0), (25.0, 80.0)]},
    {"year": -3200, "title": "The Eastern River Migration", "route": "along temperate river corridors toward eastern plains", "destination": "the eastern continental riverlands", "anchors": [(35.0, 112.0), (30.0, 122.0)]},
    {"year": -2900, "title": "The Monsoon Coast Voyage", "route": "by coastal sailing and island-hopping through seasonal winds", "destination": "southern and island Southeast Asia", "anchors": [(12.0, 105.0), (-5.0, 120.0)]},
    {"year": -2500, "title": "The Southern Crossing", "route": "through inland savanna corridors and coastal plains", "destination": "southern Africa and the western ocean rim", "anchors": [(-24.0, 25.0), (-15.0, 35.0)]},
    {"year": -2100, "title": "The Great Inland Passage", "route": "across dry interior corridors between seasonal water sources", "destination": "the central continental interior", "anchors": [(5.0, 20.0), (18.0, 30.0)]},
    {"year": -1700, "title": "The Far Southern Voyage", "route": "across open water using stars, swells, and bird paths", "destination": "the southern island continent", "anchors": [(-25.0, 135.0)]},
    {"year": -1300, "title": "The Western Ocean Crossing", "route": "along island chains and seasonal ocean currents", "destination": "the western continental coasts", "anchors": [(35.0, -100.0), (18.0, -75.0)]},
    {"year": -900, "title": "The Southern Forest Migration", "route": "through tropical forests and river confluences", "destination": "the southern western continent", "anchors": [(-10.0, -60.0)]},
]


@dataclass
class Civilization:
    id: str
    name: str
    color: str
    region: str
    founded_year: int
    population: int
    language: str
    religion: str
    status: str = "active"
    fall_year: int | None = None
    fall_reason: str | None = None
    fall_details: dict[str, Any] | None = None
    predecessor_id: str | None = None
    founding_reason: str = "cradle"
    map_lat: float = 0.0
    map_lon: float = 0.0
    demographics: dict[str, dict[str, int]] = field(default_factory=dict)

    def snapshot(self) -> dict[str, Any]:
        return {"id": self.id, "name": self.name, "color": self.color, "region": self.region, "founded_year": self.founded_year, "population": self.population, "language": self.language, "religion": self.religion, "status": self.status, "fall_year": self.fall_year, "fall_reason": self.fall_reason, "fall_details": self.fall_details, "predecessor_id": self.predecessor_id, "founding_reason": self.founding_reason, "map_anchor": {"lat": self.map_lat, "lon": self.map_lon}, "demographics": self.demographics}


@dataclass
class WorldEngine:
    seed: int = 42
    year: int = ERA_START
    speed: int = 1
    paused: bool = False
    civilizations: dict[str, Civilization] = field(default_factory=dict)
    events: list[dict[str, Any]] = field(default_factory=list)
    discoveries: list[dict[str, Any]] = field(default_factory=list)
    discovery_origins: dict[str, int] = field(default_factory=dict)
    ever_lived: int = 0
    rng: random.Random = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.rng = random.Random(self.seed)
        if not self.civilizations:
            self._seed_civilizations(len(CRADLES))
            self.ever_lived = sum(c.population for c in self.civilizations.values())
            self._discover("Controlled fire", -3950, "survival")

    def _seed_civilizations(self, count: int) -> None:
        for index in range(count):
            self._found_civilization(index, self.year, founding_reason="cradle")

    def _found_civilization(self, index: int, year: int, predecessor_id: str | None = None, founding_reason: str = "emergence", anchor: tuple[float, float] | None = None) -> Civilization:
        if index < len(CRADLES):
            name, region, language, religion = CRADLES[index]
        else:
            family_index = index % len(NAME_FAMILIES)
            roots, endings = NAME_FAMILIES[family_index]
            name = roots[(index // len(NAME_FAMILIES)) % len(roots)] + endings[(index // (len(NAME_FAMILIES) * len(roots))) % len(endings)]
            region, language, religion = REGIONS[index % len(REGIONS)], LANGUAGES[index % len(LANGUAGES)], RELIGIONS[index % len(RELIGIONS)]
        if anchor is not None:
            map_lat, map_lon = anchor
        elif index < len(CRADLE_ANCHORS):
            map_lat, map_lon = CRADLE_ANCHORS[index]
        elif predecessor_id and predecessor_id in self.civilizations:
            parent = self.civilizations[predecessor_id]
            map_lat = max(-55.0, min(70.0, parent.map_lat + self.rng.uniform(-7.0, 7.0)))
            map_lon = max(-175.0, min(175.0, parent.map_lon + self.rng.uniform(-10.0, 10.0)))
        else:
            map_lat, map_lon = self.rng.uniform(-45.0, 60.0), self.rng.uniform(-170.0, 170.0)
        civilization = Civilization(id=str(uuid4()), name=name, color=COLORS[index % len(COLORS)], region=region, founded_year=year, population=self.rng.randint(500, 9000), language=language, religion=religion, predecessor_id=predecessor_id, founding_reason=founding_reason, map_lat=map_lat, map_lon=map_lon)
        civilization.demographics = self._demographics(civilization.population)
        self.civilizations[civilization.id] = civilization
        self.events.append({"year": year, "type": "civilization_founding", "civilization_id": civilization.id, "title": f"{civilization.name} forms", "reason": founding_reason, "predecessor_id": predecessor_id})
        return civilization

    def _demographics(self, population: int) -> dict[str, dict[str, int]]:
        def split(items: list[str]) -> dict[str, int]:
            return {item: population // len(items) + (1 if index < population % len(items) else 0) for index, item in enumerate(items)}
        gender = {"female": int(population * 0.49), "male": int(population * 0.49), "nonbinary": max(population - int(population * 0.98), 0)}
        return {"gender": gender, "ancestry": split(RACES), "religion": split(RELIGIONS), "social_role": split(ROLES)}

    def advance(self, years: int) -> None:
        if self.paused:
            return
        target = min(self.year + max(years, 0), ERA_END)
        while self.year < target:
            self.year += 1
            self._tick()

    def seek(self, target_year: int) -> None:
        if target_year < ERA_START or target_year > ERA_END:
            raise ValueError(f"year must be between {ERA_START} and {ERA_END}")
        if target_year < self.year:
            self.reset()
        self.advance(target_year - self.year)

    def reset(self) -> None:
        self.year = ERA_START
        self.civilizations.clear()
        self.events.clear()
        self.discoveries.clear()
        self.discovery_origins.clear()
        self.ever_lived = 0
        self.__post_init__()

    def _tick(self) -> None:
        for civilization in list(self.civilizations.values()):
            if civilization.status != "active":
                continue
            births = max(int(civilization.population * self.rng.uniform(0.012, 0.035)), 1)
            self.ever_lived += births
            growth = max(int(civilization.population * self.rng.uniform(-0.012, 0.025)), -civilization.population + 1)
            civilization.population += growth
            civilization.demographics = self._demographics(civilization.population)
            if civilization.population < 80 or (self.year > civilization.founded_year + 20 and self.rng.random() < 0.0006):
                civilization.status = "fallen"
                civilization.fall_year = self.year
                civilization.fall_reason, civilization.fall_details = self._collapse_details(civilization)
                self.events.append({"year": self.year, "type": "civilization_fall", "civilization_id": civilization.id, "title": f"{civilization.name} falls", "reason": civilization.fall_reason, "details": civilization.fall_details})
                if self.rng.random() < 0.55 and len(self.civilizations) < 360:
                    self._found_civilization(len(self.civilizations), self.year, civilization.id, "successor after collapse")
        self._enforce_population_cap()
        if self.year < -2000 and self.year % 80 == 0:
            self._discover(self.rng.choice(["Symbolic language", "Long-distance trade", "Stone architecture", "Star maps", "Herbal pharmacology", "World travel", "River exploration"]), self.year, "culture")
        elif self.year < 0 and self.year % 60 == 0:
            self._discover(self.rng.choice(["Formal writing", "Currency", "Oceanic navigation", "Civic law", "Clean-water engineering", "Quarantine protocols", "Surgical herbs", "Overland exploration", "Caravan networks"]), self.year, "society")
        elif self.year < 1500 and self.year % 50 == 0:
            self._discover(self.rng.choice(["Printing systems", "Deep-ocean instruments", "Orbital mathematics", "Renewable power", "Public sanitation", "Hospitals", "Medical compounding", "World atlas", "Open-sea exploration", "Circumnavigation", "Representative councils"]), self.year, "technology_and_society")
        elif self.year >= 1500 and self.year % 20 == 0:
            self._discover(self.rng.choice(["Printing systems", "Deep-ocean instruments", "Orbital mathematics", "Renewable power", "Public sanitation", "Surgical anesthesia", "Germ theory", "Vaccination", "Antibiotic therapy", "Medical imaging", "Intensive care", "Antiviral medicine", "Genomic medicine", "Telemedicine", "Regenerative medicine", "Pandemic forecasting"]), self.year, "technology_and_healthcare")
        if 900 <= self.year < 1500 and self.year % 100 == 0:
            self._discover(self.rng.choice(["Democratic assemblies", "Universal suffrage", "National identity", "Patriotism"]), self.year, "politics_and_citizenship")
        if self.year % 40 == 0 and len(self.civilizations) < 360:
            active = [c for c in self.civilizations.values() if c.status == "active"]
            if active:
                if self.year < -2500:
                    count = 1
                elif self.year < 0:
                    count = 2
                else:
                    count = 4
                for _ in range(min(count, 360 - len(self.civilizations))):
                    parent = self.rng.choice(active)
                    self._found_civilization(len(self.civilizations), self.year, parent.id, "cultural split and migration")
        for wave in MIGRATION_WAVES:
            if self.year == wave["year"]:
                self._run_migration_wave(wave)

    def _run_migration_wave(self, wave: dict[str, Any]) -> None:
        details = {"event_type": "migration", "route": wave["route"], "destination": wave["destination"], "estimated_migrants": self.rng.randint(300, 12000), "settlement_pattern": "small river and seasonal camps gradually becoming villages", "technologies_carried": self.rng.sample(["controlled fire", "stone blades", "water storage", "animal herding", "boat building", "grain cultivation", "textile making"], 3), "anchors": wave["anchors"]}
        self.events.append({"year": wave["year"], "type": "migration", "title": wave["title"], "details": details})
        for anchor in wave["anchors"]:
            if len(self.civilizations) >= 360:
                break
            self._found_civilization(len(self.civilizations), self.year, founding_reason="migration settlement", anchor=anchor)

    def _enforce_population_cap(self) -> None:
        active = [c for c in self.civilizations.values() if c.status == "active"]
        total = sum(c.population for c in active)
        if total <= MAX_SURVIVING_POPULATION:
            return
        scale = MAX_SURVIVING_POPULATION / total
        for civilization in active:
            civilization.population = max(1, int(civilization.population * scale))
            civilization.demographics = self._demographics(civilization.population)

    def _collapse_details(self, civilization: Civilization) -> tuple[str, dict[str, Any]]:
        cause = self.rng.choice(["earthquake", "volcanic eruption", "war", "famine", "disease", "fragmentation", "climate shift", "resource exhaustion"])
        if cause == "earthquake":
            magnitude = round(self.rng.uniform(6.4, 9.1), 1)
            details = {"event_type": "earthquake", "magnitude": magnitude, "depth_km": self.rng.randint(5, 45), "epicenter": civilization.region, "affected_area_km2": self.rng.randint(5000, 180000), "estimated_casualties": self.rng.randint(5000, max(6000, civilization.population // 2)), "infrastructure_destroyed_percent": self.rng.randint(35, 95)}
            return cause, details
        if cause == "volcanic eruption":
            volcano = self.rng.choice(["Mount Oruun", "The Ash Crown", "Kethra Peak", "Mount Veyal", "The Black Cone", "Sura Caldera"])
            details = {"event_type": "volcanic_eruption", "volcano_name": volcano, "vei_scale": self.rng.randint(4, 8), "eruption_duration_days": self.rng.randint(4, 420), "ashfall_radius_km": self.rng.randint(80, 900), "affected_area_km2": self.rng.randint(10000, 250000), "estimated_casualties": self.rng.randint(3000, max(4000, civilization.population // 2))}
            return cause, details
        if cause == "war":
            active = [c for c in self.civilizations.values() if c.status == "active" and c.id != civilization.id]
            opponent = self.rng.choice(active) if active else None
            start_year = self.year - self.rng.randint(2, 18)
            war_name = self.rng.choice(["The War of Shattered Rivers", "The Ember Passage War", "The Seven Fortresses War", "The Saltwind Campaign", "The Long Border War"])
            scale = self.rng.choice(["regional", "continental", "multi-region"])
            details = {"event_type": "war", "war_name": war_name, "attacker": civilization.name, "defender": opponent.name if opponent else "The Border League", "attacker_region": civilization.region, "defender_region": opponent.region if opponent else self.rng.choice(REGIONS), "start_year": start_year, "end_year": self.year, "duration_years": self.year - start_year, "scale": scale, "estimated_military_and_civilian_losses": self.rng.randint(10000, max(12000, civilization.population)), "displaced_people": self.rng.randint(5000, max(6000, civilization.population // 2))}
            self.events.append({"year": start_year, "type": "war_started", "title": f"{war_name} begins", "details": details})
            self.events.append({"year": self.year, "type": "war_ended", "title": f"{war_name} ends", "details": details})
            return cause, details
        details = {"event_type": cause, "affected_region": civilization.region, "estimated_casualties": self.rng.randint(1000, max(2000, civilization.population // 3)), "duration_years": self.rng.randint(1, 20), "severity": self.rng.choice(["moderate", "severe", "catastrophic"])}
        return cause, details

    def _discover(self, title: str, year: int, category: str) -> None:
        first_year = self.discovery_origins.get(title)
        status = "first_discovery" if first_year is None else "later_adoption"
        if first_year is None:
            self.discovery_origins[title] = year
        details = self._discovery_details(title, year, status, first_year)
        discovery = {"id": str(uuid4()), "year": year, "title": title, "category": category, "status": status, "original_discovery_year": first_year or year, "details": details}
        self.discoveries.append(discovery)
        event_title = title if status == "first_discovery" else f"{title} spreads to another civilization"
        self.events.append({**discovery, "year": year, "type": "discovery", "title": event_title})

    def _discovery_details(self, title: str, year: int, status: str, first_year: int | None) -> dict[str, Any]:
        region = self.rng.choice(REGIONS)
        details: dict[str, Any] = {"status": status, "origin_region": region, "significance": "A turning point that changed how communities understood, organized, or moved through their world."}
        if status == "later_adoption":
            details["original_discovery_year"] = first_year
            details["adoption_note"] = "This is a later adoption or refinement, not a second first discovery."
        if title == "Symbolic language":
            details.update({"first_symbols": ["water", "kin", "danger", "season"], "medium": "ochre marks and carved bone", "use": "coordinating food gathering and shared memory"})
        elif title == "Formal writing":
            details.update({"script_name": "The Reed Ledger", "medium": "pressed clay tablets", "first_records": ["grain accounts", "lineage", "river levels"], "administrative_effect": "Allowed settlements to coordinate resources beyond a single generation."})
        elif title == "Star maps":
            details.update({"map_name": "The Nine Lantern Chart", "observed_constellations": ["The Heron", "The Broken Ring", "The Long Boat"], "observatory_region": region, "navigation_use": "seasonal travel and open-water orientation"})
        elif title == "Long-distance trade":
            details.update({"route_name": "The Amber Spine Route", "origin_region": "The Amber Basin", "destination_region": "The Cloudstep Coast", "goods_traded": ["salt", "obsidian", "dyed cloth", "dried grain"], "transport": "river barges and pack caravans", "route_length_km": self.rng.randint(300, 1800)})
        elif title == "Stone architecture":
            details.update({"architectural_style": "stacked lintel sanctuaries", "site_region": region, "materials": ["limestone", "basalt", "cedar beams"], "largest_structure": "The Seven-Window Hall", "significance": "Created durable civic gathering spaces and centralized labor."})
        elif title == "Civic law":
            details.update({"code_name": "The Twelve-Hearth Compact", "jurisdiction_region": region, "principles": ["shared water rights", "witnessed contracts", "limits on blood retaliation"], "record_medium": "engraved slate", "significance": "Replaced informal custom with rules that could be taught across settlements."})
        elif title == "Currency":
            details.update({"currency_name": "Tern rings", "material": "stamped electrum", "issuing_authority": "the market councils of " + region, "standard_unit": "one ring for a day of grain", "significance": "Made value portable across communities and trade routes."})
        elif title == "Oceanic navigation":
            details.update({"route_name": "The Blue Crescent Passage", "departure_region": "The Rainward Isles", "destination_region": "The Inland Sea", "navigation_method": "star bearings, swell direction, and bird migration", "vessel_type": "double-outrigger sail canoe", "route_length_km": self.rng.randint(500, 3200), "goods_traded": ["shell glass", "spices", "hardwood", "pearls"]})
        elif title == "Printing systems":
            details.update({"press_name": "The Hundred-Block Press", "medium": "inked wood blocks", "first_widely_copied_text": "The Almanac of Rain and Tides", "significance": "Reduced the cost of copying knowledge and accelerated literacy."})
        elif title == "Deep-ocean instruments":
            details.update({"instrument_name": "The Pressure Bell", "operating_depth_m": self.rng.randint(200, 1800), "research_region": "The Deep Green Trench", "purpose": "measuring currents, depth, and underwater life"})
        elif title == "Orbital mathematics":
            details.update({"theory_name": "The Seven-Circle Model", "observatory_region": region, "objects_tracked": ["the red wanderer", "the bright moon", "the outer ring"], "significance": "Enabled accurate long-range calendars and later spaceflight."})
        elif title == "Renewable power":
            details.update({"system_name": "The Windwheel Grid", "energy_sources": ["wind", "tide", "sun-heated salt"], "deployment_region": region, "significance": "Reduced dependence on finite fuels and supported dense cities."})
        elif title == "Herbal pharmacology":
            details.update({"medical_school": "The Greenhouse Compendium", "treatments": ["fever reduction", "wound dressings", "pain relief"], "tested_plants": ["blue reed", "bitterleaf", "red moss"], "significance": "Turned inherited remedies into repeatable preparation and dosage."})
        elif title == "Clean-water engineering":
            details.update({"system_name": "The Layered Sand Works", "water_source": "river and spring channels", "methods": ["settling basins", "sand filtration", "boiling stations"], "communities_served": self.rng.randint(3, 40), "significance": "Reduced waterborne disease in dense settlements."})
        elif title == "Quarantine protocols":
            details.update({"protocol_name": "The Forty-Day Harbor Rule", "trigger": "clusters of unexplained fever", "measures": ["port isolation", "travel registers", "separate care houses"], "significance": "Created an organized response to contagious disease."})
        elif title == "Surgical herbs":
            details.update({"medical_school": "The House of Wounds", "procedures": ["suturing", "bone setting", "infection prevention"], "pain_control": "smoke, fermented tinctures, and cooling compresses", "significance": "Improved survival after injury and childbirth complications."})
        elif title == "Public sanitation":
            details.update({"infrastructure_name": "The Civic Drainage Charter", "components": ["covered drains", "latrines away from wells", "waste collection", "clean-water inspection"], "city_region": region, "significance": "Made disease prevention a shared civic responsibility."})
        elif title == "Hospitals":
            details.update({"institution_name": "The House of Many Beds", "services": ["separate infectious wards", "trained healers", "surgical rooms", "herbal pharmacy"], "location": region, "significance": "Concentrated care, teaching, and medical records in one institution."})
        elif title == "Medical compounding":
            details.update({"formulary_name": "The Measured Dose Book", "preparations": ["fever tinctures", "antiseptic washes", "sedative syrups"], "quality_control": "standard weights and recorded recipes", "significance": "Made treatments more consistent between practitioners."})
        elif title == "Surgical anesthesia":
            details.update({"method_name": "The Quiet Breath Protocol", "agents": ["inhaled vapor", "plant-derived sedative"], "procedures_enabled": ["deep surgery", "amputation", "internal repair"], "significance": "Allowed longer and more precise operations with less suffering."})
        elif title == "Germ theory":
            details.update({"theory_name": "The Living Speck Model", "evidence": ["microscope observations", "contaminated-water comparisons", "sterile instrument trials"], "laboratory_region": region, "significance": "Linked invisible organisms to disease and transformed prevention."})
        elif title == "Vaccination":
            details.update({"program_name": "The Shield Inoculation", "target_disease": "the Red Fever", "delivery": "small-dose exposure followed by monitored recovery", "coverage_region": region, "significance": "Reduced severe disease before infection spread through a population."})
        elif title == "Antibiotic therapy":
            details.update({"medicine_name": "Auremycin", "source": "cultured soil organisms", "target_infections": ["wound fever", "lung infection", "blood infection"], "treatment_centers": region, "significance": "Made previously lethal bacterial infections routinely treatable."})
        elif title == "Medical imaging":
            details.update({"instrument_name": "The Inner-Lantern Scanner", "methods": ["radiant shadow imaging", "magnetic resonance mapping"], "use": "seeing bones, organs, and internal injury without opening the body", "first_clinic_region": region})
        elif title == "Intensive care":
            details.update({"unit_name": "Continuous Care Wards", "equipment": ["assisted breathing", "heart rhythm monitors", "sterile infusion pumps"], "staffing": "round-the-clock specialist teams", "significance": "Supported patients through organ failure and severe trauma."})
        elif title == "Antiviral medicine":
            details.update({"medicine_family": "Virex compounds", "target": "rapidly mutating respiratory viruses", "delivery": "early oral treatment and hospital infusion", "significance": "Reduced viral replication and shortened severe illness."})
        elif title == "Genomic medicine":
            details.update({"platform_name": "The Living Code Atlas", "uses": ["rare disease diagnosis", "tailored drug selection", "inherited-condition repair research"], "data_source": region + " medical archive", "significance": "Connected treatment decisions to individual biological variation."})
        elif title == "Telemedicine":
            details.update({"network_name": "The Long Clinic", "delivery": "secure voice, image, and sensor links", "communities_reached": self.rng.randint(100, 10000), "services": ["remote diagnosis", "specialist consultation", "medicine guidance"], "significance": "Extended healthcare beyond major cities."})
        elif title == "Regenerative medicine":
            details.update({"research_program": "The Renewal Tissue Initiative", "methods": ["cell scaffolds", "cultured tissue", "nerve repair"], "target_organs": ["skin", "bone", "liver"], "significance": "Shifted medicine from replacement toward repair."})
        elif title == "Pandemic forecasting":
            details.update({"system_name": "The Sentinel Forecast Grid", "signals": ["wastewater sampling", "hospital trends", "animal health", "travel patterns"], "alert_time_days": self.rng.randint(10, 90), "significance": "Allowed health systems to prepare before outbreaks peaked."})
        elif title == "World travel":
            details.update({"travel_network": "The First Long Roads", "origin_region": region, "destinations": ["river settlements", "mountain passes", "coastal markets"], "travelers": ["traders", "pilgrims", "messengers"], "transport": ["river boats", "pack animals", "seasonal footpaths"], "significance": "Connected distant communities and created shared knowledge beyond local cultures."})
        elif title == "River exploration":
            details.update({"expedition_name": "The Three-Water Journey", "route": "from headwaters through floodplain to the coast", "charted_distance_km": self.rng.randint(200, 1400), "findings": ["new settlements", "flood cycles", "stone and salt deposits"], "significance": "Turned rivers into mapped corridors for travel, trade, and settlement."})
        elif title == "Overland exploration":
            details.update({"expedition_name": "The Red Horizon Crossing", "route_name": "The High Pass Road", "regions_connected": ["The Ember Range", "The Glass Desert"], "charted_distance_km": self.rng.randint(700, 4000), "survival_techniques": ["star navigation", "water caches", "wayfinding stones"], "significance": "Expanded the known world across deserts and mountain passes."})
        elif title == "Caravan networks":
            details.update({"network_name": "The Linked Oases", "route_name": "The Copper Road", "goods_moved": ["salt", "metals", "grain", "textiles", "medicines"], "waystations": self.rng.randint(8, 60), "regions_connected": ["The Glass Desert", "The Amber Basin", "The Northern Shelf"], "significance": "Made long-distance exchange reliable across difficult terrain."})
        elif title == "World atlas":
            details.update({"atlas_name": "The Turning World", "mapped_features": ["coastlines", "river mouths", "mountain chains", "seasonal winds"], "map_medium": "layered parchment and shell markers", "known_world_area_percent": self.rng.randint(18, 55), "significance": "Created a shared model of the world for travelers, rulers, and scholars."})
        elif title == "Open-sea exploration":
            details.update({"expedition_name": "The Farwater Fleet", "route_name": "The Blue Crescent Passage", "vessel_type": "deep-keel sailers", "charted_distance_km": self.rng.randint(1200, 8000), "discoveries": ["new islands", "seasonal currents", "distant coastlines"], "significance": "Made sustained travel beyond sight of land possible."})
        elif title == "Circumnavigation":
            details.update({"expedition_name": "The Around-World Voyage", "route_name": "The Great Current Circuit", "start_region": region, "duration_months": self.rng.randint(18, 72), "distance_km": self.rng.randint(30000, 70000), "significance": "Proved that oceans formed a connected global system."})
        elif title == "Representative councils":
            details.update({"institution_name": "The Hall of Delegates", "selection_method": "towns and guilds sent chosen speakers", "eligible_groups": ["landholders", "craft guilds", "merchant houses", "veteran communities"], "powers": ["tax approval", "road funding", "war authorization"], "significance": "Moved political decisions beyond a single ruler or dynasty."})
        elif title == "Democratic assemblies":
            details.update({"institution_name": "The Open Assembly", "decision_method": "public debate followed by counted votes", "meeting_place": region, "eligible_groups": ["free adults of the civic register"], "protections": ["recorded laws", "rotating offices", "appeal courts"], "significance": "Established shared decision-making as a legitimate source of political authority."})
        elif title == "Universal suffrage":
            details.update({"civic_charter": "The Equal Voice Charter", "voting_eligibility": "all adult residents regardless of ancestry, wealth, gender, occupation, or faith", "ballot_method": "private marked tokens", "civic_region": region, "significance": "Extended political participation to the whole adult population."})
        elif title == "National identity":
            details.update({"identity_name": "The Common Civic Story", "shared_symbols": ["flag", "public calendar", "civic oath", "common schools"], "basis": ["shared laws", "shared institutions", "shared public memory"], "region": region, "significance": "Created belonging to a political community larger than a village, clan, or dynasty."})
        elif title == "Patriotism":
            details.update({"civic_ideal": "The Public Hearth", "expression": ["voluntary service", "public festivals", "disaster relief", "defense of civic institutions"], "distinction": "Loyalty to the civic community rather than automatic loyalty to a ruler", "region": region, "significance": "Turned national identity into an emotional and civic commitment."})
        return details

    def map_snapshot(self) -> list[dict[str, Any]]:
        active = sorted((c for c in self.civilizations.values() if c.status == "active"), key=lambda item: item.population, reverse=True)
        mapped: list[dict[str, Any]] = []
        for index, map_region in enumerate(MAP_REGIONS):
            civilization = active[index] if index < len(active) else None
            if civilization is None:
                mapped.append({**map_region, "status": "unsettled", "civilization_id": None, "civilization_name": None, "color": "#505866", "settlements": {"capital": None, "cities": [], "towns": [], "villages": []}})
                continue
            stem = civilization.name.replace("-", "")
            mapped.append({
                **map_region,
                "status": civilization.status,
                "civilization_id": civilization.id,
                "civilization_name": civilization.name,
                "color": civilization.color,
                "settlements": {"capital": stem + "a", "cities": [stem + "on", stem + "ia"], "towns": [stem + "et", stem + "or", stem + "um"], "villages": [stem + "i", stem + "en", stem + "u", stem + "el"]},
            })
        return mapped

    def snapshot(self) -> dict[str, Any]:
        active = [c for c in self.civilizations.values() if c.status == "active"]
        fallen = [c for c in self.civilizations.values() if c.status == "fallen"]
        current_population = sum(c.population for c in active)
        return {"year": self.year, "speed": self.speed, "paused": self.paused, "seed": self.seed, "population": current_population, "current_population": current_population, "population_cap": MAX_SURVIVING_POPULATION, "ever_lived": self.ever_lived, "active_civilizations": len(active), "fallen_civilizations": len(fallen), "civilizations": [c.snapshot() for c in self.civilizations.values()], "map": self.map_snapshot(), "events": self.events[-250:], "discoveries": self.discoveries}

