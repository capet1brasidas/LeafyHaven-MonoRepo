package com.rooftop.api.service;

import com.rooftop.api.dto.PlantDTO;
// import com.rooftop.api.entity.ExtensivePlant;
// import com.rooftop.api.entity.IntensivePlant;
import com.rooftop.api.repository.ExtensivePlantRepo;
import com.rooftop.api.repository.IntensivePlantRepo;
import org.springframework.beans.factory.annotation.Autowired; 
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.stream.Collectors;

@Service
public class PlantService {

    @Autowired 
    private IntensivePlantRepo intensivePlantRepo;

    @Autowired
    private ExtensivePlantRepo extensivePlantRepo;

    /**
     * 获取所有 Intensive 植物数据并转换为 DTO
     */
    public List<PlantDTO> findAllIntensivePlants() {
        return intensivePlantRepo.findAll().stream()
                .map(PlantDTO::fromIntensiveEntity)
                .collect(Collectors.toList());
    }

    /**
     * 获取所有 Extensive 植物数据并转换为 DTO
     */
    public List<PlantDTO> findAllExtensivePlants() {
        return extensivePlantRepo.findAll().stream()
                .map(PlantDTO::fromExtensiveEntity)
                .collect(Collectors.toList());
    }
}