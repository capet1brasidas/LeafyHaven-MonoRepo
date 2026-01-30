package com.rooftop.api.repository;

import com.rooftop.api.entity.UrbanHeatIslands;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Map;

@Repository
public interface UrbanHeatIslandsRepo extends JpaRepository<UrbanHeatIslands, String> {

    @Query(value = """
        SELECT 
          uhi_id,
          sa2_name16,
          sa3_name16,
          unhi_index,
          percent_any_veg,
          ST_AsGeoJSON(geometry) AS geometry
        FROM urban_heat_islands
        """, nativeQuery = true)
    List<Map<String, Object>> findAllAsGeoJson();

    @Query(value = """
        SELECT 
          uhi_id,
          sa2_name16,
          sa3_name16,
          unhi_index,
          percent_any_veg,
          ST_AsGeoJSON(ST_Simplify(geometry, 0.0001)) AS geometry
        FROM urban_heat_islands
        """, nativeQuery = true)
    List<Map<String, Object>> findAllAsGeoJsonSimplified();

    @Query(value = """
        SELECT 
          uhi_id,
          sa2_name16,
          sa3_name16,
          unhi_index,
          percent_any_veg,
          ST_AsGeoJSON(ST_Simplify(geometry, :tolerance)) AS geometry
        FROM urban_heat_islands
        WHERE ST_Intersects(
          geometry, 
          ST_MakeEnvelope(:minLng, :minLat, :maxLng, :maxLat, 4326)
        )
        """, nativeQuery = true)
    List<Map<String, Object>> findByBounds(
            @Param("minLat") double minLat,
            @Param("maxLat") double maxLat,
            @Param("minLng") double minLng,
            @Param("maxLng") double maxLng,
            @Param("tolerance") double tolerance
    );
}