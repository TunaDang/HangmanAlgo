# Test Cases for Bank Reconciliation Tool

This document describes the different test data sets created to validate the bank reconciliation tool under various scenarios.

## Test Case 1: Original Sample Data (Modified)
**Files:** `sample_transactions.csv`, `sample_balances.csv`

**Purpose:** Basic functionality test with intentional mismatches

**Scenario:**
- Mixed positive and negative transactions
- Some transactions intentionally negated to create discrepancies
- Tests basic reconciliation logic and mismatch detection

**Expected Result:** Multiple mismatches where negative signs were added

---

## Test Case 2: Edge Cases
**Files:** `edge_case_transactions.csv`, `edge_case_balances.csv`

**Purpose:** Test boundary conditions and edge cases

**Edge Cases Covered:**
1. **Very small amounts:** 0.01 and -0.01 (penny transactions)
2. **Very large amounts:** 999,999.99 transactions
3. **Offsetting transactions:** Large amounts that cancel out (999,999.99 - 999,999.99 = 0)
4. **Zero amount transactions:** 0.00 transaction
5. **Date gaps:** Days with no transactions (July 3, 4, 6, 7, 9, 11-14)
6. **Decimal precision:** Testing 0.50 amounts to ensure proper decimal handling
7. **Multiple days without activity:** Extended periods with same balance

**Expected Result:** All balances should reconcile perfectly, demonstrating the tool handles:
- Decimal precision correctly
- Large numbers without overflow
- Days with no transactions
- Zero-amount transactions

---

## Test Case 3: Real-world Banking Mismatches
**Files:** `mismatch_transactions.csv`, `mismatch_balances.csv`

**Purpose:** Simulate realistic banking scenarios with actual mismatches

**Realistic Scenarios:**
1. **Normal transactions:** Mix of deposits and withdrawals
2. **Weekend gaps:** No transactions on weekends (Aug 8-9, 11, 13-14)
3. **Intentional mismatch:** One transaction has a $1.00 discrepancy (bank error)
4. **Fractional amounts:** Real-world amounts like $75.25, $25.50
5. **Various transaction sizes:** From small ($25.50) to large ($1,500)

**Expected Result:** 
- Most dates reconcile perfectly
- One mismatch on August 15 ($1.00 difference)
- Demonstrates real-world error detection capability

---

## Running the Test Cases

### Test Edge Cases:
```bash
python bank_reconciler.py --transactions edge_case_transactions.csv --balances edge_case_balances.csv
```

### Test Real-world Mismatches:
```bash
python bank_reconciler.py --transactions mismatch_transactions.csv --balances mismatch_balances.csv
```

### Test Original Sample (with mismatches):
```bash
python bank_reconciler.py --transactions sample_transactions.csv --balances sample_balances.csv
```

---

## What Each Test Validates

### Edge Cases Test Validates:
- ✅ Decimal precision handling
- ✅ Large number processing
- ✅ Zero amount transactions
- ✅ Date gaps and missing transaction days
- ✅ Offsetting transactions that sum to zero
- ✅ Extended periods with no activity

### Real-world Mismatch Test Validates:
- ✅ Realistic transaction patterns
- ✅ Proper mismatch detection (exactly 1 error)
- ✅ Fractional currency amounts
- ✅ Weekend/holiday gaps in transactions
- ✅ Error reporting and summary functionality

### Original Sample Test Validates:
- ✅ Mixed positive/negative transaction handling
- ✅ Multiple mismatch detection
- ✅ Core reconciliation logic

---

## Expected Test Results Summary

| Test Case | Total Records | Expected Mismatches | Purpose |
|-----------|---------------|-------------------|---------|
| Edge Cases | 15 | 0 | Boundary condition testing |
| Real-world | 15 | 1 (Aug 15, $1.00) | Realistic error detection |
| Original Sample | 12 | Multiple | Basic functionality |

These test cases ensure the reconciliation tool is robust and handles various real-world scenarios correctly.
