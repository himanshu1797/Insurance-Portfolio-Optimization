"""
Sample data for testing the portfolio optimization tool.
"""
from portfolio_optimizer import Policy, OptimizationConstraints

# Sample policies for testing
SAMPLE_POLICIES = [
    Policy(
        id="POL-001",
        name="Commercial Property - High Value",
        current_premium=150000,
        current_coverage=5000000,
        risk_score=0.3,
        expected_return=0.20,
        min_signed_line=0.0,
        max_signed_line=1.0
    ),
    Policy(
        id="POL-002",
        name="General Liability - Manufacturing",
        current_premium=80000,
        current_coverage=2000000,
        risk_score=0.4,
        expected_return=0.18,
        min_signed_line=0.0,
        max_signed_line=1.0
    ),
    Policy(
        id="POL-003",
        name="Workers Compensation - Construction",
        current_premium=120000,
        current_coverage=3000000,
        risk_score=0.5,
        expected_return=0.15,
        min_signed_line=0.0,
        max_signed_line=0.8
    ),
    Policy(
        id="POL-004",
        name="Cyber Liability - Tech Company",
        current_premium=60000,
        current_coverage=1000000,
        risk_score=0.6,
        expected_return=0.12,
        min_signed_line=0.0,
        max_signed_line=1.0
    ),
    Policy(
        id="POL-005",
        name="Directors & Officers - Public Company",
        current_premium=200000,
        current_coverage=10000000,
        risk_score=0.4,
        expected_return=0.22,
        min_signed_line=0.1,
        max_signed_line=1.0
    ),
    Policy(
        id="POL-006",
        name="Product Liability - Consumer Goods",
        current_premium=90000,
        current_coverage=2500000,
        risk_score=0.5,
        expected_return=0.16,
        min_signed_line=0.0,
        max_signed_line=1.0
    ),
    Policy(
        id="POL-007",
        name="Marine Cargo - International",
        current_premium=110000,
        current_coverage=4000000,
        risk_score=0.35,
        expected_return=0.19,
        min_signed_line=0.0,
        max_signed_line=1.0
    ),
    Policy(
        id="POL-008",
        name="Professional Liability - Medical",
        current_premium=130000,
        current_coverage=3500000,
        risk_score=0.45,
        expected_return=0.17,
        min_signed_line=0.0,
        max_signed_line=1.0
    ),
]

# Sample constraints
SAMPLE_CONSTRAINTS = OptimizationConstraints(
    min_total_premium=300000,
    max_total_premium=600000,
    max_total_coverage=15000000,
    min_policies_count=3,
    max_policies_count=6
)
