"""
Synthetic data generator for insurance policies.
Generates 1,000 realistic insurance policy records and saves to CSV.
"""
import numpy as np
import pandas as pd
from typing import List
from portfolio_optimizer import Policy

# Policy type templates for realistic names
POLICY_TYPES = [
    "Commercial Property",
    "General Liability",
    "Workers Compensation",
    "Cyber Liability",
    "Directors & Officers",
    "Product Liability",
    "Marine Cargo",
    "Professional Liability",
    "Auto Liability",
    "Umbrella Coverage",
    "Errors & Omissions",
    "Employment Practices",
    "Environmental Liability",
    "Fiduciary Liability",
    "Crime Insurance"
]

INDUSTRY_TYPES = [
    "Manufacturing",
    "Technology",
    "Healthcare",
    "Construction",
    "Retail",
    "Financial Services",
    "Real Estate",
    "Transportation",
    "Energy",
    "Hospitality",
    "Education",
    "Professional Services"
]


def generate_synthetic_policies(num_policies: int = 1000, seed: int = 42) -> List[Policy]:
    """
    Generate synthetic insurance policies.
    
    Args:
        num_policies: Number of policies to generate
        seed: Random seed for reproducibility
    
    Returns:
        List of Policy objects
    """
    np.random.seed(seed)
    policies = []
    
    for i in range(num_policies):
        policy_id = f"POL-{i+1:06d}"
        
        # Generate policy name
        policy_type = np.random.choice(POLICY_TYPES)
        industry = np.random.choice(INDUSTRY_TYPES)
        name = f"{policy_type} - {industry}"
        
        # Generate premium (log-normal distribution, typical range: $10K - $500K)
        # Mean around $75K, std around $50K
        premium_log_mean = np.log(7500)
        premium_log_std = 0.8
        current_premium = int(np.exp(np.random.normal(premium_log_mean, premium_log_std)))
        current_premium = np.clip(current_premium, 10000, 500000)
        
        # Generate coverage (typically 10-50x premium)
        coverage_multiplier = int(np.random.uniform(10, 50))
        current_coverage = current_premium * coverage_multiplier
        
        # Generate current signed line (0.1 to 1.0, with some at 0)
        # 80% chance of having a signed line > 0
        if np.random.random() < 0.8:
            current_signed_line = round(np.random.uniform(0.1, 1.0),4)
        else:
            current_signed_line = 0.0
        
        # Generate market estimated premium (can be different from current)
        # Typically within ±30% of current premium
        premium_variation = np.random.uniform(0.7, 1.3)
        market_estimated_premium = int(current_premium * premium_variation)
        
        # Generate market expected loss
        # Loss ratio typically ranges from 0.3 to 0.9 (30% to 90%)
        # Some policies have very high loss ratios (bad risks)
        if np.random.random() < 0.15:  # 15% are high-risk
            loss_ratio = np.random.uniform(0.7, 1.2)  # High loss ratio
        else:
            loss_ratio = np.random.uniform(0.3, 0.7)  # Normal loss ratio
        
        market_expected_loss = int(market_estimated_premium * loss_ratio)
        
        # Generate min/max signed line constraints
        # Most policies allow 0-100%, some have restrictions
        if np.random.random() < 0.2:  # 20% have min constraints
            min_signed_line = round(np.random.uniform(0.0, 0.3),4)
        else:
            min_signed_line = 0.0
        
        if np.random.random() < 0.15:  # 15% have max constraints
            max_signed_line = round(np.random.uniform(0.5, 1.0),4)
        else:
            max_signed_line = 1.0
        
        # Ensure min <= max
        if min_signed_line > max_signed_line:
            min_signed_line, max_signed_line = max_signed_line, min_signed_line
        
        policy = Policy(
            id=policy_id,
            name=name,
            current_premium=float(current_premium),
            current_coverage=float(current_coverage),
            current_signed_line=float(current_signed_line),
            market_expected_loss=float(market_expected_loss),
            market_estimated_premium=float(market_estimated_premium),
            min_signed_line=float(min_signed_line),
            max_signed_line=float(max_signed_line)
        )
        
        policies.append(policy)
    
    return policies


def save_policies_to_csv(policies: List[Policy], filename: str = "portfolio_data.csv"):
    """
    Save policies to CSV file.
    
    Args:
        policies: List of Policy objects
        filename: Output CSV filename
    """
    data = {
        'id': [p.id for p in policies],
        'name': [p.name for p in policies],
        'current_premium': [p.current_premium for p in policies],
        'current_coverage': [p.current_coverage for p in policies],
        'current_signed_line': [p.current_signed_line for p in policies],
        'market_expected_loss': [p.market_expected_loss for p in policies],
        'market_estimated_premium': [p.market_estimated_premium for p in policies],
        'min_signed_line': [p.min_signed_line for p in policies],
        'max_signed_line': [p.max_signed_line for p in policies]
    }
    df = pd.DataFrame(data)
    df.to_csv(filename, index=False)
    return filename


