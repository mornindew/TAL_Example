# ATM Transaction Processing System — TAL/NonStop Source

Authentic TAL (Transaction Application Language) source code for a
large-scale banking ATM transaction processing system targeting the
HPE NonStop (formerly Tandem) fault-tolerant platform.

---

## Prerequisites

| Component | Minimum version |
|---|---|
| HPE NonStop NS-series or X-series | L-series or J-series |
| TAL compiler | G06.29 or later |
| BIND linker | G06.29 or later |
| NonStop TMF | G06 or later |
| Enscribe | Any supported release |
| PATHWAY | Any supported release |
| EMS | Any supported release |

To run without physical hardware, use the **HPE NonStop Development
Environment (NSDE)** — a virtual NonStop environment available from HPE.

---

## Source files

| File | Description |
|---|---|
| `ATMDEF.TAL` | Shared `LITERAL`, `STRUCT` definitions; sourced by all units |
| `DBACCESS.TAL` | Enscribe file I/O — `OPEN`, keyed `READ`, `WRITEUPDATE`, audit `WRITE` |
| `SESSION.TAL` | Session state machine and TMF transaction lifecycle wrappers |
| `LOGGER.TAL` | EMS event logging and Enscribe audit trail (`PROC WRITE_AUDIT_LOG`) |
| `TRANSACT.TAL` | Core transaction PROCs: `DEBIT_ACCOUNT`, `CREDIT_ACCOUNT`, `TRANSFER_FUNDS`, `GET_ACCOUNT_BALANCE` |
| `CARDPIN.TAL` | Card reader interface and EPP PIN entry handler (`PROC VERIFY_PIN`) |
| `ATMSVR.TAL` | PATHWAY server process main loop — request dispatcher and all message handlers |
| `BUILD.TAL` | TACL macro: compiles all units in dependency order |
| `BINDFILE.TAL` | BIND linker input — links all object files into the server executable |
| `SETUPDB.TAL` | FUP + PATHCOM script: creates Enscribe files, loads seed data, configures PATHWAY |

---

## Build and deploy

### 1. Copy source to the NonStop Guardian filesystem

```
FTP $DATA1.ATMSYS  (or use SFTP / NonStop Toolkit for Eclipse)
PUT ATMDEF.TAL
PUT DBACCESS.TAL
PUT SESSION.TAL
PUT LOGGER.TAL
PUT TRANSACT.TAL
PUT CARDPIN.TAL
PUT ATMSVR.TAL
PUT BUILD.TAL
PUT BINDFILE.TAL
PUT SETUPDB.TAL
```

### 2. Create the Enscribe database and configure PATHWAY

```tacl
> OBEY $DATA1.ATMSYS.SETUPDB
```

### 3. Compile and link

```tacl
> OBEY $DATA1.ATMSYS.BUILD
```

This produces the executable: `$SYSTEM.ATMSYS.ATMSVR`

### 4. Start the PATHWAY server class

```tacl
> PATHCOM $ATMPATH
  START SERVERCLASS ATMCLASS
END
```

### 5. Verify the server is running

```tacl
> STATUS $ATMPATH
> PATHCOM $ATMPATH
  STATUS SERVERCLASS ATMCLASS
END
```

---

## TAL procedure map

Every TAL `PROC` in this system corresponds directly to a function in the
original JavaScript implementation:

| TAL PROC | JS function | Module |
|---|---|---|
| `OPEN_ACCOUNT_DB` | `getAccount()` init | `DBACCESS.TAL` |
| `READ_ACCOUNT_RECORD` | `getAccount()` | `DBACCESS.TAL` |
| `READ_ACCOUNT_FOR_UPDATE` | `getAccount()` + lock | `DBACCESS.TAL` |
| `UPDATE_ACCOUNT_RECORD` | in-place object mutation | `DBACCESS.TAL` |
| `WRITE_AUDIT_RECORD` | `recordTransaction()` | `DBACCESS.TAL` |
| `INIT_SESSION` | `resetSession()` | `SESSION.TAL` |
| `BEGIN_TMF_TRANSACTION` | `beginTransaction()` | `SESSION.TAL` |
| `COMMIT_TMF_TRANSACTION` | `endTransaction()` | `SESSION.TAL` |
| `ABORT_TMF_TRANSACTION` | implicit abort path | `SESSION.TAL` |
| `END_SESSION` | `cancelSession()` | `SESSION.TAL` |
| `WRITE_EMS_EVENT` | `addLog()` | `LOGGER.TAL` |
| `LOG_INFO` / `LOG_WARN` / `LOG_ERROR` | `logInfo()` / `logWarn()` / `logErr()` | `LOGGER.TAL` |
| `LOG_TXN_COMMIT` | `logOk('ENDTRANSACTION...')` | `LOGGER.TAL` |
| `LOG_TXN_ABORT` | `logErr('ABORTTRANSACTION...')` | `LOGGER.TAL` |
| `LOG_PIN_FAILURE` | `logErr('PIN_VERIFY: FAILED...')` | `LOGGER.TAL` |
| `LOG_ACCOUNT_LOCKED` | `logErr('ACCOUNT_LOCKED...')` | `LOGGER.TAL` |
| `VERIFY_PIN` | `verifyPin()` | `TRANSACT.TAL` |
| `DEBIT_ACCOUNT` | `debitAccount()` | `TRANSACT.TAL` |
| `CREDIT_ACCOUNT` | `creditAccount()` | `TRANSACT.TAL` |
| `TRANSFER_FUNDS` | `transferFunds()` | `TRANSACT.TAL` |
| `GET_ACCOUNT_BALANCE` | `getAccountBalance()` | `TRANSACT.TAL` |
| `PROCESS_CARD_INSERT` | `insertCard()` | `CARDPIN.TAL` |
| `PROCESS_PIN_ENTRY` | `pinSubmit()` | `CARDPIN.TAL` |
| `LOCK_ACCOUNT` | lockout logic in `pinSubmit()` | `CARDPIN.TAL` |
| `EJECT_CARD` | `cancelSession()` card eject | `CARDPIN.TAL` |
| `ATM_SERVER_MAIN` | `boot()` + event loop | `ATMSVR.TAL` |
| `DISPATCH_REQUEST` | `switch(msg_type)` dispatch | `ATMSVR.TAL` |
| `HANDLE_WITHDRAW` | `execWithdraw()` | `ATMSVR.TAL` |
| `HANDLE_DEPOSIT` | `execDeposit()` | `ATMSVR.TAL` |
| `HANDLE_TRANSFER` | `execTransfer()` | `ATMSVR.TAL` |
| `HANDLE_BALANCE_INQ` | `showBalance()` | `ATMSVR.TAL` |
| `HANDLE_SESSION_END` | `cancelSession()` | `ATMSVR.TAL` |

