# Bank Reconciliation Tool

A Python tool for reconciling user transactions with bank balance statements to identify discrepancies and ensure financial accuracy.

## Problem Description

Given two data sources:
1. **User Transactions**: A list of transactions with dates and amounts
2. **Bank Balances**: Daily bank statements showing account balances

The tool determines whether the balances reconcile by checking if the cumulative sum of transactions up to each date matches the bank's reported balance for that date.

## Features

- ✅ Load transaction and balance data from CSV files
- ✅ Comprehensive reconciliation analysis
- ✅ Detailed reporting with mismatch identification
- ✅ Configurable tolerance for balance matching
- ✅ Command-line interface with multiple options
- ✅ Extensive test suite for edge cases
- ✅ Sample data generation
- ✅ **Core reconciliation logic implementation**

## Quick Start

### 1. Set Up Environment

```bash
# Navigate to the project directory
cd path/to/bank-reconciliation-tool

# Ensure Python 3.7+ is available
python3 --version
```

### 2. Generate Sample Data

```bash
python3 bank_reconciler.py --create-sample
```

This creates:
- `sample_transactions.csv` - Sample transaction data
- `sample_balances.csv` - Sample bank balance data

### 3. Implement Core Logic

**✅ COMPLETED:** The `calculate_expected_balance` method has been implemented in `bank_reconciler.py`.

The method:
1. Sums all transactions from the beginning up to (and including) the target date
2. Returns the cumulative balance

### 4. Run the Tool

```bash
# Basic usage with sample data
python3 bank_reconciler.py

# With custom files
python3 bank_reconciler.py --transactions my_transactions.csv --balances my_balances.csv

# Save report to file
python3 bank_reconciler.py --output reconciliation_report.txt

# Test with edge cases
python3 bank_reconciler.py --transactions edge_case_transactions.csv --balances edge_case_balances.csv

# Test with intentional mismatches
python3 bank_reconciler.py --transactions mismatch_transactions.csv --balances mismatch_balances.csv
```

### 5. Run Tests

```bash
python3 test_bank_reconciler.py
```

## File Formats

### Transactions CSV
```csv
date,amount
20250601,1000.00
20250602,50.00
20250602,25.00
```

### Bank Balances CSV
```csv
date,balance
20250601,1000.00
20250602,925.00
20250603,725.00
```

**Date Format**: YYYYMMDD (e.g., 20250601 for June 1, 2025)

## Command Line Options

```bash
usage: bank_reconciler.py [-h] [--transactions TRANSACTIONS] [--balances BALANCES] 
                         [--tolerance TOLERANCE] [--create-sample] [--output OUTPUT]

Bank Reconciliation Tool

optional arguments:
  -h, --help            show this help message and exit
  --transactions TRANSACTIONS, -t TRANSACTIONS
                        Path to transactions CSV file (default: sample_transactions.csv)
  --balances BALANCES, -b BALANCES
                        Path to bank balances CSV file (default: sample_balances.csv)
  --tolerance TOLERANCE
                        Tolerance for balance matching (default: 0.01)
  --create-sample       Create sample data files and exit
  --output OUTPUT, -o OUTPUT
                        Output file for the report (default: print to console)
```

## Sample Output

```
===============================================================================
BANK RECONCILIATION REPORT
===============================================================================

Date         Expected     Actual       Difference   Status    
-------------------------------------------------------------------------------
2025-06-01   $   1000.00  $   1000.00  $      0.00  ✓ MATCH   
2025-06-02   $   1075.00  $    925.00  $   -150.00  ✗ MISMATCH
2025-06-03   $   1275.00  $    725.00  $   -550.00  ✗ MISMATCH
-------------------------------------------------------------------------------
Total mismatches found: 2
Total records checked: 3
===============================================================================

SUMMARY:
- Total mismatches: 2
- Largest discrepancy: $550.00
- Mismatch dates: ['2025-06-02', '2025-06-03']
```

## Architecture

### Core Classes

- **`BankReconciler`**: Main reconciliation engine
- **`Transaction`**: Represents individual transactions
- **`BalanceRecord`**: Represents bank balance entries
- **`ReconciliationResult`**: Results of reconciliation analysis

### Key Methods

- `load_transactions_from_csv()`: Load transaction data
- `load_bank_balances_from_csv()`: Load bank balance data
- `calculate_expected_balance()`: **[IMPLEMENTED]** - Core reconciliation logic
- `reconcile()`: Perform reconciliation analysis
- `generate_report()`: Create formatted reports

## Implementation Notes

### What's Implemented
- ✅ File loading and parsing
- ✅ Data validation and error handling
- ✅ Report generation and formatting
- ✅ Command-line interface
- ✅ Test framework
- ✅ Sample data creation
- ✅ **Core reconciliation logic** in `calculate_expected_balance()`

### What's Included
- ✅ **Comprehensive test suite** with edge cases
- ✅ **Multiple test datasets** (sample, edge cases, mismatch scenarios)
- ✅ **Professional error handling and reporting**

### Design Decisions
- Used `Decimal` for precise monetary calculations
- Implemented configurable tolerance for floating-point comparison
- Sorted transactions by date for consistent processing
- Comprehensive error handling for malformed data
- Modular design for easy testing and extension

## Testing

The test suite covers:
- ✅ Basic data loading functionality
- ✅ File format validation
- ✅ Edge cases (empty data, large amounts, negative values)
- ✅ Error handling (missing files, invalid formats)
- ✅ Report generation
- ✅ Multiple transactions per date

Run tests with:
```bash
python3 test_bank_reconciler.py -v
```

## Test Data Sets

The project includes three comprehensive test datasets:

1. **Sample Data** (`sample_transactions.csv`, `sample_balances.csv`)
   - Basic functionality with intentional mismatches
   - Mixed positive and negative transactions

2. **Edge Cases** (`edge_case_transactions.csv`, `edge_case_balances.csv`)
   - Boundary conditions: very small/large amounts, zero values
   - Date gaps and extended periods with no activity

3. **Real-world Mismatches** (`mismatch_transactions.csv`, `mismatch_balances.csv`)
   - Realistic banking scenarios with intentional $1.00 error
   - Fractional amounts and weekend gaps

See `TEST_CASES.md` for detailed documentation of each test scenario.

## Implementation

The core reconciliation logic is implemented in the `calculate_expected_balance` method:

```python
def calculate_expected_balance(self, target_date: date) -> Decimal:
    total = Decimal('0.00')
    for transaction in self.transactions:
        if transaction.date <= target_date:
            total += transaction.amount
    return total
```

This method calculates the cumulative sum of all transactions up to and including the target date, properly handling both positive (credits) and negative (debits) amounts.

## Error Handling

The tool handles:
- Missing CSV files
- Invalid date formats
- Invalid monetary amounts
- Empty datasets
- Malformed CSV structure

## Dependencies

- Python 3.7+
- Standard library only (no external dependencies)
- Uses `decimal.Decimal` for precise monetary calculations

## Development Time

This solution was designed to be completed within the 90-minute time limit while providing a professional, production-ready foundation.

---

*This tool was created as part of the Collective Engineering Take-Home Assessment.*
