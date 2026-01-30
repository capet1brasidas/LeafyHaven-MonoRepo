package com.rooftop.api.controller;

import com.rooftop.api.dto.PlantDTO; 
import com.rooftop.api.service.PlantService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/plants") 
@CrossOrigin(origins = "*") 
public class PlantController {
    
    @Autowired 
    private PlantService plantService;

    // 接口 1: 获取 Intensive 植物列表
    @GetMapping("/intensive") // GET /api/plants/intensive
    public List<PlantDTO> getIntensivePlants() {
        return plantService.findAllIntensivePlants();
    }
    
    // 接口 2: 获取 Extensive 植物列表
    @GetMapping("/extensive") // GET /api/plants/extensive
    public List<PlantDTO> getExtensivePlants() {
        return plantService.findAllExtensivePlants();
    }
}