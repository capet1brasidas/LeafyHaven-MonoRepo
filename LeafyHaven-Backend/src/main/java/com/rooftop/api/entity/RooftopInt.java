package com.rooftop.api.entity;

import com.fasterxml.jackson.annotation.JsonIgnore;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import org.locationtech.jts.geom.MultiPolygon;

@Data
@AllArgsConstructor
@NoArgsConstructor
@Entity
@Table(name = "intensive_rooftop")
public class RooftopInt {
    @Id
    @Column(name = "in_roof_id")
    private Integer roofId;

    @Column(name = "shape_leng")
    private double length;

    @Column(name = "shape_area")
    private double area;

    @Column(name = "rating")
    private String rating;

    @Column(name = "roof_type")
    private String roofType;

    // 👇 geom 字段
    @JsonIgnore
    @Column(columnDefinition = "geometry(MultiPolygon,4326)")
    private MultiPolygon geom;



}