---

## TMF transaction lifecycle

Every mutating PROC follows the NonStop ACID pattern:

```tal
CALL BEGIN_TMF_TRANSACTION(tmf_status);
IF tmf_status <> STATUS_SUCCESS THEN
BEGIN
  .status := STATUS_ERR_TMF;
  RETURN;
END;

CALL READ_ACCOUNT_FOR_UPDATE(acct_id, acct_buf, db_status);
IF db_status <> STATUS_SUCCESS THEN
BEGIN
  CALL ABORT_TMF_TRANSACTION;        ! Rolls back all Enscribe updates
  .status := db_status;
  RETURN;
END;

! ... mutate acct_buf fields ...

CALL UPDATE_ACCOUNT_RECORD(acct_buf, db_status);
IF db_status <> STATUS_SUCCESS THEN
BEGIN
  CALL ABORT_TMF_TRANSACTION;
  .status := db_status;
  RETURN;
END;

CALL COMMIT_TMF_TRANSACTION(tmf_status);  ! Durable commit
.status := tmf_status;
```

---

## Demo account data

| Account key | Holder | Type | Balance | PIN |
|---|---|---|---|---|
| `ACC-1004` | John K. Martinez | CHECKING | $4,820.00 | [SECURE_PIN_DEMO1] |
| `ACC-2081` | Sarah L. Chen | SAVINGS | $12,350.00 | [SECURE_PIN_DEMO2] |
| `ACC-5530` | Demo Corp LLC | BUSINESS | $98,210.00 | [SECURE_PIN_DEMO3] |

**⚠️ Security Notice**: The PIN values shown above are secure placeholders. For testing and development:

### Dynamic test data generation procedures

1. **Runtime PIN generation**: Generate random 4-digit PINs programmatically during test setup
2. **Secure test environment**: Use environment variables or secure configuration files for test credentials
3. **Test data isolation**: Create separate test databases with non-production data
4. **PIN rotation**: Implement automatic PIN rotation for long-running test environments

Example test data setup:
```tal
! Generate secure test PINs at runtime
CALL GENERATE_RANDOM_PIN(test_pin_1);  ! Returns random 4-digit PIN
CALL GENERATE_RANDOM_PIN(test_pin_2);
CALL GENERATE_RANDOM_PIN(test_pin_3);

! Load into test accounts
CALL CREATE_TEST_ACCOUNT("ACC-TEST1", "Test User 1", test_pin_1);
CALL CREATE_TEST_ACCOUNT("ACC-TEST2", "Test User 2", test_pin_2);
CALL CREATE_TEST_ACCOUNT("ACC-TEST3", "Test User 3", test_pin_3);
```

---

## Transaction limits

| Type | Limit |
|---|---|
| Withdrawal | $1,000.00 |
| Deposit | $50,000.00 |
| Transfer | $25,000.00 |
| Max PIN failures | 3 (then account locked) |

---

## Notes on production deployment

- **PIN security**: `VERIFY_PIN` in this source does a direct byte comparison
  for clarity. Production deployments must replace this with an HSM call
  (`TANDEM_HSM_VERIFY_PIN`) so the plaintext PIN never leaves the EPP/HSM
  boundary (ISO 9564 requirement).

- **Dual-node failover**: Deploy the PATHWAY ServerClass across both nodes
  of a NonStop pair. TMF and Enscribe handle automatic recovery; no
  application code changes are required.

- **Enscribe mirroring**: Configure `$DATA1` as a mirrored disk volume so
  the ACCOUNTS and AUDITLOG files survive a single disk failure.

- **FIXED(2) arithmetic**: All monetary amounts are stored and computed as
  `FIXED(2)` (scaled integers, factor 100). Never use floating-point for
  financial calculations on NonStop.