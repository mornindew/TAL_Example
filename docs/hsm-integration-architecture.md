# HSM Integration Architecture

## Overview

This document defines the architecture for integrating Hardware Security Modules (HSM) with the ATM Transaction Processing System to replace the current plaintext PIN verification mechanism. The integration ensures that PINs never exist in plaintext within the application boundary, meeting ISO 9564 requirements for secure PIN handling.

## Current State Analysis

### Existing VERIFY_PIN Implementation

The current implementation in `TRANSACT.TAL` performs plaintext PIN comparison:

```tal
! Compare entered PIN against stored PIN block (4 bytes)
! Production: replace with HSM call:
!   CALL TANDEM_HSM_VERIFY_PIN(entered_pin, acct_buf.pin_block, match);
match := TRUE;
FOR i := 0 TO 3 DO
BEGIN
  IF entered_pin[i] <> acct_buf.pin_block[i] THEN
    match := FALSE;
END;
```

### Security Vulnerability Analysis

The current implementation has critical security vulnerability issues:
- PINs are stored in plaintext in the account database
- PIN comparison occurs in application memory
- PINs traverse the application boundary in plaintext
- No cryptographic protection during PIN processing
- Violates ISO 9564 requirements for PIN security

### Current PIN Flow in CARDPIN.TAL

1. EPP (Encrypted PIN Pad) captures PIN entry
2. PIN block transmitted to application
3. `PROCESS_PIN_ENTRY` calls `VERIFY_PIN`
4. Plaintext comparison performed in application memory

## HSM Integration Approach

### Architecture Principles

1. **Zero Plaintext Exposure**: PINs never exist in plaintext within application boundary
2. **Cryptographic Isolation**: All PIN operations performed within HSM security boundary
3. **ISO 9564 Compliance**: Full adherence to international PIN security standards
4. **Minimal Application Changes**: Preserve existing TAL procedure interfaces
5. **Fault Tolerance**: Maintain NonStop platform reliability characteristics

### HSM Security Boundary

