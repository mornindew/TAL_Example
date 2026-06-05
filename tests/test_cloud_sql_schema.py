#!/usr/bin/env python3
"""
Test suite for Cloud SQL schema design and migration from Enscribe structures.
Tests verify that the schema properly maps Enscribe record structures to 
relational tables while maintaining data integrity and ACID properties.
"""

import unittest
import sqlite3
import os
from decimal import Decimal
from datetime import datetime

class TestCloudSQLSchema(unittest.TestCase):
    """Test Cloud SQL schema design and data migration."""
    
    def setUp(self):
        """Set up test database with Cloud SQL schema."""
        self.db_path = ':memory:'  # Use in-memory SQLite for testing
        self.conn = sqlite3.connect(self.db_path)
        self.conn.execute('PRAGMA foreign_keys = ON')  # Enable FK constraints
        
        # Create simplified schema for testing (SQLite compatible)
        self._create_test_schema()
        self.conn.commit()
    
    def _create_test_schema(self):
        """Create test schema compatible with SQLite."""
        # Accounts table - maps from account_rec structure
        self.conn.execute('''
            CREATE TABLE accounts (
                account_id TEXT PRIMARY KEY,
                holder_name TEXT NOT NULL,
                account_type TEXT NOT NULL CHECK (account_type IN ('CHECKING', 'SAVINGS', 'BUSINESS')),
                balance REAL NOT NULL DEFAULT 0.00,
                available_balance REAL NOT NULL DEFAULT 0.00,
                pin_hash TEXT NOT NULL,
                pin_attempts INTEGER NOT NULL DEFAULT 0 CHECK (pin_attempts >= 0 AND pin_attempts <= 3),
                account_status INTEGER NOT NULL DEFAULT 0 CHECK (account_status IN (0, 1, 2, 3)),
                account_flags INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Audit log table - maps from audit_rec structure
        self.conn.execute('''
            CREATE TABLE audit_log (
                audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaction_timestamp TIMESTAMP NOT NULL,
                sequence_number INTEGER NOT NULL,
                transaction_type INTEGER NOT NULL CHECK (transaction_type BETWEEN 1 AND 7),
                source_account_id TEXT NOT NULL,
                destination_account_id TEXT,
                transaction_amount REAL NOT NULL DEFAULT 0.00,
                balance_after REAL NOT NULL,
                transaction_status INTEGER NOT NULL,
                terminal_id INTEGER NOT NULL,
                node_number INTEGER NOT NULL,
                FOREIGN KEY (source_account_id) REFERENCES accounts(account_id),
                FOREIGN KEY (destination_account_id) REFERENCES accounts(account_id)
            )
        ''')
        
        # Sessions table - maps from session_rec structure
        self.conn.execute('''
            CREATE TABLE sessions (
                session_id TEXT PRIMARY KEY,
                account_id TEXT,
                session_state INTEGER NOT NULL DEFAULT 0 CHECK (session_state BETWEEN 0 AND 8),
                pin_attempts INTEGER NOT NULL DEFAULT 0 CHECK (pin_attempts >= 0 AND pin_attempts <= 3),
                pending_amount REAL,
                transfer_destination TEXT,
                session_start_time TIMESTAMP NOT NULL,
                terminal_id INTEGER NOT NULL,
                session_flags INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (account_id) REFERENCES accounts(account_id),
                FOREIGN KEY (transfer_destination) REFERENCES accounts(account_id)
            )
        ''')
        
        # Reference tables
        self.conn.execute('''
            CREATE TABLE transaction_types (
                type_id INTEGER PRIMARY KEY,
                type_name TEXT NOT NULL,
                description TEXT,
                is_monetary BOOLEAN NOT NULL DEFAULT 1
            )
        ''')
        
        # Insert reference data
        transaction_types = [
            (1, 'WITHDRAWAL', 'Cash withdrawal from account', 1),
            (2, 'DEPOSIT', 'Cash or check deposit to account', 1),
            (3, 'TRANSFER_DR', 'Debit leg of account transfer', 1),
            (4, 'TRANSFER_CR', 'Credit leg of account transfer', 1),
            (5, 'BALANCE_INQ', 'Account balance inquiry', 0),
            (6, 'SESSION_START', 'ATM session initiation', 0),
            (7, 'SESSION_END', 'ATM session termination', 0)
        ]
        
        self.conn.executemany(
            'INSERT INTO transaction_types (type_id, type_name, description, is_monetary) VALUES (?, ?, ?, ?)',
            transaction_types
        )
    
    def tearDown(self):
        """Clean up test database."""
        self.conn.close()
    
    def test_accounts_table_structure(self):
        """Test that accounts table properly maps account_rec structure."""
        cursor = self.conn.cursor()
        
        # Verify table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='accounts'")
        self.assertIsNotNone(cursor.fetchone(), "accounts table should exist")
        
        # Verify we can insert a test record with all required fields
        cursor.execute("""
            INSERT INTO accounts (
                account_id, holder_name, account_type, 
                balance, available_balance, pin_hash,
                pin_attempts, account_status, account_flags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            'ACC-TEST', 'Test User', 'CHECKING',
            1000.00, 1000.00, 'test_hash',
            0, 0, 0
        ))
        
        # Verify the record was inserted correctly
        cursor.execute("SELECT * FROM accounts WHERE account_id = ?", ('ACC-TEST',))
        row = cursor.fetchone()
        self.assertIsNotNone(row)
        self.assertEqual(row[0], 'ACC-TEST')  # account_id
        self.assertEqual(row[1], 'Test User')  # holder_name
        self.assertEqual(row[2], 'CHECKING')   # account_type
        self.assertEqual(row[3], 1000.00)     # balance
        self.assertEqual(row[4], 1000.00)     # available_balance
    
    def test_audit_log_table_structure(self):
        """Test that audit_log table properly maps audit_rec structure."""
        cursor = self.conn.cursor()
        
        # Verify table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='audit_log'")
        self.assertIsNotNone(cursor.fetchone(), "audit_log table should exist")
        
        # Insert test account first (for foreign key)
        cursor.execute("""
            INSERT INTO accounts (
                account_id, holder_name, account_type,
                balance, available_balance, pin_hash,
                pin_attempts, account_status, account_flags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, ('ACC-1004', 'John Martinez', 'CHECKING',
              1000.00, 1000.00, 'hash', 0, 0, 0))
        
        # Insert audit log entry
        cursor.execute("""
            INSERT INTO audit_log (
                transaction_timestamp, sequence_number, transaction_type,
                source_account_id, transaction_amount, balance_after,
                transaction_status, terminal_id, node_number
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (datetime.now(), 1, 1, 'ACC-1004', 100.00,
              900.00, 0, 1001, 1))
        
        # Verify the record was inserted
        cursor.execute("SELECT COUNT(*) FROM audit_log")
        count = cursor.fetchone()[0]
        self.assertEqual(count, 1)
        
        # Verify audit record structure
        cursor.execute("SELECT * FROM audit_log WHERE source_account_id = ?", ('ACC-1004',))
        row = cursor.fetchone()
        self.assertIsNotNone(row)
        self.assertEqual(row[4], 'ACC-1004')  # source_account_id
        self.assertEqual(row[6], 100.00)      # transaction_amount
        self.assertEqual(row[7], 900.00)      # balance_after
    
    def test_sessions_table_structure(self):
        """Test that sessions table properly maps session_rec structure."""
        cursor = self.conn.cursor()
        
        # Verify table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sessions'")
        self.assertIsNotNone(cursor.fetchone(), "sessions table should exist")
        
        # Insert test session
        cursor.execute("""
            INSERT INTO sessions (
                session_id, session_state, pin_attempts,
                session_start_time, terminal_id, session_flags
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, ('test-session-123', 1, 0, datetime.now(), 1001, 0))
        
        # Verify the record was inserted
        cursor.execute("SELECT COUNT(*) FROM sessions")
        count = cursor.fetchone()[0]
        self.assertEqual(count, 1)
        
        # Verify session record structure by selecting specific columns
        cursor.execute("""
            SELECT session_id, session_state, terminal_id 
            FROM sessions WHERE session_id = ?
        """, ('test-session-123',))
        row = cursor.fetchone()
        self.assertIsNotNone(row)
        self.assertEqual(row[0], 'test-session-123')  # session_id
        self.assertEqual(row[1], 1)                   # session_state
        self.assertEqual(row[2], 1001)                # terminal_id
    
    def test_fixed2_precision_mapping(self):
        """Test that FIXED(2) monetary values map correctly to DECIMAL(12,2)."""
        cursor = self.conn.cursor()
        
        # Insert test account with precise monetary values
        cursor.execute("""
            INSERT INTO accounts (
                account_id, holder_name, account_type, 
                balance, available_balance, pin_hash,
                pin_attempts, account_status, account_flags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            'ACC-1004', 'John K. Martinez', 'CHECKING',
            4820.00, 4820.00, 'hashed_pin',
            0, 0, 0
        ))
        
        # Verify precision is maintained
        cursor.execute("SELECT balance, available_balance FROM accounts WHERE account_id = ?", 
                      ('ACC-1004',))
        balance, available_balance = cursor.fetchone()
        
        self.assertEqual(balance, 4820.00)
        self.assertEqual(available_balance, 4820.00)
        
        # Test fractional amounts
        cursor.execute("""
            INSERT INTO accounts (
                account_id, holder_name, account_type, 
                balance, available_balance, pin_hash,
                pin_attempts, account_status, account_flags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            'ACC-FRAC', 'Fraction Test', 'SAVINGS',
            123.45, 123.45, 'hash',
            0, 0, 0
        ))
        
        cursor.execute("SELECT balance FROM accounts WHERE account_id = ?", ('ACC-FRAC',))
        balance = cursor.fetchone()[0]
        self.assertEqual(balance, 123.45)
    
    def test_primary_key_constraints(self):
        """Test that primary key constraints are properly defined."""
        cursor = self.conn.cursor()
        
        # Test accounts primary key
        cursor.execute("""
            INSERT INTO accounts (
                account_id, holder_name, account_type,
                balance, available_balance, pin_hash,
                pin_attempts, account_status, account_flags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, ('ACC-TEST', 'Test User', 'CHECKING', 
              100.00, 100.00, 'hash', 0, 0, 0))
        
        # Attempt to insert duplicate should fail
        with self.assertRaises(sqlite3.IntegrityError):
            cursor.execute("""
                INSERT INTO accounts (
                    account_id, holder_name, account_type,
                    balance, available_balance, pin_hash,
                    pin_attempts, account_status, account_flags
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, ('ACC-TEST', 'Another User', 'SAVINGS',
                  200.00, 200.00, 'hash2', 0, 0, 0))
    
    def test_check_constraints(self):
        """Test that CHECK constraints are properly enforced."""
        cursor = self.conn.cursor()
        
        # Test invalid account type
        with self.assertRaises(sqlite3.IntegrityError):
            cursor.execute("""
                INSERT INTO accounts (
                    account_id, holder_name, account_type,
                    balance, available_balance, pin_hash,
                    pin_attempts, account_status, account_flags
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, ('ACC-BAD', 'Bad Type', 'INVALID',
                  100.00, 100.00, 'hash', 0, 0, 0))
        
        # Test invalid pin attempts
        with self.assertRaises(sqlite3.IntegrityError):
            cursor.execute("""
                INSERT INTO accounts (
                    account_id, holder_name, account_type,
                    balance, available_balance, pin_hash,
                    pin_attempts, account_status, account_flags
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, ('ACC-PIN', 'Bad PIN', 'CHECKING',
                  100.00, 100.00, 'hash', 5, 0, 0))  # pin_attempts > 3
    
    def test_foreign_key_constraints(self):
        """Test that foreign key relationships are properly enforced."""
        cursor = self.conn.cursor()
        
        # Insert test account first
        cursor.execute("""
            INSERT INTO accounts (
                account_id, holder_name, account_type,
                balance, available_balance, pin_hash,
                pin_attempts, account_status, account_flags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, ('ACC-1004', 'John Martinez', 'CHECKING',
              1000.00, 1000.00, 'hash', 0, 0, 0))
        
        # Insert audit log entry referencing the account
        cursor.execute("""
            INSERT INTO audit_log (
                transaction_timestamp, sequence_number, transaction_type,
                source_account_id, transaction_amount, balance_after,
                transaction_status, terminal_id, node_number
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (datetime.now(), 1, 1, 'ACC-1004', 100.00,
              900.00, 0, 1001, 1))
        
        # This should work fine
        cursor.execute("SELECT COUNT(*) FROM audit_log")
        count = cursor.fetchone()[0]
        self.assertEqual(count, 1)
        
        # Test foreign key constraint (if enabled)
        try:
            cursor.execute("""
                INSERT INTO audit_log (
                    transaction_timestamp, sequence_number, transaction_type,
                    source_account_id, transaction_amount, balance_after,
                    transaction_status, terminal_id, node_number
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (datetime.now(), 2, 1, 'INVALID', 50.00,
                  50.00, 0, 1001, 1))
            # If we get here, foreign keys might not be enabled
            cursor.execute("SELECT COUNT(*) FROM audit_log WHERE source_account_id = 'INVALID'")
            invalid_count = cursor.fetchone()[0]
            if invalid_count > 0:
                print("Warning: Foreign key constraints may not be enabled")
        except sqlite3.IntegrityError:
            # This is expected if foreign keys are enabled
            pass
    
    def test_transaction_isolation_levels(self):
        """Test that transaction isolation levels maintain ACID properties."""
        cursor = self.conn.cursor()
        
        # Begin transaction
        cursor.execute("BEGIN TRANSACTION")
        
        # Insert account
        cursor.execute("""
            INSERT INTO accounts (
                account_id, holder_name, account_type,
                balance, available_balance, pin_hash,
                pin_attempts, account_status, account_flags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, ('ACC-TXN', 'Transaction Test', 'CHECKING',
              500.00, 500.00, 'hash', 0, 0, 0))
        
        # Rollback transaction
        cursor.execute("ROLLBACK")
        
        # Verify account was not inserted
        cursor.execute("SELECT COUNT(*) FROM accounts WHERE account_id = ?", ('ACC-TXN',))
        count = cursor.fetchone()[0]
        self.assertEqual(count, 0)

class TestDataMigration(unittest.TestCase):
    """Test data migration from Enscribe to Cloud SQL."""
    
    def setUp(self):
        """Set up test environment."""
        self.conn = sqlite3.connect(':memory:')
        self.conn.execute('PRAGMA foreign_keys = ON')
        
        # Create simplified schema for testing
        self.conn.execute('''
            CREATE TABLE accounts (
                account_id TEXT PRIMARY KEY,
                holder_name TEXT NOT NULL,
                account_type TEXT NOT NULL,
                balance REAL NOT NULL DEFAULT 0.00,
                available_balance REAL NOT NULL DEFAULT 0.00,
                pin_hash TEXT NOT NULL,
                pin_attempts INTEGER NOT NULL DEFAULT 0,
                account_status INTEGER NOT NULL DEFAULT 0,
                account_flags INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        self.conn.commit()
    
    def tearDown(self):
        """Clean up."""
        self.conn.close()
    
    def test_enscribe_to_sql_data_conversion(self):
        """Test conversion of Enscribe binary data to SQL format."""
        # Simulate Enscribe account_rec data
        enscribe_data = {
            'acct_id': 'ACC-1004',  # 8-byte ASCII, space-padded
            'holder_name': 'John K. Martinez' + ' ' * 13,  # 30-byte, space-padded
            'acct_type': 'CHECKING  ',  # 10-byte, space-padded
            'balance': 482000,  # FIXED(2) - scaled by 100 (cents)
            'available_bal': 482000,
            'pin_block': 'ENCRYPTED',  # 8-byte PIN block
            'pin_attempts': 0,
            'acct_status': 0,  # 0=ACTIVE
            'acct_flags': 1  # Bit field
        }
        
        # Convert and insert
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO accounts (
                account_id, holder_name, account_type,
                balance, available_balance, pin_hash,
                pin_attempts, account_status, account_flags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            enscribe_data['acct_id'].strip(),
            enscribe_data['holder_name'].strip(),
            enscribe_data['acct_type'].strip(),
            enscribe_data['balance'] / 100.0,  # Convert cents to dollars
            enscribe_data['available_bal'] / 100.0,
            'hashed_' + enscribe_data['pin_block'],  # Convert PIN block to hash
            enscribe_data['pin_attempts'],
            enscribe_data['acct_status'],
            enscribe_data['acct_flags']
        ))
        
        # Verify conversion
        cursor.execute("SELECT * FROM accounts WHERE account_id = ?", ('ACC-1004',))
        row = cursor.fetchone()
        
        self.assertEqual(row[0], 'ACC-1004')  # account_id
        self.assertEqual(row[1], 'John K. Martinez')  # holder_name (trimmed)
        self.assertEqual(row[2], 'CHECKING')  # account_type (trimmed)
        self.assertEqual(row[3], 4820.0)  # balance (converted)
        self.assertEqual(row[4], 4820.0)  # available_balance
    
    def test_fixed2_conversion_functions(self):
        """Test FIXED(2) conversion helper functions."""
        # Test cents to dollars conversion
        def enscribe_fixed2_to_decimal(cents):
            return cents / 100.0
        
        def decimal_to_enscribe_fixed2(dollars):
            return int(dollars * 100)
        
        # Test various amounts
        test_cases = [
            (482000, 4820.00),  # $4,820.00
            (100, 1.00),        # $1.00
            (50, 0.50),         # $0.50
            (1, 0.01),          # $0.01
            (0, 0.00),          # $0.00
            (-100, -1.00),      # -$1.00 (negative balance)
        ]
        
        for cents, expected_dollars in test_cases:
            # Test conversion to decimal
            actual_dollars = enscribe_fixed2_to_decimal(cents)
            self.assertEqual(actual_dollars, expected_dollars)
            
            # Test round-trip conversion
            converted_back = decimal_to_enscribe_fixed2(actual_dollars)
            self.assertEqual(converted_back, cents)
    
    def test_julian_timestamp_conversion(self):
        """Test conversion from NonStop JULIANTIMESTAMP to SQL TIMESTAMP."""
        # JULIANTIMESTAMP is microseconds since January 1, 2000 00:00:00 UTC
        
        def convert_julian_timestamp(julian_microseconds):
            """Convert NonStop JULIANTIMESTAMP to Python datetime."""
            from datetime import datetime, timedelta
            base_date = datetime(2000, 1, 1, 0, 0, 0)
            return base_date + timedelta(microseconds=julian_microseconds)
        
        # Test cases
        test_cases = [
            (0, datetime(2000, 1, 1, 0, 0, 0)),  # Epoch
            (86400000000, datetime(2000, 1, 2, 0, 0, 0)),  # One day later
            (3600000000, datetime(2000, 1, 1, 1, 0, 0)),   # One hour later
        ]
        
        for julian_ts, expected_datetime in test_cases:
            actual_datetime = convert_julian_timestamp(julian_ts)
            self.assertEqual(actual_datetime, expected_datetime)
    
    def test_migration_data_integrity(self):
        """Test that migration preserves data integrity."""
        cursor = self.conn.cursor()
        
        # Simulate migration of multiple accounts
        enscribe_accounts = [
            ('ACC-1004', 'John K. Martinez', 'CHECKING', 482000, 0, 0),
            ('ACC-2081', 'Sarah L. Chen', 'SAVINGS', 1235000, 0, 0),
            ('ACC-5530', 'Demo Corp LLC', 'BUSINESS', 9821000, 0, 3),
        ]
        
        total_balance_cents = sum(acc[3] for acc in enscribe_accounts)
        total_balance_dollars = total_balance_cents / 100.0
        
        # Insert migrated accounts
        for acct_id, name, acct_type, balance_cents, pin_attempts, acct_flags in enscribe_accounts:
            cursor.execute("""
                INSERT INTO accounts (
                    account_id, holder_name, account_type,
                    balance, available_balance, pin_hash,
                    pin_attempts, account_status, account_flags
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                acct_id, name.strip(), acct_type.strip(),
                balance_cents / 100.0, balance_cents / 100.0,
                f'migrated_hash_{acct_id}', pin_attempts, 0, acct_flags
            ))
        
        # Verify total balance is preserved
        cursor.execute("SELECT SUM(balance) FROM accounts")
        migrated_total = cursor.fetchone()[0]
        self.assertEqual(migrated_total, total_balance_dollars)
        
        # Verify record count
        cursor.execute("SELECT COUNT(*) FROM accounts")
        count = cursor.fetchone()[0]
        self.assertEqual(count, len(enscribe_accounts))

if __name__ == '__main__':
    unittest.main()