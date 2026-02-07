# SAP KMS Security Controls

## Overview

SAP Key Management Service (KMS) controls for managing cryptographic keys in SAP environments, including SAP Data Custodian, SAP HANA, S/4HANA, and cloud deployments.

## KMS-Specific Control Categories

### KM-001: Key Generation
**Category:** Cryptography & Key Management  
**Title:** Secure Key Generation Requirements  
**Description:** All cryptographic keys must be generated using approved cryptographic algorithms and secure random number generators.  
**Implementation:**
- Use FIPS 140-2 Level 3 certified HSM when available
- Minimum key lengths: AES-256, RSA-4096, ECC P-384
- Use SAP Data Custodian KMS for key generation when available
- Generate keys within HSM boundaries (never export in clear text)
**Validation:**
- Verify HSM certification level
- Audit key generation logs
- Confirm cryptographic algorithm compliance
**Compliance Mapping:** NIST SP 800-57, ISO 27001:2022 A.10.1.1, PCI-DSS 3.6

---

### KM-002: Key Storage
**Category:** Cryptography & Key Management  
**Title:** Secure Key Storage and Protection  
**Description:** Master keys (KEK - Key Encryption Keys) must be stored in tamper-resistant hardware security modules.  
**Implementation:**
- Store master keys in FIPS 140-2 Level 3 HSM
- Use SAP Data Custodian KMS for external key management
- Implement customer-controlled key management (BYOK/HYOK)
- Never store keys in application code or configuration files
- Encrypt Data Encryption Keys (DEK) with Key Encryption Keys (KEK)
**Validation:**
- Verify HSM storage of master keys
- Audit key access logs
- Confirm no plaintext keys in file systems
**Compliance Mapping:** NIST SP 800-57, PCI-DSS 3.5, GDPR Article 32

---

### KM-003: Key Lifecycle Management
**Category:** Cryptography & Key Management  
**Title:** Complete Key Lifecycle Control  
**Description:** Manage keys through their complete lifecycle: generation, activation, usage, rotation, deactivation, archival, and destruction.  
**Implementation:**
- Define key states: Pre-Active, Active, Deactivated, Destroyed, Compromised, Destroyed Compromised
- Automatic key rotation schedule (e.g., annually for KEK, quarterly for DEK)
- Pre-activation validation period
- Post-expiration archival period for decryption of historical data
- Secure key destruction after archival period
**Validation:**
- Review key lifecycle state transitions in KMS
- Verify rotation schedules are followed
- Audit key destruction logs
**Compliance Mapping:** NIST SP 800-57, ISO 27001:2022 A.10.1.2

---

### KM-004: Separation of Duties
**Category:** Access Control & Authentication  
**Title:** Role-Based Key Management Separation  
**Description:** Implement strict separation of duties between key administrators, key users, and auditors.  
**Implementation:**
- **Key Administrator**: Create/manage keys, assign permissions, NO access to encrypted data
- **Key User**: Use keys for encryption/decryption, NO administrative functions
- **System Auditor**: Read-only access to logs and reports, NO key access or data access
- **Service Administrator**: Manage users and roles, NO key management functions
- No single person should have multiple conflicting roles
**Validation:**
- Review role assignments in SAP Data Custodian KMS
- Verify no overlap of administrative and operational roles
- Audit access logs for role compliance
**Compliance Mapping:** ISO 27001:2022 A.6.1.2, SOC 2 CC6.3, PCI-DSS 7.1

---

### KM-005: Key Access Control
**Category:** Access Control & Authentication  
**Title:** Granular Key Access Permissions  
**Description:** Implement granular access control for cryptographic keys based on application context and user roles.  
**Implementation:**
- Use SAP KMS Groups to organize keys by application type
- Assign keys per application/tenant/landscape
- Implement least privilege access model
- Use technical users for application-to-KMS authentication
- Implement time-bound access for technical users (Active From/Active To)
**Validation:**
- Review key group assignments
- Audit user permissions against requirements
- Verify technical user time restrictions
**Compliance Mapping:** NIST SP 800-53 AC-3, ISO 27001:2022 A.5.15

