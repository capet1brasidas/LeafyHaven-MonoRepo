package com.rooftop.api.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import lombok.Getter;
import lombok.Setter;
import org.locationtech.jts.geom.MultiPolygon;

@Entity
@Table(name = "urban_heat_islands")
@Getter
@Setter
public class UrbanHeatIslands {
    @Id
    @Column(name = "uhi_id")
    private String uhiId;

    @Column(columnDefinition = "geometry(multipolygon, 4326)")
    private MultiPolygon geometry;

    @Column(name = "unhi_index")
    private Double unhiIndex;
    // Add other fields you need for analysis
    @Column(name = "percent_any_veg")
    private Double percentAnyVeg;
}