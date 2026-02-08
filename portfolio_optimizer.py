"""
Portfolio optimization engine using genetic algorithm.
"""
import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from genetic_algorithm import GeneticAlgorithm, Chromosome


@dataclass
class Policy:
    """Represents an insurance policy."""
    id: str
    name: str
    current_premium: float
    current_coverage: float
    current_signed_line: float  # Current signed line percentage (0-1)
    market_expected_loss: float  # Market expected loss amount
    market_estimated_premium: float  # Market estimated premium
    min_signed_line: float = 0.0  # Minimum signed line percentage
    max_signed_line: float = 1.0  # Maximum signed line percentage
    
    def calculate_loss_ratio(self, signed_line: float) -> float:
        """Calculate loss ratio for a given signed line."""
        if self.market_estimated_premium == 0:
            return 0.0
        return (self.market_expected_loss / self.market_estimated_premium) * signed_line


@dataclass
class OptimizationConstraints:
    """Constraints for portfolio optimization."""
    min_total_premium: float
    max_total_premium: float
    max_total_coverage: float
    min_policies_count: Optional[int] = None
    max_policies_count: Optional[int] = None


@dataclass
class OptimizationResult:
    """Result of portfolio optimization."""
    renewals: Dict[str, bool]  # Policy ID -> whether to renew
    signed_lines: Dict[str, float]  # Policy ID -> signed line percentage (0 if not renewing)
    total_premium: float
    total_coverage: float
    total_loss: float  # Total expected loss
    fitness_score: float
    fitness_history: List[float]
    constraint_violations: List[str]


class PortfolioOptimizer:
    """Optimizes insurance portfolio using genetic algorithm."""
    
    def __init__(
        self,
        policies: List[Policy],
        constraints: OptimizationConstraints,
        population_size: int = 100,
        generations: int = 100,
        mutation_rate: float = 0.1,
        crossover_rate: float = 0.8
    ):
        self.policies = policies
        self.constraints = constraints
        self.ga = GeneticAlgorithm(
            population_size=population_size,
            generations=generations,
            mutation_rate=mutation_rate,
            crossover_rate=crossover_rate
        )
    
    def calculate_total_premium(self, signed_lines: np.ndarray) -> float:
        """Calculate total premium for given signed lines."""
        total = 0.0
        for i, policy in enumerate(self.policies):
            total += policy.current_premium * signed_lines[i]
        return total
    
    def calculate_total_coverage(self, signed_lines: np.ndarray) -> float:
        """Calculate total coverage for given signed lines."""
        total = 0.0
        for i, policy in enumerate(self.policies):
            total += policy.current_coverage * signed_lines[i]
        return total
    
    def calculate_total_loss(self, signed_lines: np.ndarray) -> float:
        """Calculate total expected loss for given signed lines."""
        total = 0.0
        for i, policy in enumerate(self.policies):
            if signed_lines[i] > 0.01:  # Only count if renewing
                total += policy.calculate_loss_ratio(signed_lines[i]) * policy.current_premium
        return total
    
    def check_constraints(self, signed_lines: np.ndarray) -> Tuple[bool, List[str]]:
        """
        Check if solution satisfies all constraints.
        Returns (is_valid, list_of_violations)
        """
        violations = []
        
        # Check policy-level constraints
        for i, policy in enumerate(self.policies):
            if signed_lines[i] < policy.min_signed_line:
                violations.append(f"Policy {policy.id}: signed line {signed_lines[i]:.2%} below minimum {policy.min_signed_line:.2%}")
            if signed_lines[i] > policy.max_signed_line:
                violations.append(f"Policy {policy.id}: signed line {signed_lines[i]:.2%} above maximum {policy.max_signed_line:.2%}")
        
        # Check total premium constraints
        total_premium = self.calculate_total_premium(signed_lines)
        if total_premium < self.constraints.min_total_premium:
            violations.append(f"Total premium {total_premium:,.2f} below minimum {self.constraints.min_total_premium:,.2f}")
        if total_premium > self.constraints.max_total_premium:
            violations.append(f"Total premium {total_premium:,.2f} above maximum {self.constraints.max_total_premium:,.2f}")
        
        # Check total coverage constraint
        total_coverage = self.calculate_total_coverage(signed_lines)
        if total_coverage > self.constraints.max_total_coverage:
            violations.append(f"Total coverage {total_coverage:,.2f} above maximum {self.constraints.max_total_coverage:,.2f}")
        
        # Check policy count constraints
        active_policies = np.sum(signed_lines > 0.01)  # Policies with >1% signed line
        if self.constraints.min_policies_count and active_policies < self.constraints.min_policies_count:
            violations.append(f"Active policies {active_policies} below minimum {self.constraints.min_policies_count}")
        if self.constraints.max_policies_count and active_policies > self.constraints.max_policies_count:
            violations.append(f"Active policies {active_policies} above maximum {self.constraints.max_policies_count}")
        
        return len(violations) == 0, violations
    
    def fitness_function(self, signed_lines: np.ndarray) -> float:
        """
        Calculate fitness of a solution.
        Higher fitness is better (we minimize loss, so fitness = -loss).
        """
        # Calculate total expected loss
        total_loss = self.calculate_total_loss(signed_lines)
        
        # Convert to fitness (negative loss, so higher is better)
        # Scale by total premium to normalize
        total_premium = self.calculate_total_premium(signed_lines)
        if total_premium == 0:
            return float('-inf')
        
        # Loss ratio (lower is better)
        loss_ratio = total_loss / total_premium if total_premium > 0 else float('inf')
        
        # Fitness is negative loss ratio (so higher fitness = lower loss)
        fitness = -loss_ratio
        
        # Penalize constraint violations heavily
        is_valid, violations = self.check_constraints(signed_lines)
        if not is_valid:
            # Heavy penalty for constraint violations
            penalty = len(violations) * 1000.0
            fitness -= penalty
        
        return fitness
    
    def optimize(self) -> OptimizationResult:
        """Run optimization and return best solution."""
        num_policies = len(self.policies)
        
        # Constraint checker function
        def constraint_checker(signed_lines: np.ndarray) -> bool:
            is_valid, _ = self.check_constraints(signed_lines)
            return is_valid
        
        # Run genetic algorithm
        best_chromosome, fitness_history = self.ga.evolve(
            fitness_function=self.fitness_function,
            num_policies=num_policies,
            constraint_checker=constraint_checker
        )
        
        # Build result
        renewals_dict = {}
        signed_lines_dict = {}
        
        for i, policy in enumerate(self.policies):
            signed_line = float(best_chromosome.genes[i])
            renewals_dict[policy.id] = signed_line > 0.01  # Renew if signed line > 1%
            signed_lines_dict[policy.id] = signed_line if signed_line > 0.01 else 0.0
        
        total_premium = self.calculate_total_premium(best_chromosome.genes)
        total_coverage = self.calculate_total_coverage(best_chromosome.genes)
        total_loss = self.calculate_total_loss(best_chromosome.genes)
        _, violations = self.check_constraints(best_chromosome.genes)
        
        return OptimizationResult(
            renewals=renewals_dict,
            signed_lines=signed_lines_dict,
            total_premium=total_premium,
            total_coverage=total_coverage,
            total_loss=total_loss,
            fitness_score=best_chromosome.fitness,
            fitness_history=fitness_history,
            constraint_violations=violations
        )
