"""
FastAPI backend for insurance portfolio optimization tool.
"""
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
import uvicorn
import traceback
import math

from portfolio_optimizer import (
    PortfolioOptimizer,
    Policy,
    OptimizationConstraints,
    OptimizationResult
)
from synthetic_data_generator import (
    generate_synthetic_policies,
    get_default_constraints,
    save_policies_to_csv,
    load_policies_from_csv,
    save_optimization_results_to_csv
)
import os

app = FastAPI(title="Insurance Portfolio Optimization Tool", version="1.0.0")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")


# Exception handlers to ensure JSON responses
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"detail": str(exc)}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "detail": str(exc),
            "type": type(exc).__name__
        }
    )


class PolicyInput(BaseModel):
    """Input model for a policy."""
    id: str
    name: str
    current_premium: float = Field(..., gt=0, description="Current premium amount")
    current_coverage: float = Field(..., gt=0, description="Current coverage amount")
    current_signed_line: float = Field(..., ge=0, le=1, description="Current signed line percentage")
    market_expected_loss: float = Field(..., ge=0, description="Market expected loss amount")
    market_estimated_premium: float = Field(..., gt=0, description="Market estimated premium")
    min_signed_line: float = Field(0.0, ge=0, le=1, description="Minimum signed line percentage")
    max_signed_line: float = Field(1.0, ge=0, le=1, description="Maximum signed line percentage")


class ConstraintsInput(BaseModel):
    """Input model for optimization constraints."""
    min_total_premium: float = Field(..., ge=0, description="Minimum total premium")
    max_total_premium: float = Field(..., ge=0, description="Maximum total premium")
    max_total_coverage: float = Field(..., ge=0, description="Maximum total coverage")
    min_policies_count: Optional[int] = Field(None, ge=0, description="Minimum number of active policies")
    max_policies_count: Optional[int] = Field(None, ge=0, description="Maximum number of active policies")

class OptimizationRequest(BaseModel):
    """Request model for optimization."""
    policies: Optional[List[PolicyInput]] = Field(default=[], description="Policies (optional, will load from CSV if empty)")
    constraints: ConstraintsInput
    population_size: int = Field(100, ge=10, le=1000, description="GA population size")
    generations: int = Field(100, ge=10, le=1000, description="GA number of generations")
    mutation_rate: float = Field(0.1, ge=0, le=1, description="GA mutation rate")
    crossover_rate: float = Field(0.8, ge=0, le=1, description="GA crossover rate")


