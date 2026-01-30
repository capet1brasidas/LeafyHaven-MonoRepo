package com.rooftop.api.controller;

import com.rooftop.api.service.UrbanHeatIslandsService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.CacheControl;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;
import java.util.concurrent.TimeUnit;

@RestController
@RequestMapping("/api/uhi")
@CrossOrigin(origins = "*")
public class UrbanHeatIslandsController {
    @Autowired
    private UrbanHeatIslandsService uhiService;

    @GetMapping("/all")
    public ResponseEntity<List<Map<String, Object>>> findAll() {
        List<Map<String, Object>> data = uhiService.findAll();
        
        return ResponseEntity.ok()
                .cacheControl(CacheControl.maxAge(1, TimeUnit.HOURS))
                .body(data);
    }

    @GetMapping("/by-bounds")
    public ResponseEntity<List<Map<String, Object>>> findByBounds(
            @RequestParam double minLat,
            @RequestParam double maxLat,
            @RequestParam double minLng,
            @RequestParam double maxLng,
            @RequestParam(required = false) Integer zoom) {
        
        List<Map<String, Object>> data = uhiService.findByBounds(
            minLat, maxLat, minLng, maxLng, zoom
        );
        
        return ResponseEntity.ok()
                .cacheControl(CacheControl.maxAge(30, TimeUnit.MINUTES))
                .body(data);
    }
}