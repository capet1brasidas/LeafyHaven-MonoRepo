package com.rooftop.api.dto;

import com.rooftop.api.entity.ExtensivePlant;
import com.rooftop.api.entity.IntensivePlant;
import lombok.Data;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.stream.Collectors;

@Data
public class PlantDTO {
    private Integer id;
    private String commonName;
    private String scientificName;
    private String type;
    private String sunExposure;
    private String waterNeeds;
    private String image;
    private String description;
    private List<String> benefits;
    private String maintenance;
    private String climate;
    private boolean suitableForRoof;
    private boolean lowMaintenance;
    private boolean providesShade;
    private boolean airPurifying;

    private static void mapCommonFields(PlantDTO dto, Integer id, String scientificName, String commonName, String growthForm, Float heightMaxM, String position, String watering, String regions, String uses, String propagation, String growthRate) {
        
        dto.setId(id);
        dto.setCommonName(commonName);
        dto.setScientificName(scientificName);
        
        // 映射：数据库字段到 DTO 字段
        dto.setSunExposure(position);
        dto.setWaterNeeds(watering); 
        dto.setClimate(regions);
        
        // Type 转换逻辑 (根据 growth_form)
        String form = growthForm != null ? growthForm.toLowerCase(Locale.ROOT) : "";
        dto.setType(form.contains("shrub") || form.contains("tree") ? "shrub" : "flower");

        // Maintenance (根据 propagation)
        dto.setMaintenance(propagation != null && !propagation.trim().isEmpty() 
                           ? propagation 
                           : "General care and pruning.");

        // Benefits (根据 uses)
        if (uses != null && !uses.trim().isEmpty()) {
            dto.setBenefits(Arrays.asList(uses.split(",")).stream().map(String::trim).collect(Collectors.toList()));
        } else {
            dto.setBenefits(List.of("Ornamental", "Attracts Wildlife")); 
        }
        
        // 业务逻辑判断
        float maxHeight = heightMaxM != null ? heightMaxM : 0.0f;
        String rate = growthRate != null ? growthRate.toLowerCase(Locale.ROOT) : "";
        
        dto.setSuitableForRoof(maxHeight < 3.0f && !form.contains("tree"));
        dto.setProvidesShade(maxHeight >= 3.0f);
        dto.setLowMaintenance(rate.contains("low") || rate.contains("moderate"));

        // 默认值和构造字段
        dto.setAirPurifying(true); 
        dto.setDescription(
            "The " + dto.getCommonName() + " (" + dto.getScientificName() + 
            ") is a versatile " + form + " native to " + dto.getClimate() + "."
        );
    }
    
    /**
     * 转换方法 1: 从 IntensivePlant 实体转换
     */
    public static PlantDTO fromIntensiveEntity(IntensivePlant entity) {
        PlantDTO dto = new PlantDTO();
        
        mapCommonFields(
            dto,
            entity.getId(), entity.getScientificName(), entity.getCommonName(), entity.getGrowthForm(),
            entity.getHeightMaxM(), entity.getPosition(), entity.getWatering(), entity.getRegions(), // ⚠️ 确保这里调用了 getRegions()
            entity.getUses(), entity.getPropagation(), entity.getGrowthRate()
        );
        
        // 映射 Intensive 表的图片字段
        dto.setImage(entity.getImageUrl());

        return dto;
    }

    /**
     * 转换方法 2: 从 ExtensivePlant 实体转换
     */
    public static PlantDTO fromExtensiveEntity(ExtensivePlant entity) {
        PlantDTO dto = new PlantDTO();
        
        mapCommonFields(
            dto,
            entity.getId(), entity.getScientificName(), entity.getCommonName(), entity.getGrowthForm(),
            entity.getHeightMaxM(), entity.getPosition(), entity.getWatering(), entity.getRegions(), // ⚠️ 确保这里调用了 getRegions()
            entity.getUses(), entity.getPropagation(), entity.getGrowthRate()
        );
        
        // 映射 Extensive 表的图片字段
        dto.setImage(entity.getImageUrl());

        return dto;
    }
}