"""
Test script for portfolio optimizer with synthetic data.
"""
from portfolio_optimizer import PortfolioOptimizer
from synthetic_data_generator import generate_synthetic_policies, get_default_constraints


def test_optimization(num_policies: int = 1000):
    """Test the portfolio optimization with synthetic data."""
    print("=" * 80)
    print("Insurance Portfolio Optimization Test")
    print("=" * 80)
    
    print(f"\nGenerating {num_policies} synthetic policies...")
    policies = generate_synthetic_policies(num_policies, seed=42)
    constraints = get_default_constraints(policies)
    
    print(f"\nOptimizing portfolio with {len(policies)} policies...")
    print(f"Constraints:")
    print(f"  - Min Total Premium: ${constraints.min_total_premium:,.2f}")
    print(f"  - Max Total Premium: ${constraints.max_total_premium:,.2f}")
    print(f"  - Max Total Coverage: ${constraints.max_total_coverage:,.2f}")
    print(f"  - Min Policies: {constraints.min_policies_count}")
    print(f"  - Max Policies: {constraints.max_policies_count}")
    
    # Calculate current portfolio stats
    current_premium = sum(p.current_premium * p.current_signed_line for p in policies)
    current_coverage = sum(p.current_coverage * p.current_signed_line for p in policies)
    current_loss = sum(
        p.calculate_loss_ratio(p.current_signed_line) * p.current_premium 
        for p in policies if p.current_signed_line > 0.01
    )
    
    print(f"\nCurrent Portfolio:")
    print(f"  - Total Premium: ${current_premium:,.2f}")
    print(f"  - Total Coverage: ${current_coverage:,.2f}")
    print(f"  - Total Loss: ${current_loss:,.2f}")
    print(f"  - Loss Ratio: {(current_loss/current_premium*100):.2f}%" if current_premium > 0 else "  - Loss Ratio: N/A")
    
    # Create optimizer
    optimizer = PortfolioOptimizer(
        policies=policies,
        constraints=constraints,
        population_size=50,  # Smaller for faster testing
        generations=50,
        mutation_rate=0.1,
        crossover_rate=0.8
    )
    
    # Run optimization
    print("\nRunning genetic algorithm optimization...")
    result = optimizer.optimize()
    
    # Display results
    print("\n" + "=" * 80)
    print("Optimization Results")
    print("=" * 80)
    
    print(f"\nFitness Score: {result.fitness_score:.4f}")
    print(f"Total Premium: ${result.total_premium:,.2f}")
    print(f"Total Coverage: ${result.total_coverage:,.2f}")
    print(f"Total Expected Loss: ${result.total_loss:,.2f}")
    print(f"Loss Ratio: {(result.total_loss/result.total_premium*100):.2f}%" if result.total_premium > 0 else "Loss Ratio: N/A")
    
    renewals = sum(1 for r in result.renewals.values() if r)
    print(f"Policies to Renew: {renewals} out of {len(policies)}")
    print(f"Solution Valid: {len(result.constraint_violations) == 0}")
    
    if result.constraint_violations:
        print("\n⚠ Constraint Violations:")
        for violation in result.constraint_violations:
            print(f"  - {violation}")
    
    print("\n" + "-" * 80)
    print("Top 20 Renewal Decisions & Signed Line Allocations")
    print("-" * 80)
    print(f"{'Renew?':<8} {'Policy ID':<12} {'Name':<30} {'Current':<10} {'Target':<10} {'Premium':<15} {'Loss':<15}")
    print("-" * 80)
    
    # Show top policies by premium
    sorted_policies = sorted(
        [(p, result.renewals.get(p.id, False), result.signed_lines.get(p.id, 0)) 
         for p in policies],
        key=lambda x: x[0].current_premium,
        reverse=True
    )
    
    for policy, renew, signed_line in sorted_policies[:20]:
        allocated_premium = policy.current_premium * signed_line
        loss_ratio = policy.calculate_loss_ratio(signed_line)
        expected_loss = loss_ratio * policy.current_premium
        print(f"{'YES' if renew else 'NO':<8} {policy.id:<12} {policy.name[:29]:<30} "
              f"{policy.current_signed_line:>9.2%} {signed_line:>9.2%} "
              f"${allocated_premium:>13,.2f} ${expected_loss:>13,.2f}")
    
    print("\n" + "=" * 80)
    print("Test completed!")
    print("=" * 80)


if __name__ == "__main__":
    import sys
    num_policies = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    test_optimization(num_policies)