def load_policies_from_csv(filename: str = "portfolio_data.csv") -> List[Policy]:
    """
    Load policies from CSV file.
    
    Args:
        filename: Input CSV filename
    
    Returns:
        List of Policy objects
    """
    df = pd.read_csv(filename)
    policies = []
    
    for _, row in df.iterrows():
        policy = Policy(
            id=str(row['id']),
            name=str(row['name']),
            current_premium=float(row['current_premium']),
            current_coverage=float(row['current_coverage']),
            current_signed_line=float(row['current_signed_line']),
            market_expected_loss=float(row['market_expected_loss']),
            market_estimated_premium=float(row['market_estimated_premium']),
            min_signed_line=float(row.get('min_signed_line', 0.0)),
            max_signed_line=float(row.get('max_signed_line', 1.0))
        )
        policies.append(policy)
    
    return policies


def save_optimization_results_to_csv(
    policies: List[Policy],
    renewals: dict,
    signed_lines: dict,
    filename: str = "optimized_portfolio.csv"
):
    """
    Save optimization results to CSV file.
    
    Args:
        policies: List of Policy objects
        renewals: Dict mapping policy ID to renewal decision (bool)
        signed_lines: Dict mapping policy ID to signed line percentage
        filename: Output CSV filename
    """
    data = {
        'id': [p.id for p in policies],
        'name': [p.name for p in policies],
        'current_premium': [p.current_premium for p in policies],
        'current_coverage': [p.current_coverage for p in policies],
        'current_signed_line': [p.current_signed_line for p in policies],
        'market_expected_loss': [p.market_expected_loss for p in policies],
        'market_estimated_premium': [p.market_estimated_premium for p in policies],
        'renew': [bool(renewals.get(p.id, False)) for p in policies],  # Ensure boolean
        'target_signed_line': [signed_lines.get(p.id, 0.0) for p in policies],
        'allocated_premium': [p.current_premium * signed_lines.get(p.id, 0.0) for p in policies],
        'expected_loss': [
            p.calculate_loss_ratio(signed_lines.get(p.id, 0.0)) * p.current_premium 
            for p in policies
        ],
        'loss_ratio': [
            p.calculate_loss_ratio(signed_lines.get(p.id, 0.0))
            for p in policies
        ]
    }
    df = pd.DataFrame(data)
    df.to_csv(filename, index=False)
    return filename


def get_default_constraints(policies: List[Policy]) -> 'OptimizationConstraints':
    """
    Generate default constraints based on the portfolio.
    
    Args:
        policies: List of policies
    
    Returns:
        OptimizationConstraints with reasonable defaults
    """
    from portfolio_optimizer import OptimizationConstraints
    
    # Calculate portfolio statistics
    total_current_premium = sum(p.current_premium * p.current_signed_line for p in policies)
    total_current_coverage = sum(p.current_coverage * p.current_signed_line for p in policies)
    
    # Set constraints based on current portfolio
    # Allow 50% reduction to 50% increase in premium
    min_total_premium = total_current_premium * 0.5
    max_total_premium = total_current_premium * 1.5
    max_total_coverage = total_current_coverage * 1.5
    
    return OptimizationConstraints(
        min_total_premium=float(min_total_premium),
        max_total_premium=float(max_total_premium),
        max_total_coverage=float(max_total_coverage),
        min_policies_count=None,
        max_policies_count=None
    )


if __name__ == "__main__":
    # Generate and save to CSV
    import sys
    num_policies = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    output_file = sys.argv[2] if len(sys.argv) > 2 else "portfolio_data.csv"
    
    print(f"Generating {num_policies} synthetic policies...")
    policies = generate_synthetic_policies(num_policies)
    
    print(f"\nSaving to {output_file}...")
    save_policies_to_csv(policies, output_file)
    
    print(f"\nGenerated {len(policies)} policies")
    print(f"Saved to {output_file}")
    
    # Calculate portfolio statistics
    total_premium = sum(p.current_premium * p.current_signed_line for p in policies)
    total_coverage = sum(p.current_coverage * p.current_signed_line for p in policies)
    total_loss = sum(p.calculate_loss_ratio(p.current_signed_line) * p.current_premium 
                     for p in policies if p.current_signed_line > 0.01)
    
    print(f"\nPortfolio Statistics:")
    print(f"Total Premium: ${total_premium:,.2f}")
    print(f"Total Coverage: ${total_coverage:,.2f}")
    print(f"Total Expected Loss: ${total_loss:,.2f}")
    print(f"Overall Loss Ratio: {total_loss/total_premium:.2%}" if total_premium > 0 else "N/A")
    print(f"Active Policies: {sum(1 for p in policies if p.current_signed_line > 0.01)}")
