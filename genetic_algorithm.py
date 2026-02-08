"""
Genetic Algorithm implementation for portfolio optimization.
"""
import numpy as np
import random
from typing import List, Tuple, Callable
from dataclasses import dataclass


@dataclass
class Chromosome:
    """Represents a solution (signed line percentages for each policy)."""
    genes: np.ndarray  # Array of signed line percentages (0-1)
    fitness: float = 0.0
    
    def __post_init__(self):
        if self.fitness == 0.0:
            self.fitness = float('-inf')


class GeneticAlgorithm:
    """Genetic Algorithm optimizer for portfolio allocation."""
    
    def __init__(
        self,
        population_size: int = 100,
        generations: int = 100,
        mutation_rate: float = 0.1,
        crossover_rate: float = 0.8,
        elitism_count: int = 2,
        tournament_size: int = 5
    ):
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.elitism_count = elitism_count
        self.tournament_size = tournament_size
        self.population: List[Chromosome] = []
    
    def initialize_population(self, num_policies: int) -> List[Chromosome]:
        """Initialize random population of chromosomes."""
        population = []
        for _ in range(self.population_size):
            # Random signed line percentages between 0 and 1
            genes = np.random.uniform(0.0, 1.0, num_policies)
            population.append(Chromosome(genes=genes))
        return population
    
    def evaluate_fitness(
        self,
        chromosome: Chromosome,
        fitness_function: Callable[[np.ndarray], float]
    ) -> float:
        """Evaluate fitness of a chromosome."""
        return fitness_function(chromosome.genes)
    
    def tournament_selection(self) -> Chromosome:
        """Select a parent using tournament selection."""
        tournament = random.sample(self.population, self.tournament_size)
        return max(tournament, key=lambda x: x.fitness)
    
    def crossover(self, parent1: Chromosome, parent2: Chromosome) -> Tuple[Chromosome, Chromosome]:
        """Perform crossover between two parents."""
        if random.random() > self.crossover_rate:
            return parent1, parent2
        
        # Uniform crossover
        mask = np.random.random(len(parent1.genes)) < 0.5
        child1_genes = np.where(mask, parent1.genes, parent2.genes)
        child2_genes = np.where(mask, parent2.genes, parent1.genes)
        
        return Chromosome(genes=child1_genes), Chromosome(genes=child2_genes)
    
    def mutate(self, chromosome: Chromosome, mutation_strength: float = 0.1) -> Chromosome:
        """Mutate a chromosome."""
        if random.random() > self.mutation_rate:
            return chromosome
        
        # Gaussian mutation
        mutation = np.random.normal(0, mutation_strength, len(chromosome.genes))
        new_genes = chromosome.genes + mutation
        
        # Clamp to [0, 1]
        new_genes = np.clip(new_genes, 0.0, 1.0)
        
        return Chromosome(genes=new_genes)
    
    def evolve(
        self,
        fitness_function: Callable[[np.ndarray], float],
        num_policies: int,
        constraint_checker: Callable[[np.ndarray], bool] = None
    ) -> Tuple[Chromosome, List[float]]:
        """
        Run the genetic algorithm evolution.
        
        Args:
            fitness_function: Function that evaluates fitness of a solution
            num_policies: Number of policies in the portfolio
            constraint_checker: Optional function to check if solution satisfies constraints
        
        Returns:
            Best chromosome and fitness history
        """
        # Initialize population
        self.population = self.initialize_population(num_policies)
        
        # Evaluate initial population
        for chromosome in self.population:
            if constraint_checker is None or constraint_checker(chromosome.genes):
                chromosome.fitness = self.evaluate_fitness(chromosome, fitness_function)
            else:
                chromosome.fitness = float('-inf')  # Penalize invalid solutions
        
        fitness_history = []
        
        for generation in range(self.generations):
            # Sort by fitness
            self.population.sort(key=lambda x: x.fitness, reverse=True)
            
            # Track best fitness
            best_fitness = self.population[0].fitness
            fitness_history.append(best_fitness)
            
            # Create new population
            new_population = []
            
            # Elitism: keep best individuals
            for i in range(self.elitism_count):
                new_population.append(Chromosome(genes=self.population[i].genes.copy()))
            
            # Generate offspring
            while len(new_population) < self.population_size:
                # Selection
                parent1 = self.tournament_selection()
                parent2 = self.tournament_selection()
                
                # Crossover
                child1, child2 = self.crossover(parent1, parent2)
                
                # Mutation
                child1 = self.mutate(child1)
                child2 = self.mutate(child2)
                
                # Evaluate fitness
                if constraint_checker is None or constraint_checker(child1.genes):
                    child1.fitness = self.evaluate_fitness(child1, fitness_function)
                else:
                    child1.fitness = float('-inf')
                
                if constraint_checker is None or constraint_checker(child2.genes):
                    child2.fitness = self.evaluate_fitness(child2, fitness_function)
                else:
                    child2.fitness = float('-inf')
                
                new_population.extend([child1, child2])
            
            # Trim to population size
            self.population = new_population[:self.population_size]
        
        # Return best solution
        self.population.sort(key=lambda x: x.fitness, reverse=True)
        return self.population[0], fitness_history
