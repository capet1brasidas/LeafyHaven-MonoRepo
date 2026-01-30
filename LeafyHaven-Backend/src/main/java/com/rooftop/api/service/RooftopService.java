package com.rooftop.api.service;

import com.rooftop.api.entity.RooftopExt;
import com.rooftop.api.repository.RooftopExtRepo;
import com.rooftop.api.repository.RooftopIntRepo;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Map;

@Service
public class RooftopService {
    @Autowired
    private RooftopExtRepo rooftopExtRepo;
    @Autowired
    private RooftopIntRepo rooftopIntRepo;

    public List<RooftopExt> findAll(){
        return rooftopExtRepo.findAll();
    }

    public RooftopExt getById(Integer id) {
        return rooftopExtRepo.findById(id).orElse(null);
    }

    public  List<Map<String, Object>> findExtAreaByID(Integer id){
        return rooftopExtRepo.findAllExtByAreaByID(id);
    }

    public  List<Map<String, Object>> findIntAreaByID(Integer id){
        return rooftopIntRepo.findAllIntByAreaByID(id);
    }

    public List<Map<String, Object>> findAllExtByArea(double minx, double miny, double maxx, double maxy){
        return rooftopExtRepo.findWithinBboxExt(minx, miny, maxx, maxy);
    }

    public List<Map<String, Object>> findAllIntByArea(double minx, double miny, double maxx, double maxy){
        return rooftopIntRepo.findWithinBboxInt(minx, miny, maxx, maxy);
    }

    public List<Map<String, Object>> findAllExtByLargeArea(
            double minx, double miny, double maxx, double maxy, Double tolerance) {
        return rooftopExtRepo.findWithinBboxExtSimplified(minx, miny, maxx, maxy,tolerance);
    }

    public List<Map<String, Object>> findAllIntByLargeArea(
            double minx, double miny, double maxx, double maxy, Double tolerance) {
        return rooftopIntRepo.findWithinBboxIntSimplified(minx, miny, maxx, maxy,tolerance);
    }

    public List<Map<String, Object>> findAllExtByAreaWithRating(
            double minx, double miny, double maxx, double maxy, String ratings){
        return rooftopExtRepo.findWithinBboxExtWithRating(minx, miny, maxx, maxy, ratings);
    }

    public List<Map<String, Object>> findAllIntByAreaWithRating(
            double minx, double miny, double maxx, double maxy, String ratings){
        return rooftopIntRepo.findWithinBboxIntWithRating(minx, miny, maxx, maxy, ratings);
    }

    public List<Map<String, Object>> findDetailWithBuildingFootprint(Integer id){
        return rooftopExtRepo.findBuildingDetail(id);
    }

    public List<Map<String, Object>> findDetailWithBuildingFootprintInt(Integer id){
        return rooftopExtRepo.findBuildingForIntRoof(id);
    }




}
