package com.rooftop.api.repository;

import com.rooftop.api.entity.IntensivePlant;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface IntensivePlantRepo extends JpaRepository<IntensivePlant, Integer> {
}