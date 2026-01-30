# 🌿 Leafy Haven Data Management

This repository contains scripts and resources for **data cleaning**, **transformation**, and **database setup** for the *Green Haven Project*.  
It supports the creation of a unified **PostGIS** database integrating building, rooftop, and plant datasets for Melbourne’s urban greening analysis.

---

## 📁 Repository Structure

| File | Description |
|------|--------------|
| **data_cleaning.py** | Python script for cleaning and transforming open datasets (building footprints and plant data). |
| **schema.sql** | SQL script for creating PostGIS tables, spatial indexes, and rooftop–building relationships. |
| **requirements.txt** | List of Python dependencies for reproducibility. |
| **README.md** | Documentation guide for setup, usage, and data sources. |

---

## ⚙️ Setup Instructions

### 1. Clone the repository
```bash
git clone https://github.com/<your-username>/green-haven-data.git
cd green-haven-data
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the data cleaning script
```bash
python data_cleaning.py
```
This script performs:

- Cleaning of raw open datasets
- Conversion of GeoJSON geometries to WKT
- Removal of duplicates and irrelevant columns
- Export of final cleaned CSVs into the cleaned_data/ folder

### 4. Create the database schema
Run the SQL script in DBeaver or psql:
```bash
psql -U postgres -d green_haven -f schema.sql
```

This script will:
- Enable PostGIS
- Create all core tables for buildings, rooftops, plants, and UHI data
- Add spatial indexes for performance
- Populate building_id links via spatial joins

### Data Sources

| Dataset                                      | Source / Link                                                                                                   |
| -------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| **Building Footprints (2023)**               | City of Melbourne Open Data Portal                                                                              |
| **Building Information**                     | City of Melbourne Open Data Portal                                                                              |
| **Urban Heat Islands (Vegetation Coverage)** | Victorian Government Data Portal                                                                                |
| **Native Plant Selector**                    | [Australian Plants Society SA (APS-SA)](https://australianplantssa.asn.au/)                                     |
| **Plant Images**                             | [Atlas of Living Australia (ALA)](https://bie.ala.org.au/)                                                      |
| **Cost Reference**                           | [Evergreen Infrastructure (2023)](https://www.evergreeninfrastructure.com.au/blog/cost-of-green-roof-australia#:~:text=Extensive%20green%20roofs%20in%20Australia%20typically%20cost%20between,of%20the%20installation%2C%20and%20the%20location%20within%20Australia.) |

All datasets are open-licensed (CC BY 4.0) and used with proper attribution.

### Reproducibility

Running both data_cleaning.py and schema.sql allows complete rebuilding of:
- Cleaned, standardised CSV datasets
- PostGIS database structure
- Spatial relationships between buildings, rooftops, and plants

All processed data and scripts are version-controlled to ensure transparency and traceability.

### Ethical, Legal & Licensing

- All datasets are sourced from open government and public repositories.
- No personal or sensitive data is used.
- Licenses comply with Creative Commons (CC BY 4.0) terms.
- AI-assisted cost estimation references are transparently documented and non-personal.

### License

This project uses open datasets under Creative Commons Attribution 4.0 International (CC BY 4.0).
You are free to reuse or modify with appropriate credit.
