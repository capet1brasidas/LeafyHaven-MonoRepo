package com.rooftop.api.entity;

import jakarta.persistence.*;
import lombok.Data;

@Entity
@Table(name = "extensive_plants") // 映射到 Extensive 表
@Data
public class ExtensivePlant {
    
    // ⚠️ 字段定义必须与 IntensivePlant.java 保持一致，只是表名不同！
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

    // Extensive 表特有的字段
    @Column(name = "image_url") 
    private String imageUrl;
}