# -*- coding: utf-8 -*-

import pandas as pd
import json
from shapely.geometry import shape
import re
from dbfread import DBF

###Building footprints

# Load building footprints data
df_footprints = pd.read_csv("2023-building-footprints.csv")

df_footprints.dropna(inplace=True)

# Convert GeoJSON polygon string to WKT
def geojson_to_wkt(geojson_str):
    geojson_obj = json.loads(geojson_str)
    return shape(geojson_obj).wkt

df_footprints['Geo_Shape_WKT'] = df_footprints['Geo Shape'].apply(geojson_to_wkt)

# Convert point string to WKT
def point_to_wkt(point_str):
    lat, lon = point_str.strip('()').split(', ')
    return f'POINT({lon} {lat})'

df_footprints['Geo_Point_WKT'] = df_footprints['Geo Point'].apply(point_to_wkt)

# Drop the original Geo Point and Geo Shape columns
df_footprints = df_footprints.drop(columns=['Geo Point', 'Geo Shape'])

# Save cleaned CSV
df_footprints.to_csv("melbourne_buildings_clean.csv", index=False)

#Load building_info dataset
df_info = pd.read_csv("building info.csv")

#Drop unnecessary columns
drop_cols = ["Accessibility type", "Accessibility type description", "Accessibility rating","Bicycle spaces", "Has showers"]  # example
df_info = df_info.drop(columns=drop_cols, errors="ignore")

#Handle missing values
df_info = df_info.dropna(how = "all" )

# Convert Census year to integer
df_info["census_year"] = pd.to_numeric(df_info["census_year"], errors="coerce")

# Keep only the latest Census year per Property ID
df_info = df_info.sort_values("census_year").drop_duplicates(subset=["property_id"], keep="last")

#Save cleaned csv
df_info.to_csv("building_name_clean.csv", index=False)


###Building Info

#Load building_info dataset
df_info = pd.read_csv("building info.csv")

#Drop unnecessary columns
drop_cols = ["Accessibility type", "Accessibility type description", "Accessibility rating","Bicycle spaces", "Has showers"]  # example
df_info = df_info.drop(columns=drop_cols, errors="ignore")

#Handle missing values
df_info = df_info.dropna(how = "all" )

# Convert Census year to integer
df_info["census_year"] = pd.to_numeric(df_info["census_year"], errors="coerce")

# Keep only the latest Census year per Property ID
df_info = df_info.sort_values("census_year").drop_duplicates(subset=["property_id"], keep="last")

#Save cleaned csv
df_info.to_csv("building_name_clean.csv", index=False)


###Plant Data

# --- Load DBF files ---
desc_code = pd.DataFrame(iter(DBF("des_code.dbf", encoding="latin1")))
sgdescr   = pd.DataFrame(iter(DBF("SGdescr.dbf", encoding="latin1")))
sglabel   = pd.DataFrame(iter(DBF("SGlabel.dbf", encoding="latin1")))
sgplname  = pd.DataFrame(iter(DBF("SGplname.dbf", encoding="latin1")))

# --- Normalize trait code dictionary ---
desc_code["C_CODE"] = desc_code["C_CODE"].astype(str).str.strip().str.upper()
desc_code["DESCRIPT"] = desc_code["DESCRIPT"].astype(str).str.strip()
code_map = dict(zip(desc_code["C_CODE"], desc_code["DESCRIPT"]))

# --- Merge plant metadata ---
plants = (
    sgplname
    .merge(sglabel, on="PLANT_NO", how="left")
    .merge(sgdescr, on="PLANT_NO", how="left")
)

# --- Build readable names ---
plants["scientific_name"] = plants["GENUS"].str.strip() + " " + plants["SPECIES"].str.strip()
plants["common_name"] = plants.get("COMMON_x", plants.get("COMMON_y", "")).astype(str).str.strip()

# --- Clean common name by removing height and width info ---
plants["common_name"] = plants["common_name"].apply(
    lambda x: re.sub(r"Height: [\d\.\-]+m\s*Width: [\d\.\-]+m\s*", "", x).strip()
)

# --- Parse height/width cleanly into separate columns ---
def parse_range(value):
    if pd.isna(value) or str(value).strip() == "":
        return (None, None)
    match = re.match(r"([\d\.]+)-([\d\.]+)m", str(value).strip())
    if match:
        return (float(match.group(1)), float(match.group(2)))
    return (None, None)

plants[["height_min_m", "height_max_m"]] = plants["PL_HT"].apply(lambda v: pd.Series(parse_range(str(v))))
plants[["width_min_m", "width_max_m"]]   = plants["PL_WI"].apply(lambda v: pd.Series(parse_range(str(v))))

# --- Prefix-aware decoder ---
def decode_codes(code_str, prefix):
    if pd.isna(code_str) or str(code_str).strip() == "":
        return []
    codes = re.findall(r"\d+[a-zA-Z]", str(code_str))
    full_codes = [f"{prefix}_{code.upper()}" for code in codes]
    return [code_map.get(fc, f"[Unknown:{fc}]") for fc in full_codes]