```
┌─────────────────────────────────────────────────────────────┐
│                    Application Boundary                     │
│  ┌─────────────┐    ┌──────────────┐    ┌─────────────────┐ │
│  │   EPP       │    │  CARDPIN.TAL │    │  TRANSACT.TAL   │ │
│  │ (PIN Entry) │───▶│              │───▶│   VERIFY_PIN    │ │
│  └─────────────┘    └──────────────┘    └─────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────┐
│                     HSM Security Boundary                   │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │              Hardware Security Module                   │ │
│  │  • PIN Block Decryption                                │ │
│  │  • PIN Verification                                    │ │
│  │  • Key Management                                      │ │
│  │  • Cryptographic Operations                            │ │
│  └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## Google Cloud HSM Integration

### Google Cloud KMS Integration

**Architecture Components:**
- Google Cloud HSM for key management
- Cloud KMS for cryptographic operations
- PKCS#11 interface for NonStop integration
- Secure API gateway for HSM communication

**Implementation Approach:**

1. **Cloud KMS Setup**
   - Create dedicated key ring for ATM operations
   - Generate master keys for PIN encryption
   - Configure key rotation policies
   - Set up access controls and authentication

2. **NonStop Integration**
   - Install Google Cloud SDK on NonStop system
   - Configure PKCS#11 provider for Cloud HSM
   - Implement secure communication channel
   - Set up authentication credentials

3. **PIN Verification Flow**
   ```
   EPP → Encrypted PIN Block → NonStop Application → 
   Cloud HSM API → PIN Verification → Result
   ```

**Benefits:**
- Managed key lifecycle
- Automatic key rotation
- Global availability
- Compliance certifications (FIPS 140-2 Level 3)
- Integration with Google Cloud security services

**Considerations:**
- Network latency for HSM calls
- Internet connectivity requirements
- Cloud service dependencies
- Data residency requirements

## External HSM Integration

### Dedicated network HSM

**Architecture Components:**
- Network-attached HSM appliances (external HSM)
- network HSM clusters for high availability
- PKCS#11 or proprietary API interface
- Redundant HSM configuration
- Secure network communication

**Implementation Options:**

1. **Thales Luna Network HSM**
   - FIPS 140-2 Level 3 certified
   - High availability clustering
   - PKCS#11 interface
   - dedicated HSM appliance

2. **Utimaco Network HSM**
   - Common Criteria EAL4+ certified
   - Network-based deployment
   - Custom API integration
   - High-performance cryptographic operations

3. **SafeNet Network HSM**
   - FIPS 140-2 Level 3 compliance
   - Load balancing capabilities
   - Secure key storage
   - Tamper detection and response

**Network HSM Architecture:**
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   NonStop       │    │  Secure Network │    │   network HSM   │
│   Application   │◄──►│   Connection    │◄──►│   Cluster       │
│                 │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

**Benefits:**
- On-premises control
- Dedicated hardware resources
- No cloud dependencies
- Customizable security policies
- Direct network connectivity

## PIN Verification Workflow

### Enhanced VERIFY_PIN Procedure

**New HSM-Integrated workflow:**

1. **PIN Entry phase**
   - Customer enters PIN on EPP
   - EPP encrypts PIN under working key
   - Encrypted PIN block transmitted to application

2. **HSM Verification phase**
   ```tal
   PROC VERIFY_PIN(acct_id, encrypted_pin_block, .status) PUBLIC;
     STRING acct_id[0:7];
     STRING encrypted_pin_block[0:7];  ! ISO-0 PIN block from EPP
     INT    .status;
   BEGIN
     STRUCT acct_buf (* = account_rec);
     INT    db_status;
     INT    hsm_status;
     INT    verification_result;

     ! Read account record for stored PIN reference
     CALL READ_ACCOUNT_RECORD(acct_id, acct_buf, db_status);
     IF db_status <> STATUS_SUCCESS THEN
     BEGIN
       .status := STATUS_ERR_NOT_FOUND;
       RETURN;
     END;

     ! HSM PIN verification call
     CALL HSM_VERIFY_PIN_BLOCK(encrypted_pin_block,
                               acct_buf.pin_reference,
                               verification_result,
                               hsm_status);

     IF hsm_status <> HSM_STATUS_SUCCESS THEN
     BEGIN
       CALL LOG_ERROR("HSM verification failed", 23);
       .status := STATUS_ERR_HSM_FAILURE;
       RETURN;
     END;

     .status := IF verification_result = 1 THEN 
                   STATUS_SUCCESS 
                ELSE 
                   STATUS_ERR_PIN_FAIL;
   END;
   ```

3. **Security Boundary Enforcement**
   - PIN never decrypted in application memory
   - All cryptographic operations within HSM
   - Secure key management and storage
   - audit logging of all HSM operations

### PIN Block Format (ISO 9564)

**Format 0 (ISO-0) PIN Block:**
```
PIN Block = PIN || Filler || PAN
Where:
- PIN: 4-digit customer PIN
- Filler: Random padding
- PAN: Primary Account Number (masked)
```

**Encryption Process:**
1. Format PIN according to ISO 9564-1
2. Encrypt using working key derived from master key
3. Transmit encrypted PIN block to HSM
4. HSM decrypts and verifies against stored reference

## ISO 9564 Compliance

### Standard Requirements

**ISO 9564-1: PIN Management and Security**
- PIN never exist in plaintext outside secure cryptographic device
- PIN verification performed within secure boundary
- Key management according to ISO 11568
- Audit trail for all PIN operations

**ISO 9564-2: Approved Algorithms**
- Triple DES or AES encryption
- Secure key derivation functions
- Approved random number generation
- Cryptographic key separation

### Compliance Implementation

1. **PIN Encryption**
   - Use approved encryption algorithms (AES-256, 3DES)
   - Implement secure key derivation
   - Ensure proper key separation

2. **Key Management**
   - Master key stored in HSM
   - Working keys derived securely
   - Key rotation policies implemented
   - Key escrow and recovery procedures

3. **Audit and Logging**
   - Log all PIN verification attempts
   - Record HSM operations
   - Maintain tamper detection logs
   - Implement security event monitoring

## Security Architecture

### key hierarchy

The security architecture implements a comprehensive key hierarchy to ensure proper cryptographic separation:

```
Master Key (HSM Root)
    │
    ├── PIN Encryption Key
    │   └── Working Keys (per terminal/session)
    │
    ├── Database Encryption Key
    │   └── Account Data Encryption
    │
    └── Audit Encryption Key
        └── Log File Encryption
