-- =====================================================================
--  Green Haven Project - Database Schema
-- =====================================================================

-- Enable PostGIS
CREATE EXTENSION IF NOT EXISTS postgis;

-- Drop old tables safely
DROP TABLE IF EXISTS public.intensive_rooftop CASCADE;
DROP TABLE IF EXISTS public.extensive_rooftop CASCADE;
DROP TABLE IF EXISTS public.urban_heat_islands CASCADE;
DROP TABLE IF EXISTS public.building_footprints CASCADE;
DROP TABLE IF EXISTS public.intensive_plants CASCADE;
DROP TABLE IF EXISTS public.extensive_plants CASCADE;

-- =====================================================================
-- Building Footprints
-- =====================================================================

CREATE TABLE public.building_footprints (
    building_id VARCHAR(50) PRIMARY KEY,
    structure_id VARCHAR(50),
    geo_point geometry(Point, 4326),
    geometry geometry(MultiPolygon, 4326),
    footprint_type VARCHAR(50),
    roof_type VARCHAR(50),
    footprint_max_elevation FLOAT8,
    footprint_min_elevation FLOAT8,
    structure_max_elevation FLOAT8,
    structure_min_elevation FLOAT8,
    footprint_extrusion FLOAT8,
    structure_extrusion FLOAT8,
    date_captured DATE,
    geo_point_str VARCHAR(50),
    geo_shape_str VARCHAR(4096),
    geo_shape VARCHAR(255)
);
CREATE INDEX idx_building_geom ON public.building_footprints USING gist (geometry);

-- =====================================================================
-- Extensive Rooftop
-- =====================================================================

CREATE TABLE public.extensive_rooftop (
    ex_roof_id SERIAL PRIMARY KEY,
    geom geometry(MultiPolygon, 4326),
    shape_leng FLOAT8,
    shape_area FLOAT8,
    rating VARCHAR(255),
    roof_type VARCHAR(255),
    building_id VARCHAR(50),  -- ✅ match FK type
    CONSTRAINT fk_extensive_rooftop_building
        FOREIGN KEY (building_id) REFERENCES public.building_footprints(building_id)
);
CREATE INDEX idx_extensive_rooftop_geom ON public.extensive_rooftop USING gist (geom);

-- =====================================================================
-- Intensive Rooftop
-- =====================================================================

CREATE TABLE public.intensive_rooftop (
    in_roof_id SERIAL PRIMARY KEY,
    geom geometry(MultiPolygon, 4326),
    shape_leng FLOAT8,
    shape_area FLOAT8,
    rating VARCHAR(255),
    roof_type VARCHAR(255),
    building_id VARCHAR(50),  -- ✅ match FK type
    CONSTRAINT fk_intensive_rooftop_building
        FOREIGN KEY (building_id) REFERENCES public.building_footprints(building_id)
);
CREATE INDEX idx_intensive_rooftop_geom ON public.intensive_rooftop USING gist (geom);

-- =====================================================================
-- Urban Heat Islands
-- =====================================================================

CREATE TABLE public.urban_heat_islands (
    uhi_id VARCHAR PRIMARY KEY,
    geometry geometry(MultiPolygon, 4326),
    fid INT8,
    stat_area_1 VARCHAR(11),
    sa2_name16 VARCHAR(50),
    sa3_code16 VARCHAR(5),
    sa3_name16 VARCHAR(50),
    sa4_code16 VARCHAR(3),
    sa4_name16 VARCHAR(50),
    gcc_code16 VARCHAR(5),
    stat_area_2 VARCHAR(9),
    percent_shrub_tree FLOAT8,
    percent_any_veg FLOAT8,
    pershrub FLOAT8,
    percent_tree_3_10m FLOAT8,
    percent_tree_10_15m FLOAT8,
    percent_tree_15m_plus FLOAT8,
    unhi_index FLOAT8,
    percent_grass FLOAT8,
    lga VARCHAR(100),
    percent_any_tree FLOAT8
);
CREATE INDEX sidx_urban_heat_islands_geom ON public.urban_heat_islands USING gist (geometry);

