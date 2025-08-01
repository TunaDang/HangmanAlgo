"""
Bank Reconciliation Tool
========================

This tool helps reconcile user transactions with bank balance statements.
It identifies mismatches between expected and actual balances on each day.

Problem: Given transaction data and daily bank balances, determine if they reconcile.
For each day, does the total of all transactions up to that date match the balance reported by the bank?
"""

import csv
from datetime import datetime, date
from typing import Dict, List, Tuple, NamedTuple
from decimal import Decimal, ROUND_HALF_UP
import argparse
import sys

class Transaction(NamedTuple):
    """Represents a single transaction."""
    date: date
    amount: Decimal

class BalanceRecord(NamedTuple):
    """Represents a bank balance on a specific date."""
    date: date
    balance: Decimal

class ReconciliationResult(NamedTuple):
    """Represents the result of reconciliation for a specific date."""
    date: date
    expected_balance: Decimal
    actual_balance: Decimal
    difference: Decimal
    is_match: bool

class BankReconciler:
    """Main class for handling bank reconciliation logic."""
    
    def __init__(self):
        """
        Initialize the reconciler.
        """
        self.transactions: List[Transaction] = []
        self.bank_balances: Dict[date, Decimal] = {}
        # added cache for cumulative balances to avoid repetitive calculations
        self._cached_balances: Dict[date, Decimal] = {}
    
    def load_transactions_from_csv(self, csv_file_path: str) -> None:
        """
        Load transactions from a CSV file.
        
        Expected format: date,amount
        Date format: YYYYMMDD
        
        Args:
            csv_file_path: Path to the transactions CSV file
        """
        try:
            with open(csv_file_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    transaction_date = datetime.strptime(row['date'].strip(), '%Y%m%d').date()
                    amount = Decimal(row['amount'].strip())
                    self.transactions.append(Transaction(transaction_date, amount))
            
            # Sort transactions by date for proper processing
            self.transactions.sort(key=lambda x: x.date)
            print(f"Loaded {len(self.transactions)} transactions")
            
        except FileNotFoundError:
            raise FileNotFoundError(f"Transactions file not found: {csv_file_path}")
        except Exception as e:
            raise ValueError(f"Error loading transactions: {e}")
    
    def load_bank_balances_from_csv(self, csv_file_path: str) -> None:
        """
        Load bank balances from a CSV file.
        
        Expected format: date,balance
        Date format: YYYYMMDD
        
        Args:
            csv_file_path: Path to the bank balances CSV file
        """
        try:
            with open(csv_file_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    balance_date = datetime.strptime(row['date'].strip(), '%Y%m%d').date()
                    balance = Decimal(row['balance'].strip())
                    self.bank_balances[balance_date] = balance
            
            print(f"Loaded {len(self.bank_balances)} bank balance records")
            
        except FileNotFoundError:
            raise FileNotFoundError(f"Bank balances file not found: {csv_file_path}")
        except Exception as e:
            raise ValueError(f"Error loading bank balances: {e}")
    
    def calculate_expected_balance(self, target_date: date) -> Decimal:
        """
        Calculate the expected balance up to a specific date based on transactions.
        
        Optimized implementation that caches cumulative balances to avoid 
        repetitive calculations. Builds up balances incrementally by date.
        
        Args:
            target_date: The date up to which to calculate the balance
            
        Returns:
            The expected balance as of target_date
        """
        # YOUR CORE LOGIC GOES HERE
        # if alrd calculated this date, return cached result
        if target_date in self._cached_balances:
            return self._cached_balances[target_date]
        
        # find the latest date we've alrd calculated that's <= target_date
        latest_cached_date = None
        latest_cached_balance = Decimal('0.00')
        
        for cached_date, cached_balance in self._cached_balances.items():
            if cached_date <= target_date:
                # find the latest cached date that is <= target_date
                if latest_cached_date is None or cached_date > latest_cached_date:
                    latest_cached_date = cached_date
                    latest_cached_balance = cached_balance
        
        # start from the latest cached balance (or 0 if none)
        current_balance = latest_cached_balance
        start_date = latest_cached_date if latest_cached_date else date.min
        
        # add transactions from after the cached date up to target_date
        for transaction in self.transactions:
            if start_date < transaction.date <= target_date:
                current_balance += transaction.amount
        
        # cache the result for future use
        self._cached_balances[target_date] = current_balance
        return current_balance

    
    def reconcile(self) -> List[ReconciliationResult]:
        """
        Perform reconciliation between transactions and bank balances.
        
        Returns:
            List of ReconciliationResult objects, one for each date in bank_balances
        """
        results = []
        
        for bank_date, actual_balance in sorted(self.bank_balances.items()):
            expected_balance = self.calculate_expected_balance(bank_date)
            difference = actual_balance - expected_balance
            is_match = difference == Decimal('0.00')  # Exact match required
            
            result = ReconciliationResult(
                date=bank_date,
                expected_balance=expected_balance,
                actual_balance=actual_balance,
                difference=difference,
                is_match=is_match
            )
            results.append(result)
        
        return results
    
    def generate_report(self, results: List[ReconciliationResult]) -> str:
        """
        Generate a human-readable reconciliation report.
        
        Args:
            results: List of reconciliation results
            
        Returns:
            Formatted report string
        """
        report_lines = [
            "=" * 80,
            "BANK RECONCILIATION REPORT",
            "=" * 80,
            "",
            f"{'Date':<12} {'Expected':<12} {'Actual':<12} {'Difference':<12} {'Status':<10}",
            "-" * 80
        ]
        
        total_mismatches = 0
        
        for result in results:
            status = "✓ MATCH" if result.is_match else "✗ MISMATCH"
            if not result.is_match:
                total_mismatches += 1
            
            report_lines.append(
                f"{result.date.strftime('%Y-%m-%d'):<12} "
                f"${result.expected_balance:>10.2f} "
                f"${result.actual_balance:>10.2f} "
                f"${result.difference:>10.2f} "
                f"{status:<10}"
            )
        
        report_lines.extend([
            "-" * 80,
            f"Total mismatches found: {total_mismatches}",
            f"Total records checked: {len(results)}",
            "=" * 80
        ])
        
        return "\n".join(report_lines)
    
    def get_mismatch_summary(self, results: List[ReconciliationResult]) -> Dict:
        """
        Get a summary of mismatches for further analysis.
        
        Args:
            results: List of reconciliation results
            
        Returns:
            Dictionary with mismatch statistics
        """
        mismatches = [r for r in results if not r.is_match]
        
        return {
            'total_mismatches': len(mismatches),
            'total_records': len(results),
            'mismatch_dates': [r.date for r in mismatches],
            'largest_discrepancy': max([abs(r.difference) for r in mismatches], default=Decimal('0')),
            'total_discrepancy': sum([r.difference for r in mismatches], Decimal('0'))
        }

def create_sample_data():
    """Create sample CSV files based on the problem description."""
    
    # Sample transactions data
    transactions_data = [
        "date,amount",
        "20250601,1000.00",
        "20250602,50.00",
        "20250602,25.00",
        "20250603,200.00",
        "20250604,100.00",
        "20250604,100.00",
        "20250605,150.00",
        "20250607,200.00",
        "20250608,300.00",
        "20250609,50.00",
        "20250610,500.00",
        "20250610,10.00",
        "20250611,15.00",
        "20250612,5.00"
    ]
    
    # Sample bank balances data  
    balances_data = [
        "date,balance",
        "20250601,1000.00",
        "20250602,925.00",
        "20250603,725.00",
        "20250604,525.00",
        "20250605,375.00",
        "20250606,375.00",
        "20250607,575.00",
        "20250608,275.00",
        "20250609,225.00",
        "20250610,715.00",
        "20250611,700.00",
        "20250612,695.00"
    ]
    
    # Write sample files
    with open('sample_transactions.csv', 'w') as f:
        f.write('\n'.join(transactions_data))
    
    with open('sample_balances.csv', 'w') as f:
        f.write('\n'.join(balances_data))
    
    print("Sample data files created:")
    print("- sample_transactions.csv")
    print("- sample_balances.csv")

def main():
    """Main function to run the reconciliation tool."""
    parser = argparse.ArgumentParser(description='Bank Reconciliation Tool')
    parser.add_argument('--transactions', '-t', 
                       help='Path to transactions CSV file',
                       default='sample_transactions.csv')
    parser.add_argument('--balances', '-b',
                       help='Path to bank balances CSV file', 
                       default='sample_balances.csv')
    parser.add_argument('--create-sample',
                       action='store_true',
                       help='Create sample data files and exit')
    parser.add_argument('--output', '-o',
                       help='Output file for the report (default: print to console)')
    
    args = parser.parse_args()
    
    if args.create_sample:
        create_sample_data()
        return
    
    try:
        # Initialize reconciler
        reconciler = BankReconciler()
        
        # Load data
        print("Loading transaction data...")
        reconciler.load_transactions_from_csv(args.transactions)
        
        print("Loading bank balance data...")
        reconciler.load_bank_balances_from_csv(args.balances)
        
        # Perform reconciliation
        print("\nPerforming reconciliation...")
        results = reconciler.reconcile()
        
        # Generate report
        report = reconciler.generate_report(results)
        
        if args.output:
            with open(args.output, 'w') as f:
                f.write(report)
            print(f"\nReport saved to: {args.output}")
        else:
            print("\n" + report)
        
        # Print summary
        summary = reconciler.get_mismatch_summary(results)
        print(f"\nSUMMARY:")
        print(f"- Total mismatches: {summary['total_mismatches']}")
        print(f"- Largest discrepancy: ${summary['largest_discrepancy']:.2f}")
        
        if summary['total_mismatches'] > 0:
            print(f"- Mismatch dates: {[d.strftime('%Y-%m-%d') for d in summary['mismatch_dates']]}")
            sys.exit(1)  # Exit with error code if mismatches found
        else:
            print("✓ All balances reconcile successfully!")
            
    except NotImplementedError as e:
        print(f"\n⚠️  {e}")
        print("\nPlease implement the calculate_expected_balance method in the BankReconciler class.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