# --- Trait columns and their prefixes ---
trait_map = {
    "C2": "growth_form",
    "C3": "flower_traits",
    "C4": "environment",
    "C5": "wildlife",
    "C6": "leaf_traits",
    "C7": "regions",
    "C8": "flower_use",
    "C9": "special_traits",
    "CA": "status",
    "CB": "caution_risk"
}


# --- Decode each trait column ---
for col, new_col in trait_map.items():
    if col in plants.columns:
        plants[new_col] = plants[col].apply(lambda x: decode_codes(x, col))

# --- Flatten list-type columns for CSV readability ---
for col in trait_map.values():
    plants[col] = plants[col].apply(lambda x: ", ".join(x) if isinstance(x, list) else x)

# --- Select final columns ---
final_cols = [
    "PLANT_NO", "scientific_name", "common_name", "GENUS", "SPECIES",
    "height_min_m", "height_max_m", "width_min_m", "width_max_m"
] + list(trait_map.values())

plant_clean = plants[final_cols]

# --- Deduplicate by keeping the "best" row (most filled values) ---
plant_clean["non_null_count"] = plant_clean.notna().sum(axis=1) + (plant_clean.astype(str) != "").sum(axis=1)
plant_clean = (
    plant_clean
    .sort_values("non_null_count", ascending=False)    # richest rows first
    .drop_duplicates(subset=["PLANT_NO"], keep="first") # keep the best one
    .drop(columns=["non_null_count"])
    .reset_index(drop=True)
)

# --- Export to CSV ---
plant_clean.to_csv("plants_clean_.csv", index=False)

# --- Load cleaned plant trait CSV ---
df = pd.read_csv("plants_clean_.csv")

# --- Define region abbreviation mapping ---
region_map = {
    "N.S.W.": "New South Wales",
    "NSW": "New South Wales",
    "Vic.": "Victoria",
    "Vic": "Victoria",
    "VIC": "Victoria",
    "S.A.": "South Australia",
    "SA": "South Australia",
    "Qld.": "Queensland",
    "Qld": "Queensland",
    "QLD": "Queensland",
    "W.A.": "Western Australia",
    "WA": "Western Australia",
    "N.T.": "Northern Territory",
    "NT": "Northern Territory",
    "Tas.": "Tasmania",
    "Tas": "Tasmania",
    "TAS": "Tasmania",
    "ACT": "Canberra"
}

# --- Function to expand region names ---
def expand_regions(text):
    if pd.isna(text):
        return ""
    items = [i.strip().replace(".", "") for i in str(text).split(",")]
    expanded = [region_map.get(i.replace(".", ""), i) for i in items]
    return ", ".join(expanded)

# --- Apply to regions column ---
df["regions"] = df["regions"].apply(expand_regions)

# --- Helper function to extract traits based on keywords ---
def extract_traits(text, keywords):
    if pd.isna(text):
        return ""
    items = [i.strip() for i in str(text).split(",")]
    return ", ".join([i for i in items if any(k in i.lower() for k in keywords)])

# --- Define keyword filters for APS-SA style traits ---
trait_filters = {
    "flowers": ["ball", "rod", "flowerhead", "cream", "yellow", "pink", "purple", "profuse"],
    "seasons": ["spring", "summer", "autumn", "winter"],
    "position": ["full sun", "shade", "part sun", "dappled shade"],
    "location": ["hills", "plains", "coast", "inland"],
    "tolerate": ["frost", "lime", "drought"],
    "soils": ["loam", "clay", "sand", "gravel", "rock"],
    "soilkind": ["dry", "damp", "moist", "well drained"],
    "pH": ["acid", "neutral", "alkaline"],
    "watering": ["low", "medium", "high"],
    "uses": ["hedge", "windbreak", "screen", "pot", "garden", "fire retardant"],
    "habitat": ["birds", "insects", "butterflies", "nectar", "seed"],
    "foliage": ["green", "silver", "soft", "narrow", "quick growth", "prune"],
    "origin": ["vic", "nsw", "qld", "sa", "wa", "nt", "tas"],
    "propagation": ["scarified", "cutting", "division", "seed", "pre-treat"],
    "growth_rate": ["slow", "moderate", "vigorous"],
    "difficulty": ["easy", "moderate", "difficult", "very difficult"],
    "keywords": ["bush tucker", "bird attracting", "butterfly", "fire retardant", "pot"]
}

# --- Apply filters to relevant columns ---
source_columns = {
    "flower_traits": ["flowers", "seasons"],
    "environment": ["position", "location", "tolerate", "soils", "soilkind", "pH", "watering"],
    "flower_use": ["uses"],
    "wildlife": ["habitat"],
    "leaf_traits": ["foliage", "growth_rate"],
    "special_traits": ["keywords"],
    "status": ["propagation"],
    "caution_risk": ["difficulty"]
}

# --- Create new columns based on filters ---
for source_col, target_traits in source_columns.items():
    for trait in target_traits:
        df[trait] = df[source_col].apply(lambda x: extract_traits(x, trait_filters[trait]))

# --- Drop original bundled trait columns ---
columns_to_drop = [
    "flower_traits", "environment", "wildlife",
    "leaf_traits", "flower_use", "special_traits",
    "status", "caution_risk"
]

df = df.drop(columns=columns_to_drop)
# --- Export updated CSV ---
df.to_csv("plants_traits_separated.csv", index=False)