class OptimizationResponse(BaseModel):
    """Response model for optimization results."""
    renewals: Dict[str, bool]
    signed_lines: Dict[str, float]
    total_premium: float
    total_coverage: float
    total_loss: float
    fitness_score: float
    fitness_history: List[float]
    constraint_violations: List[str]
    success: bool
    output_filename: Optional[str] = None


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main HTML page."""
    return FileResponse("static/index.html")


@app.post("/api/optimize", response_model=OptimizationResponse)
async def optimize_portfolio(request: OptimizationRequest):
    """
    Optimize portfolio using genetic algorithm.
    Loads policies from CSV file.
    """
    try:
        # Validate constraints
        if request.constraints.min_total_premium > request.constraints.max_total_premium:
            raise HTTPException(
                status_code=400,
                detail="min_total_premium must be less than or equal to max_total_premium"
            )
        
        # Load policies from CSV
        if not os.path.exists("portfolio_data.csv"):
            raise HTTPException(
                status_code=404,
                detail="Portfolio data file not found. Please generate or load portfolio data first."
            )
        
        policies = load_policies_from_csv("portfolio_data.csv")
        
        constraints = OptimizationConstraints(
            min_total_premium=request.constraints.min_total_premium,
            max_total_premium=request.constraints.max_total_premium,
            max_total_coverage=request.constraints.max_total_coverage,
            min_policies_count=request.constraints.min_policies_count,
            max_policies_count=request.constraints.max_policies_count
        )
        
        # Create optimizer
        optimizer = PortfolioOptimizer(
            policies=policies,
            constraints=constraints,
            population_size=request.population_size,
            generations=request.generations,
            mutation_rate=request.mutation_rate,
            crossover_rate=request.crossover_rate
        )
        
        # Run optimization
        result = optimizer.optimize()
        
        # Save results to CSV
        try:
            output_filename = save_optimization_results_to_csv(
                policies=policies,
                renewals=result.renewals,
                signed_lines=result.signed_lines
            )
        except Exception as e:
            # Log error but don't fail the request
            print(f"Warning: Failed to save CSV: {e}")
            output_filename = None
        
        # Check if solution is valid
        success = len(result.constraint_violations) == 0
        
        # Sanitize non-JSON floats (inf/-inf/nan) so response serializes
        def json_safe_float(x: float) -> float:
            if math.isfinite(x):
                return x
            if x == float('-inf'):
                return -1e30
            if x == float('inf'):
                return 1e30
            return 0.0  # nan
        
        fitness_score_safe = json_safe_float(result.fitness_score)
        fitness_history_safe = [json_safe_float(f) for f in result.fitness_history]
        total_premium_safe = json_safe_float(result.total_premium)
        total_coverage_safe = json_safe_float(result.total_coverage)
        total_loss_safe = json_safe_float(result.total_loss)
        
        # Sanitize signed_lines in case any value is non-finite
        signed_lines_safe = {
            k: json_safe_float(v) for k, v in result.signed_lines.items()
        }
        
        return OptimizationResponse(
            renewals=result.renewals,
            signed_lines=signed_lines_safe,
            total_premium=total_premium_safe,
            total_coverage=total_coverage_safe,
            total_loss=total_loss_safe,
            fitness_score=fitness_score_safe,
            fitness_history=fitness_history_safe,
            constraint_violations=result.constraint_violations,
            success=success,
            output_filename=output_filename
        )
    
    except HTTPException:
        # Re-raise HTTP exceptions as-is (they'll be handled by the exception handler)
        raise
    except Exception as e:
        # Log the full traceback for debugging
        import traceback
        error_trace = traceback.format_exc()
        print(f"Error in optimize_portfolio: {error_trace}")
        # Raise as HTTPException which will be caught by the exception handler
        raise HTTPException(status_code=500, detail=f"Optimization failed: {str(e)}")


@app.get("/api/generate-synthetic")
async def generate_synthetic(num_policies: int = 1000, seed: int = 42):
    """
    Generate synthetic policy data and save to CSV.
    
    Args:
        num_policies: Number of policies to generate (default: 1000)
        seed: Random seed for reproducibility (default: 42)
    
    Returns:
        Portfolio summary statistics and default constraints
    """
    try:
        policies = generate_synthetic_policies(num_policies, seed)
        filename = save_policies_to_csv(policies, "portfolio_data.csv")
        constraints = get_default_constraints(policies)
        
        # Calculate portfolio statistics
        total_premium = sum(p.current_premium * p.current_signed_line for p in policies)
        total_coverage = sum(p.current_coverage * p.current_signed_line for p in policies)
        total_loss = sum(
            p.calculate_loss_ratio(p.current_signed_line) * p.current_premium 
            for p in policies if p.current_signed_line > 0.01
        )
        active_policies = sum(1 for p in policies if p.current_signed_line > 0.01)
        
        return {
            "filename": filename,
            "total_policies": len(policies),
            "active_policies": active_policies,
            "total_premium": total_premium,
            "total_coverage": total_coverage,
            "total_loss": total_loss,
            "loss_ratio": (total_loss / total_premium * 100) if total_premium > 0 else 0,
            "constraints": {
                "min_total_premium": constraints.min_total_premium,
                "max_total_premium": constraints.max_total_premium,
                "max_total_coverage": constraints.max_total_coverage,
                "min_policies_count": constraints.min_policies_count,
                "max_policies_count": constraints.max_policies_count
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/load-portfolio")
async def load_portfolio():
    """
    Load portfolio data from CSV file.
    
    Returns:
        Portfolio summary statistics and default constraints
    """
    try:
        if not os.path.exists("portfolio_data.csv"):
            raise HTTPException(status_code=404, detail="Portfolio data file not found. Please generate synthetic data first.")
        
        policies = load_policies_from_csv("portfolio_data.csv")
        constraints = get_default_constraints(policies)
        
        # Calculate portfolio statistics
        total_premium = sum(p.current_premium * p.current_signed_line for p in policies)
        total_coverage = sum(p.current_coverage * p.current_signed_line for p in policies)
        total_loss = sum(
            p.calculate_loss_ratio(p.current_signed_line) * p.current_premium 
            for p in policies if p.current_signed_line > 0.01
        )
        active_policies = sum(1 for p in policies if p.current_signed_line > 0.01)
        
        return {
            "filename": "portfolio_data.csv",
            "total_policies": len(policies),
            "active_policies": active_policies,
            "total_premium": total_premium,
            "total_coverage": total_coverage,
            "total_loss": total_loss,
            "loss_ratio": (total_loss / total_premium * 100) if total_premium > 0 else 0,
            "constraints": {
                "min_total_premium": constraints.min_total_premium,
                "max_total_premium": constraints.max_total_premium,
                "max_total_coverage": constraints.max_total_coverage,
                "min_policies_count": constraints.min_policies_count,
                "max_policies_count": constraints.max_policies_count
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/top-policies")
async def get_top_policies(limit: int = 20):
    """
    Get top policies from optimized portfolio CSV.
    
    Args:
        limit: Number of top policies to return (default: 20)
    
    Returns:
        List of top policies sorted by allocated premium
    """
    try:
        import pandas as pd
        
        if not os.path.exists("optimized_portfolio.csv"):
            raise HTTPException(status_code=404, detail="Optimized portfolio file not found")
        
        df = pd.read_csv("optimized_portfolio.csv")
        
        # Sort by allocated_premium descending and take top N
        top_df = df.nlargest(limit, 'allocated_premium')
        
        return top_df.to_dict('records')
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/download-csv")
async def download_csv(filename: str = "optimized_portfolio.csv"):
    """
    Download optimized portfolio CSV file.
    
    Args:
        filename: Name of the CSV file to download
    """
    if not os.path.exists(filename):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(
        filename,
        media_type="text/csv",
        filename=filename
    )


@app.get("/api/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