```

### Access Control

**HSM Access Controls:**
- Role-based authentication
- Multi-factor authentication for administrative access
- Separation of duties for key management
- Time-based access restrictions

**Application Integration:**
- Service account authentication
- API key management
- Network access controls
- Certificate-based authentication

### Tamper Detection

**HSM Tamper Response:**
- Automatic key zeroization
- Security event logging
- Administrative notification
- Service interruption procedures

**Monitoring and Alerting:**
- Real-time HSM status monitoring
- Performance metrics tracking
- Security event correlation
- Automated incident response

### Secure Communication

The architecture ensures secure communication between all components through:
- Encrypted channels for all HSM communication
- Certificate-based authentication
- audit logging for all security events
- Comprehensive monitoring and alerting

## Implementation Plan

### phase 1: Infrastructure Setup (Weeks 1-4)

**Google Cloud HSM Path:**
1. Set up Google Cloud KMS key rings
2. Configure Cloud HSM instances
3. Install Google Cloud SDK on NonStop
4. Configure network connectivity and security

**External HSM Path:**
1. Procure and install HSM hardware
2. Configure network connectivity
3. Set up HSM clustering and redundancy
4. Install HSM client software on NonStop

### phase 2: Integration Development (Weeks 5-8)

1. **HSM Interface Development**
   - Implement HSM communication layer
   - Develop PKCS#11 integration
   - Create error handling and retry logic
   - Build monitoring and logging

2. **VERIFY_PIN Modification**
   - Replace plaintext comparison with HSM calls
   - Update error handling for HSM failures
   - Implement fallback procedures
   - Add performance monitoring

3. **Database Schema Updates**
   - Replace plaintext PIN storage with encrypted references
   - Implement secure PIN reference generation
   - Update account creation procedures
   - migration existing PIN data

### phase 3: testing and Validation (Weeks 9-12)

1. **Security testing**
   - Penetration testing of HSM integration
   - Cryptographic validation
   - ISO 9564 compliance verification
   - Performance testing under load

2. **Integration testing**
   - End-to-end PIN verification testing
   - Failover and recovery testing
   - HSM failure simulation
   - Network connectivity testing

3. **User Acceptance testing**
   - ATM terminal integration testing
   - Customer PIN entry validation
   - Transaction processing verification
   - Performance benchmarking

### phase 4: deployment and migration (Weeks 13-16)

1. **Production deployment**
   - Deploy HSM infrastructure
   - Configure production security policies
   - Implement monitoring and alerting
   - Set up backup and recovery procedures

2. **Data migration**
   - migration existing PIN data to HSM
   - Update account records with PIN references
   - Validate data integrity
   - Implement rollback procedures

3. **Go-Live and Monitoring**
   - Enable HSM PIN verification
   - Monitor system performance
   - Track security metrics
   - Provide operational support

## Risk Assessment

### Technical Risks

**High Risk:**
- HSM hardware failure or unavailability
- Network connectivity issues affecting HSM access
- Performance degradation due to HSM latency
- Integration complexity with legacy TAL code

**Mitigation Strategies:**
- Implement HSM redundancy and clustering
- Design robust error handling and fallback procedures
- Conduct thorough performance testing
- Maintain comprehensive rollback capabilities

### Security Risks

**High Risk:**
- Key compromise during migration
- HSM configuration vulnerabilities
- Network security weaknesses
- Insider threats to HSM access

**Mitigation Strategies:**
- Implement secure key migration procedures
- Follow HSM security best practices
- Use encrypted communication channels
- Implement strong access controls and monitoring

### Operational Risks

**Medium Risk:**
- Increased operational complexity
- Staff training requirements
- Vendor dependency for HSM support
- Compliance audit requirements

**Mitigation Strategies:**
- Develop comprehensive operational procedures
- Provide extensive staff training
- Establish vendor support agreements
- Implement compliance monitoring tools

### Business Risks

**Medium Risk:**
- Customer service disruption during migration
- Increased operational costs
- Regulatory compliance gaps
- Project timeline delays

**Mitigation Strategies:**
- Plan migration during low-traffic periods
- Conduct cost-benefit analysis
- Engage compliance experts early
- Implement agile project management practices

---

**Document Version:** 1.0  
**Last Updated:** 2024-01-15  
**Next Review:** 2024-04-15  
**Owner:** ATM Security Architecture Team  
**Approvers:** CISO, CTO, Compliance Officer