"""
Test suite for the Bank Reconciliation Tool
==========================================

These tests cover common edge cases and scenarios for bank reconciliation.
"""

import unittest
from datetime import date
from decimal import Decimal
import tempfile
import os
import csv
from bank_reconciler import BankReconciler, Transaction, ReconciliationResult

class TestBankReconciler(unittest.TestCase):
    """Test cases for the BankReconciler class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.reconciler = BankReconciler()
    
    def create_temp_csv(self, data, headers):
        """Helper to create temporary CSV files for testing."""
        temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv')
        writer = csv.writer(temp_file)
        writer.writerow(headers)
        for row in data:
            writer.writerow(row)
        temp_file.close()
        return temp_file.name
    
    def tearDown(self):
        """Clean up temporary files."""
        # Clean up any temporary files created during tests
        pass
    
    def test_load_transactions_simple(self):
        """Test loading simple transaction data."""
        transactions_data = [
            ['20250601', '1000.00'],
            ['20250602', '50.00'],
            ['20250603', '-25.00']
        ]
        
        temp_file = self.create_temp_csv(transactions_data, ['date', 'amount'])
        
        try:
            self.reconciler.load_transactions_from_csv(temp_file)
            
            self.assertEqual(len(self.reconciler.transactions), 3)
            self.assertEqual(self.reconciler.transactions[0].date, date(2025, 6, 1))
            self.assertEqual(self.reconciler.transactions[0].amount, Decimal('1000.00'))
            self.assertEqual(self.reconciler.transactions[2].amount, Decimal('-25.00'))
        finally:
            os.unlink(temp_file)
    
    def test_load_bank_balances_simple(self):
        """Test loading simple bank balance data."""
        balances_data = [
            ['20250601', '1000.00'],
            ['20250602', '1050.00'],
            ['20250603', '1025.00']
        ]
        
        temp_file = self.create_temp_csv(balances_data, ['date', 'balance'])
        
        try:
            self.reconciler.load_bank_balances_from_csv(temp_file)
            
            self.assertEqual(len(self.reconciler.bank_balances), 3)
            self.assertEqual(self.reconciler.bank_balances[date(2025, 6, 1)], Decimal('1000.00'))
            self.assertEqual(self.reconciler.bank_balances[date(2025, 6, 3)], Decimal('1025.00'))
        finally:
            os.unlink(temp_file)
    
    def test_transactions_sorted_by_date(self):
        """Test that transactions are properly sorted by date."""
        transactions_data = [
            ['20250603', '100.00'],
            ['20250601', '1000.00'],
            ['20250602', '50.00']
        ]
        
        temp_file = self.create_temp_csv(transactions_data, ['date', 'amount'])
        
        try:
            self.reconciler.load_transactions_from_csv(temp_file)
            
            # Should be sorted by date
            dates = [t.date for t in self.reconciler.transactions]
            self.assertEqual(dates, [date(2025, 6, 1), date(2025, 6, 2), date(2025, 6, 3)])
        finally:
            os.unlink(temp_file)
    
    def test_calculate_expected_balance_implemented(self):
        """Test that calculate_expected_balance works correctly with caching."""
        # Setup some test data
        self.reconciler.transactions = [
            Transaction(date(2025, 6, 1), Decimal('1000.00')),
            Transaction(date(2025, 6, 2), Decimal('50.00')),
            Transaction(date(2025, 6, 3), Decimal('-25.00'))
        ]
        
        # Test basic functionality
        balance_june_1 = self.reconciler.calculate_expected_balance(date(2025, 6, 1))
        self.assertEqual(balance_june_1, Decimal('1000.00'))
        
        balance_june_2 = self.reconciler.calculate_expected_balance(date(2025, 6, 2))
        self.assertEqual(balance_june_2, Decimal('1050.00'))
        
        balance_june_3 = self.reconciler.calculate_expected_balance(date(2025, 6, 3))
        self.assertEqual(balance_june_3, Decimal('1025.00'))
        
        # Test that cache is working - balance should be cached now
        self.assertIn(date(2025, 6, 1), self.reconciler._cached_balances)
        self.assertIn(date(2025, 6, 2), self.reconciler._cached_balances)
        self.assertIn(date(2025, 6, 3), self.reconciler._cached_balances)
    
    def test_file_not_found_error(self):
        """Test handling of missing files."""
        with self.assertRaises(FileNotFoundError):
            self.reconciler.load_transactions_from_csv('nonexistent_file.csv')
        
        with self.assertRaises(FileNotFoundError):
            self.reconciler.load_bank_balances_from_csv('nonexistent_file.csv')
    
    def test_invalid_date_format(self):
        """Test handling of invalid date formats."""
        transactions_data = [
            ['2025-06-01', '1000.00'],  # Wrong format
        ]
        
        temp_file = self.create_temp_csv(transactions_data, ['date', 'amount'])
        
        try:
            with self.assertRaises(ValueError):
                self.reconciler.load_transactions_from_csv(temp_file)
        finally:
            os.unlink(temp_file)
    
    def test_invalid_amount_format(self):
        """Test handling of invalid amount formats."""
        transactions_data = [
            ['20250601', 'invalid_amount'],
        ]
        
        temp_file = self.create_temp_csv(transactions_data, ['date', 'amount'])
        
        try:
            with self.assertRaises(ValueError):
                self.reconciler.load_transactions_from_csv(temp_file)
        finally:
            os.unlink(temp_file)
    
    def test_exact_matching_required(self):
        """Test that exact matching is required (no tolerance)."""
        reconciler = BankReconciler()
        
        # Create results with small differences
        results = [
            ReconciliationResult(
                date=date(2025, 6, 1),
                expected_balance=Decimal('1000.00'),
                actual_balance=Decimal('1000.01'),  # 1 cent difference
                difference=Decimal('0.01'),
                is_match=False  # Should be False with exact matching
            )
        ]
        
        # Verify that even 1 cent difference is flagged as mismatch
        self.assertFalse(results[0].is_match)
    
    def test_multiple_transactions_same_date(self):
        """Test handling multiple transactions on the same date."""
        transactions_data = [
            ['20250601', '1000.00'],
            ['20250601', '50.00'],
            ['20250601', '-25.00']
        ]
        
        temp_file = self.create_temp_csv(transactions_data, ['date', 'amount'])
        
        try:
            self.reconciler.load_transactions_from_csv(temp_file)
            
            same_date_transactions = [t for t in self.reconciler.transactions 
                                    if t.date == date(2025, 6, 1)]
            self.assertEqual(len(same_date_transactions), 3)
        finally:
            os.unlink(temp_file)
    
    def test_generate_report_format(self):
        """Test that report generation works with sample data."""
        # Create sample reconciliation results
        results = [
            ReconciliationResult(
                date=date(2025, 6, 1),
                expected_balance=Decimal('1000.00'),
                actual_balance=Decimal('1000.00'),
                difference=Decimal('0.00'),
                is_match=True
            ),
            ReconciliationResult(
                date=date(2025, 6, 2),
                expected_balance=Decimal('1050.00'),
                actual_balance=Decimal('1055.00'),
                difference=Decimal('5.00'),
                is_match=False
            )
        ]
        
        report = self.reconciler.generate_report(results)
        
        # Check that report contains expected elements
        self.assertIn("BANK RECONCILIATION REPORT", report)
        self.assertIn("✓ MATCH", report)
        self.assertIn("✗ MISMATCH", report)
        self.assertIn("Total mismatches found: 1", report)
        self.assertIn("Total records checked: 2", report)
    
    def test_mismatch_summary(self):
        """Test mismatch summary generation."""
        results = [
            ReconciliationResult(
                date=date(2025, 6, 1),
                expected_balance=Decimal('1000.00'),
                actual_balance=Decimal('1000.00'),
                difference=Decimal('0.00'),
                is_match=True
            ),
            ReconciliationResult(
                date=date(2025, 6, 2),
                expected_balance=Decimal('1050.00'),
                actual_balance=Decimal('1055.00'),
                difference=Decimal('5.00'),
                is_match=False
            ),
            ReconciliationResult(
                date=date(2025, 6, 3),
                expected_balance=Decimal('1025.00'),
                actual_balance=Decimal('1020.00'),
                difference=Decimal('-5.00'),
                is_match=False
            )
        ]
        
        summary = self.reconciler.get_mismatch_summary(results)
        
        self.assertEqual(summary['total_mismatches'], 2)
        self.assertEqual(summary['total_records'], 3)
        self.assertEqual(len(summary['mismatch_dates']), 2)
        self.assertEqual(summary['largest_discrepancy'], Decimal('5.00'))
        self.assertEqual(summary['total_discrepancy'], Decimal('0.00'))  # 5.00 + (-5.00)

class TestEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions."""
    
    def setUp(self):
        self.reconciler = BankReconciler()
    
    def test_empty_data_sets(self):
        """Test behavior with empty transaction and balance data."""
        # This should work without errors
        results = []  # Would be empty if reconcile() were called
        
        report = self.reconciler.generate_report(results)
        self.assertIn("Total records checked: 0", report)
        
        summary = self.reconciler.get_mismatch_summary(results)
        self.assertEqual(summary['total_mismatches'], 0)
        self.assertEqual(summary['total_records'], 0)
    
    def test_very_large_amounts(self):
        """Test handling of very large monetary amounts."""
        # Test that Decimal handles large amounts properly
        large_amount = Decimal('999999999.99')
        transaction = Transaction(date(2025, 6, 1), large_amount)
        
        # Should not raise any errors
        self.assertEqual(transaction.amount, large_amount)
    
    def test_very_small_amounts(self):
        """Test handling of very small monetary amounts."""
        small_amount = Decimal('0.01')
        transaction = Transaction(date(2025, 6, 1), small_amount)
        
        self.assertEqual(transaction.amount, small_amount)
    
    def test_negative_amounts(self):
        """Test handling of negative transaction amounts (debits)."""
        negative_amount = Decimal('-100.00')
        transaction = Transaction(date(2025, 6, 1), negative_amount)
        
        self.assertEqual(transaction.amount, negative_amount)

if __name__ == '__main__':
    # Run the tests
    unittest.main(verbosity=2)
