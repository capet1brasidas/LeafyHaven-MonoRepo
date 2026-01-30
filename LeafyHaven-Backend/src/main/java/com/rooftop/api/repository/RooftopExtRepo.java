package com.rooftop.api.repository;

import com.rooftop.api.entity.RooftopExt;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;
import java.util.Map;

@Repository
public interface RooftopExtRepo extends JpaRepository<RooftopExt, Integer> {


    @Query(value = """
        SELECT 
          ex_roof_id,
          shape_leng,
          shape_area,
          rating,
          roof_type,
          ST_AsGeoJSON(geom) AS geom
        FROM extensive_rooftop
        WHERE ex_roof_id = :id
        """,
        nativeQuery = true)
    List<Map<String, Object>> findAllExtByAreaByID(@Param("id") Integer id);

    @Query(value = """
        SELECT 
          ex_roof_id,
          shape_leng,
          shape_area,
          rating,
          roof_type,
          ST_AsGeoJSON(geom) AS geom
        FROM extensive_rooftop
        WHERE ST_Intersects(
          geom,
          ST_MakeEnvelope(:minx, :miny, :maxx, :maxy, 4326)
        )
        """, nativeQuery = true)
    List<Map<String, Object>> findWithinBboxExt(
            @Param("minx") double minx,
            @Param("miny") double miny,
            @Param("maxx") double maxx,
            @Param("maxy") double maxy
    );

    @Query(value = """
        SELECT 
          ex_roof_id,
          shape_leng,
          shape_area,
          rating,
          roof_type,
          ST_AsGeoJSON(ST_SimplifyPreserveTopology(geom, :tolerance)) AS geom
        FROM extensive_rooftop
        WHERE ST_Intersects(
          geom,
          ST_MakeEnvelope(:minx, :miny, :maxx, :maxy, 4326)
        )
        """, nativeQuery = true)
    List<Map<String, Object>> findWithinBboxExtSimplified(
            @Param("minx") double minx,
            @Param("miny") double miny,
            @Param("maxx") double maxx,
            @Param("maxy") double maxy,
            @Param("tolerance") double tolerance
    );

    @Query(value = """
    SELECT 
      ex_roof_id,
      shape_leng,
      shape_area,
      rating,
      roof_type,
      ST_AsGeoJSON(geom) AS geom
    FROM extensive_rooftop
    WHERE ST_Intersects(
      geom,
      ST_MakeEnvelope(:minx, :miny, :maxx, :maxy, 4326)
    )
      AND (:ratings IS NULL OR rating = ANY (string_to_array(:ratings, ',')))
    """, nativeQuery = true)
    List<Map<String, Object>> findWithinBboxExtWithRating(
            @Param("minx") double minx,
            @Param("miny") double miny,
            @Param("maxx") double maxx,
            @Param("maxy") double maxy,
            @Param("ratings") String ratings
);

    @Query(value = """
        SELECT 
          a.ex_roof_id, 
          a.building_id,
          a.shape_leng,
          a.shape_area,
          a.rating,
          a.roof_type,
          b.structure_id,
          b.footprint_type,
          b.roof_type,
          b.footprint_max_elevation,
          b.footprint_min_elevation,
          b.structure_max_elevation,
          b.structure_min_elevation
        FROM extensive_rooftop a
        JOIN building_footprints b
          ON a.building_id = b.building_id
        WHERE a.ex_roof_id = :id
        """, nativeQuery = true)
    List<Map<String, Object>> findBuildingDetail(@Param("id") int rooftopId);

    @Query(value = """
        SELECT 
          a.in_roof_id, 
          a.building_id,
          a.shape_leng,
          a.shape_area,
          a.rating,
          a.roof_type,
          b.structure_id,
          b.footprint_type,
          b.roof_type,
          b.footprint_max_elevation,
          b.footprint_min_elevation,
          b.structure_max_elevation,
          b.structure_min_elevation
        FROM intensive_rooftop a
        JOIN building_footprints b
          ON a.building_id = b.building_id
        WHERE a.in_roof_id = :id
        """, nativeQuery = true)
    List<Map<String, Object>> findBuildingForIntRoof(@Param("id") int rooftopId);



}


