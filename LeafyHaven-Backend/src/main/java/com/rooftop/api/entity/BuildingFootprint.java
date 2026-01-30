package com.rooftop.api.entity;

import com.fasterxml.jackson.annotation.JsonIgnore;
import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;
import org.hibernate.annotations.JdbcTypeCode;
import org.hibernate.type.SqlTypes;
import org.locationtech.jts.geom.MultiPolygon;
import org.locationtech.jts.geom.Point;

import java.time.LocalDate;

/**
 * Entity mapping to the `building_footprints` table (PostGIS).
 * Geometry columns use Hibernate Spatial (JTS).
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
@Entity
@Table(name = "building_footprints")
public class BuildingFootprint {

    @Id
    @Column(name = "building_id")
    private Long buildingId;

    @Column(name = "structure_id")
    private String structureId;

    /** Point representative of the footprint (SRID 4326). */
    @JsonIgnore
    @JdbcTypeCode(SqlTypes.GEOMETRY)
    @Column(name = "geo_point", columnDefinition = "geometry(Point,4326)")
    private Point geoPoint;

    /** Polygon/MultiPolygon geometry of the building footprint (SRID 4326). */
    @JsonIgnore
    @JdbcTypeCode(SqlTypes.GEOMETRY)
    @Column(name = "geometry", columnDefinition = "geometry(MultiPolygon,4326)")
    private MultiPolygon geometry;

    @Column(name = "footprint_type")
    private String footprintType;

    @Column(name = "roof_type")
    private String roofType;

    @Column(name = "footprint_max_elevation")
    private Double footprintMaxElevation;

    @Column(name = "footprint_min_elevation")
    private Double footprintMinElevation;

    @Column(name = "structure_max_elevation")
    private Double structureMaxElevation;

    @Column(name = "structure_min_elevation")
    private Double structureMinElevation;

    @Column(name = "footprint_extrusion")
    private Double footprintExtrusion;

    @Column(name = "structure_extrusion")
    private Double structureExtrusion;

    @Column(name = "date_captured")
    private LocalDate dateCaptured;

    // Optional textual columns sometimes present in the dataset
    @Column(name = "geo_point", updatable = false, insertable = false)
    private String geoPointText;

    @Column(name = "geo_shape")
    private String geoShape;
}
