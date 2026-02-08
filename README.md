# Insurance Portfolio Optimization Tool

An internal portfolio optimization tool for insurance companies that uses genetic algorithms to minimize overall loss and suggest optimal renewal decisions and signed line percentages for each policy during renewal cycles.

## Features

- **Genetic Algorithm Optimization**: Uses evolutionary computation to minimize overall loss
  - Population-based search with selection, crossover, and mutation
  - Fitness function minimizes total expected loss while respecting constraints
  - Constraint-aware evolution with penalty mechanisms
  - Determines both renewal decisions (yes/no) and optimal signed line percentages
- **Synthetic Data Generation**: Generates 1,000 realistic insurance policy records with:
  - Current signed line percentages
  - Market expected loss and estimated premium
  - Loss ratio calculations: (market expected loss / market estimated premium) × signed line
- **Constraint Handling**: Supports multiple constraints including:
  - Minimum/Maximum total premium
  - Maximum total coverage
  - Policy-level min/max signed line constraints
  - Minimum/Maximum number of active policies
- **Web-based Interface**: Easy-to-use UI for loading data, setting constraints, and viewing results
- **RESTful API**: Backend API for integration with other systems

## How It Works

The genetic algorithm minimizes overall expected loss:

1. **Initialization**: Creates a random population of solutions (chromosomes), where each chromosome represents signed line percentages for all policies (0 = don't renew, >0 = renew with that percentage)
2. **Fitness Evaluation**: Each solution is evaluated based on:
   - Total expected loss: sum of (loss_ratio × premium) for all renewed policies
   - Loss ratio = (market_expected_loss / market_estimated_premium) × signed_line
   - Constraint violations (heavily penalized)
3. **Selection**: Tournament selection chooses parents for reproduction
4. **Crossover**: Uniform crossover combines parent solutions
5. **Mutation**: Gaussian mutation introduces diversity
6. **Elitism**: Best solutions (lowest loss) are preserved across generations
7. **Iteration**: Process repeats for specified number of generations

The algorithm converges to solutions that minimize total expected loss while satisfying all constraints, suggesting which policies to renew and what signed line percentage to target for each.

## Installation

### Step 1: Create a Virtual Environment (Recommended)

It's best practice to use a virtual environment to isolate project dependencies:

```bash
# Create a virtual environment
python3 -m venv venv

# Activate the virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
# venv\Scripts\activate
```

You'll know the virtual environment is active when you see `(venv)` at the beginning of your terminal prompt.

### Step 2: Install Dependencies

With the virtual environment activated, install the required packages:

```bash
pip install -r requirements.txt
```

### Step 3: Deactivate (when done)

When you're finished working, you can deactivate the virtual environment:

```bash
deactivate
```

**Note**: You'll need to activate the virtual environment each time you open a new terminal session to work on this project.

## Running the Application

### Option 1: Using the startup script
```bash
./run.sh
```

### Option 2: Using uvicorn directly
```bash
uvicorn main:app --reload
```

Then open http://localhost:8000 in your browser.

### Testing the Optimizer

You can test the optimizer with synthetic data:
```bash
# Test with 100 policies (faster)
python test_optimizer.py 100

# Test with 1,000 policies (full dataset)
python test_optimizer.py 1000
```

## API Documentation

Once the server is running, visit http://localhost:8000/docs for interactive API documentation.

## Usage

1. Navigate to the web interface (http://localhost:8000)
2. Generate or load portfolio data:
   - Click "Generate Synthetic Data" to create 1,000 policies and save to CSV
   - Or click "Load Existing Portfolio" to load from existing CSV file
3. Review the original portfolio overview statistics:
   - Total policies and active policies
   - Current total premium, coverage, and loss
   - Current loss ratio
4. Adjust constraints if needed:
   - Minimum total premium
   - Maximum total premium
   - Maximum total coverage
   - Policy count limits
5. Adjust algorithm parameters (population size, generations, etc.)
6. Click "Optimize Portfolio" to run the genetic algorithm
7. Review the results:
   - Top 20 policies with renewal decisions (YES/NO)
   - Target signed line percentages for renewed policies
   - Total expected loss and loss ratio
   - Constraint violations (if any)
8. Download the complete optimized portfolio CSV file using the "Download Optimized CSV" button

## CSV Files

- **portfolio_data.csv**: Original portfolio data (generated or loaded)
- **optimized_portfolio.csv**: Results after optimization with renewal decisions and target signed lines

You can also generate CSV files directly using the command line:
```bash
python synthetic_data_generator.py 1000 portfolio_data.csv
```
