package com.rooftop.api.entity;

import jakarta.persistence.*;
import lombok.Data;

@Entity
@Table(name = "intensive_plants")
@Data
public class IntensivePlant {
    
    @Id
    @Column(name = "plant_no")
    private Integer id; 

    @Column(name = "scientific_name")
    private String scientificName; 

    @Column(name = "common_name")
    private String commonName; 
    
    @Column(name = "regions")
    private String regions;

    @Column(name = "height_max_m")
    private Float heightMaxM; 
    
    @Column(name = "growth_form")
    private String growthForm; 
    
    @Column(name = "position")
    private String position; 
    
    @Column(name = "watering")
    private String watering; 

    @Column(name = "uses")
    private String uses; 
    
    @Column(name = "propagation")
    private String propagation; 
    
    @Column(name = "growth_rate")
    private String growthRate; 

    @Column(name = "image_url_1") 
    private String imageUrl; 
}