---

### KM-006: Key Rotation
**Category:** Cryptography & Key Management  
**Title:** Periodic Key Rotation Policy  
**Description:** Regular rotation of cryptographic keys to limit exposure window in case of compromise.  
**Implementation:**
- Master keys (KEK): Rotate annually or on suspicion of compromise
- Data Encryption Keys (DEK): Rotate quarterly or after defined data volume threshold
- Automated rotation where supported
- Maintain ability to decrypt historical data during transition period
**Validation:**
- Monitor key age and usage metrics
- Verify rotation completion logs
- Test decryption of data encrypted with previous keys
**Compliance Mapping:** PCI-DSS 3.6.4, NIST SP 800-57

---

### KM-007: Key Backup and Recovery
**Category:** Data Protection  
**Title:** Secure Key Backup and Recovery Procedures  
**Description:** Maintain secure backups of key material to prevent data loss while maintaining security.  
**Implementation:**
- Backup keys within HSM using encrypted key wrapping
- Store backups in geographically separate HSM
- Document key recovery procedures
- Test recovery procedures regularly
- Maintain offline key escrow for critical systems (with multi-person control)
**Validation:**
- Test key recovery procedures quarterly
- Verify backup encryption
- Audit backup access logs
**Compliance Mapping:** ISO 27001:2022 A.8.13, NIST SP 800-57

---

### KM-008: Cryptographic Algorithm Standards
**Category:** Cryptography & Key Management  
**Title:** Approved Cryptographic Algorithms  
**Description:** Use only approved, contemporary cryptographic algorithms that are not deprecated.  
**Implementation:**
- **Symmetric Encryption**: AES-256-GCM, ChaCha20-Poly1305
- **Asymmetric Encryption**: RSA-4096, ECC P-384/P-521
- **Hash Functions**: SHA-256, SHA-384, SHA-512 (NO MD5, SHA-1)
- **Key Derivation**: PBKDF2, Argon2id, scrypt
- **TLS**: TLS 1.2+ with Perfect Forward Secrecy (PFS) cipher suites
**Validation:**
- Scan configurations for deprecated algorithms
- Review cipher suite configurations
- Audit algorithm usage in KMS
**Compliance Mapping:** NIST SP 800-175B, ISO 27001:2022 A.10.1.1, PCI-DSS 4.2

---

### KM-009: Key Usage Auditing
**Category:** Logging & Monitoring  
**Title:** Comprehensive Key Usage Logging  
**Description:** Log all key management operations and key usage for security monitoring and compliance.  
**Implementation:**
- Log all key lifecycle events (create, activate, rotate, deactivate, destroy)
- Log all key access attempts (successful and failed)
- Log key usage for encryption/decryption operations
- Retain logs per compliance requirements (typically 1-7 years)
- Forward logs to SIEM for correlation and alerting
- Implement tamper-proof log storage
**Validation:**
- Verify log completeness and integrity
- Test log forwarding to SIEM
- Review log retention configuration
**Compliance Mapping:** ISO 27001:2022 A.8.15, PCI-DSS 10.2, SOC 2 CC7.2

---

### KM-010: Integration with SAP HANA
**Category:** Application Security  
**Title:** Secure HANA-KMS Integration  
**Description:** Properly integrate SAP KMS with SAP HANA for data-at-rest encryption.  
**Implementation:**
- Use SAP HANA 2.0 SP05+ with Local Secure Store (LSS) support
- Configure HANA to retrieve KEK from SAP Data Custodian KMS
- Store DEK locally in HANA, encrypted with external KEK
- Encrypt data volumes and log volumes separately
- Use secure TLS 1.2+ for KMS-HANA communication
**Validation:**
- Verify HANA persistence encryption status
- Test key retrieval from external KMS
- Audit KMS-HANA communication logs
**Compliance Mapping:** SAP Security Baseline, ISO 27001:2022 A.10.1

---

