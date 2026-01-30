package com.rooftop.api.controller;

import com.rooftop.api.entity.RooftopExt;
import com.rooftop.api.service.RooftopService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/rooftop")
@CrossOrigin(origins = "*")
public class RooftopController {
    @Autowired
    private RooftopService rooftopService;

    @GetMapping("/all")
    public List<RooftopExt> findAll(){
        return rooftopService.findAll();
    }

    @GetMapping("/health")
    public String health(){
        return "instance running good";
    }

    @GetMapping("/{id}")
    public RooftopExt findById(@PathVariable Integer id) {
        return rooftopService.getById(id);
    }

    @GetMapping("/detail/{id}")
    public List<Map<String, Object>> findDetailById(@PathVariable Integer id) {
        return rooftopService.findDetailWithBuildingFootprint(id);
    }
    @GetMapping("/detail/int/{id}")
    public List<Map<String, Object>> findDetailByIdInt(@PathVariable Integer id) {
        return rooftopService.findDetailWithBuildingFootprintInt(id);
    }

    @GetMapping("/geom/{id}")
    public List<Map<String, Object>> findGeomById(@PathVariable Integer id) {
        return rooftopService.findExtAreaByID(id);
    }

    @GetMapping("/geom/int/{id}")
    public List<Map<String, Object>> findGeomByIdInt(@PathVariable Integer id) {
        return rooftopService.findIntAreaByID(id);
    }

    @GetMapping("/ext/area")
    public List<Map<String, Object>> findByAreaExt(
            @RequestParam double minx,
            @RequestParam double miny,
            @RequestParam double maxx,
            @RequestParam double maxy,
            @RequestParam(name = "ratings", required = false) String ratings
    ) {
        if (ratings == null || ratings.isBlank()) {
            return rooftopService.findAllExtByArea(minx, miny, maxx, maxy);
        }
        return rooftopService.findAllExtByArea(minx, miny, maxx, maxy);
    }

    @GetMapping("/ext/large")
    public List<Map<String, Object>> findByLargeAreaExt(
            @RequestParam double minx,
            @RequestParam double miny,
            @RequestParam double maxx,
            @RequestParam double maxy,
            @RequestParam(name = "tolerance", required = false , defaultValue = "10") Double tolerance
    ) {
        return rooftopService.findAllExtByLargeArea(minx, miny, maxx, maxy,tolerance);
    }





    @GetMapping("/int/area")
    public List<Map<String, Object>> findByAreaInt(
            @RequestParam double minx,
            @RequestParam double miny,
            @RequestParam double maxx,
            @RequestParam double maxy,
            @RequestParam(name = "ratings", required = false) String ratings
    ) {
        if (ratings == null || ratings.isBlank()) {
            return rooftopService.findAllIntByArea(minx, miny, maxx, maxy);
    }
        return rooftopService.findAllIntByArea(minx, miny, maxx, maxy);
    }

    @GetMapping("/int/large")
    public List<Map<String, Object>> findByLargeAreaInt(
            @RequestParam double minx,
            @RequestParam double miny,
            @RequestParam double maxx,
            @RequestParam double maxy,
            @RequestParam(name = "tolerance", required = false , defaultValue = "10") Double tolerance
    ) {
        return rooftopService.findAllIntByLargeArea(minx, miny, maxx, maxy,tolerance);
    }

}