-- =====================================================================
-- Intensive Plants
-- =====================================================================

CREATE TABLE public.intensive_plants (
    plant_no INT PRIMARY KEY,
    scientific_name TEXT,
    common_name TEXT,
    genus TEXT,
    species TEXT,
    height_min_m FLOAT4,
    height_max_m FLOAT4,
    width_min_m FLOAT4,
    width_max_m FLOAT4,
    growth_form TEXT,
    regions TEXT,
    flowers TEXT,
    seasons TEXT,
    position TEXT,
    location TEXT,
    tolerate TEXT,
    soils TEXT,
    soilkind TEXT,
    ph TEXT,
    watering TEXT,
    habitat TEXT,
    foliage TEXT,
    growth_rate TEXT,
    image_url_1 VARCHAR(128),
    image_url_2 VARCHAR(128),
    cost_per_m2 FLOAT8,
    propagation VARCHAR(255),
    uses VARCHAR(255)
);

-- =====================================================================
-- Extensive Plants
-- =====================================================================

CREATE TABLE public.extensive_plants (
    plant_no INT PRIMARY KEY,
    scientific_name TEXT,
    common_name TEXT,
    genus TEXT,
    species TEXT,
    height_min_m FLOAT4,
    height_max_m FLOAT4,
    width_min_m FLOAT4,
    width_max_m FLOAT4,
    growth_form TEXT,
    regions TEXT,
    flowers TEXT,
    seasons TEXT,
    position TEXT,
    location TEXT,
    tolerate TEXT,
    soils TEXT,
    soilkind TEXT,
    ph TEXT,
    watering TEXT,
    habitat TEXT,
    foliage TEXT,
    growth_rate TEXT,
    image_url_1 VARCHAR(128),
    image_url_2 VARCHAR(128),
    cost_per_m2 FLOAT8,
    propagation VARCHAR(255),
    uses VARCHAR(255)
);

-- =====================================================================
-- Update Building IDs for Rooftops (progressive tolerance)
-- =====================================================================

-- Pass 1: Direct intersects (no tolerance)
UPDATE public.intensive_rooftop ir
SET building_id = b.building_id
FROM public.building_footprints b
WHERE ir.building_id IS NULL
  AND ST_Intersects(ir.geom, b.geometry);

UPDATE public.extensive_rooftop er
SET building_id = b.building_id
FROM public.building_footprints b
WHERE er.building_id IS NULL
  AND ST_Intersects(er.geom, b.geometry);

-- Pass 2: Small buffer (0.0001 ~ 11m)
UPDATE public.intensive_rooftop ir
SET building_id = b.building_id
FROM public.building_footprints b
WHERE ir.building_id IS NULL
  AND ST_Intersects(ST_Buffer(ir.geom, 0.0001), b.geometry);

UPDATE public.extensive_rooftop er
SET building_id = b.building_id
FROM public.building_footprints b
WHERE er.building_id IS NULL
  AND ST_Intersects(ST_Buffer(er.geom, 0.0001), b.geometry);

-- Pass 3: Medium buffer (0.0002)
UPDATE public.intensive_rooftop ir
SET building_id = b.building_id
FROM public.building_footprints b
WHERE ir.building_id IS NULL
  AND ST_Intersects(ST_Buffer(ir.geom, 0.0002), b.geometry);

UPDATE public.extensive_rooftop er
SET building_id = b.building_id
FROM public.building_footprints b
WHERE er.building_id IS NULL
  AND ST_Intersects(ST_Buffer(er.geom, 0.0002), b.geometry);

-- Pass 4: Larger buffer (0.0003)
UPDATE public.intensive_rooftop ir
SET building_id = b.building_id
FROM public.building_footprints b
WHERE ir.building_id IS NULL
  AND ST_Intersects(ST_Buffer(ir.geom, 0.0003), b.geometry);

UPDATE public.extensive_rooftop er
SET building_id = b.building_id
FROM public.building_footprints b
WHERE er.building_id IS NULL
  AND ST_Intersects(ST_Buffer(er.geom, 0.0003), b.geometry);
