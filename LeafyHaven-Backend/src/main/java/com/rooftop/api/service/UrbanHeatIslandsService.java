package com.rooftop.api.service;

import com.rooftop.api.repository.UrbanHeatIslandsRepo;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.cache.annotation.Cacheable;

import java.util.List;
import java.util.Map;

@Service
public class UrbanHeatIslandsService {
    @Autowired
    private UrbanHeatIslandsRepo uhiRepo;

    @Cacheable(value = "uhi-all", key = "'all'")
    public List<Map<String, Object>> findAll() {
        return uhiRepo.findAllAsGeoJsonSimplified();
    }

    @Cacheable(value = "uhi-bounds", 
               key = "#minLat + '_' + #maxLat + '_' + #minLng + '_' + #maxLng + '_' + #zoom")
    public List<Map<String, Object>> findByBounds(
            double minLat, 
            double maxLat, 
            double minLng, 
            double maxLng,
            Integer zoom) {
        
        // 根据缩放级别调整简化程度
        double tolerance;
        if (zoom == null || zoom >= 15) {
            tolerance = 0.00001;  // 高精度
        } else if (zoom >= 13) {
            tolerance = 0.0001;   // 中等精度
        } else {
            tolerance = 0.001;    // 低精度
        }
        
        return uhiRepo.findByBounds(minLat, maxLat, minLng, maxLng, tolerance);
    }
}