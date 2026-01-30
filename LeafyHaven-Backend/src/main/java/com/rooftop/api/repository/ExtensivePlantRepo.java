package com.rooftop.api.repository;

import com.rooftop.api.entity.ExtensivePlant;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

@Repository
public interface ExtensivePlantRepo extends JpaRepository<ExtensivePlant, Integer> {
}