package com.rooftop.api.repository;

import com.rooftop.api.entity.RooftopExt;
import com.rooftop.api.entity.RooftopInt;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Map;

@Repository
public interface RooftopIntRepo extends JpaRepository<RooftopInt, Integer> {

    @Query(value = """
        SELECT 
          in_roof_id,
          shape_leng,
          shape_area,
          rating,
          roof_type,
          ST_AsGeoJSON(geom) AS geom
        FROM intensive_rooftop
        WHERE ST_Intersects(
          geom,
          ST_MakeEnvelope(:minx, :miny, :maxx, :maxy, 4326)
        )
        """, nativeQuery = true)
    List<Map<String, Object>> findWithinBboxInt(
            @Param("minx") double minx,
            @Param("miny") double miny,
            @Param("maxx") double maxx,
            @Param("maxy") double maxy
    );

    @Query(value = """
        SELECT 
          in_roof_id,
          shape_leng,
          shape_area,
          rating,
          roof_type,
          ST_AsGeoJSON(ST_SimplifyPreserveTopology(geom, :tolerance)) AS geom
        FROM intensive_rooftop
        WHERE ST_Intersects(
          geom,
          ST_MakeEnvelope(:minx, :miny, :maxx, :maxy, 4326)
        )
        """, nativeQuery = true)
    List<Map<String, Object>> findWithinBboxIntSimplified(
            @Param("minx") double minx,
            @Param("miny") double miny,
            @Param("maxx") double maxx,
            @Param("maxy") double maxy,
            @Param("tolerance") double tolerance
    );

    @Query(value = """
    SELECT 
      in_roof_id,
      shape_leng,
      shape_area,
      rating,
      roof_type,
      ST_AsGeoJSON(geom) AS geom
    FROM intensive_rooftop
    WHERE ST_Intersects(
      geom,
      ST_MakeEnvelope(:minx, :miny, :maxx, :maxy, 4326)
    )
      AND (:ratings IS NULL OR rating = ANY (string_to_array(:ratings, ',')))
    """, nativeQuery = true)
    List<Map<String, Object>> findWithinBboxIntWithRating(
            @Param("minx") double minx,
            @Param("miny") double miny,
            @Param("maxx") double maxx,
            @Param("maxy") double maxy,
            @Param("ratings") String ratings
);

    @Query(value = """
        SELECT 
          in_roof_id,
          shape_leng,
          shape_area,
          rating,
          roof_type,
          ST_AsGeoJSON(geom) AS geom
        FROM intensive_rooftop
        WHERE in_roof_id = :id
        """,
            nativeQuery = true)
    List<Map<String, Object>> findAllIntByAreaByID(@Param("id") Integer id);

}