### KM-011: Multi-Cloud Key Management
**Category:** Cryptography & Key Management  
**Title:** Consistent Key Management Across Cloud Providers  
**Description:** Maintain consistent key management practices across AWS, Azure, GCP and on-premises.  
**Implementation:**
- Use SAP Data Custodian KMS as central key management authority
- Integrate with cloud provider KMS (AWS KMS, Azure Key Vault, Google Cloud KMS)
- Implement BYOK/HYOK patterns where supported
- Maintain consistent key policies across environments
- Document cloud-specific integration patterns
**Validation:**
- Verify cross-cloud key policy consistency
- Test BYOK/HYOK implementation
- Audit multi-cloud key usage
**Compliance Mapping:** ISO 27001:2022 A.5.23, NIST SP 800-53 SC-12

---

### KM-012: Key Compromise Response
**Category:** Incident Response  
**Title:** Key Compromise Incident Response Procedures  
**Description:** Establish procedures for detecting and responding to potential key compromise.  
**Implementation:**
- Define indicators of potential key compromise
- Immediate key revocation procedures
- Emergency key rotation process
- Forensic investigation procedures
- Data re-encryption procedures
- Notification requirements (internal/external)
- Post-incident review process
**Validation:**
- Test key compromise response procedures annually
- Review incident response documentation
- Conduct tabletop exercises
**Compliance Mapping:** ISO 27001:2022 A.5.24, PCI-DSS 12.10

---

### KM-013: Secure Key Transport
**Category:** Cryptography & Key Management  
**Title:** Secure Transmission of Cryptographic Material  
**Description:** Protect keys during transmission between systems and services.  
**Implementation:**
- Use mutual TLS authentication for key transport
- Never transmit keys in plaintext
- Use key wrapping (encryption of keys with other keys)
- Implement certificate pinning where applicable
- Use secure channels for manual key transport (when unavoidable)
**Validation:**
- Verify TLS configuration and certificate validity
- Audit key transport logs
- Test mutual authentication mechanisms
**Compliance Mapping:** NIST SP 800-57, PCI-DSS 4.2

---

### KM-014: Key Deletion and Destruction
**Category:** Cryptography & Key Management  
**Title:** Secure Key Destruction Procedures  
**Description:** Ensure cryptographic keys are securely and irreversibly destroyed when no longer needed.  
**Implementation:**
- Define key retention period policy
- Implement secure deletion (cryptographic erasure)
- Overwrite key material multiple times
- Destroy physical media containing keys when decommissioned
- Document destruction events
- Maintain destruction audit trail
**Validation:**
- Verify destruction logging
- Test that destroyed keys cannot be recovered
- Audit destruction procedures compliance
**Compliance Mapping:** NIST SP 800-88, ISO 27001:2022 A.8.10, PCI-DSS 3.3

---

### KM-015: Key Policy Enforcement
**Category:** Compliance & Governance  
**Title:** Automated Key Policy Enforcement  
**Description:** Use policy engines to automatically enforce key management policies.  
**Implementation:**
- Define key policies in SAP Data Custodian KMS
- Automate policy enforcement (key rotation, access restrictions)
- Implement key usage constraints (purpose limitation)
- Block non-compliant key operations
- Alert on policy violations
**Validation:**
- Test policy enforcement mechanisms
- Review policy violation alerts and responses
- Audit policy configuration
**Compliance Mapping:** ISO 27001:2022 A.5.1, SOC 2 CC3.2

---

## SAP-Specific Integration Points

### HANA Integration
- Persistence Encryption (data and log volumes)
- Local Secure Store (LSS) configuration
- External Key Management Service integration
- Root key and encryption key hierarchy

### S/4HANA Integration
- Application-level encryption
- Sensitive field encryption
- SecureFS integration
- Data masking with UI Masking add-on

### Cloud Integration (BTP)
- Multi-tenancy key isolation
- Service-specific key management
- Cloud Connector security
- Identity authentication integration

### Data Custodian Features
- FIPS 140-2 Level 3 certification
- Customer-controlled key management
- Audit and compliance reporting
- Data governance capabilities
- Cloud data protection
