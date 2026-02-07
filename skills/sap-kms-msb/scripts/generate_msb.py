#!/usr/bin/env python3
"""
MSB Document Generator

Generates Minimum Security Baseline documents from templates with customizable
parameters for different environments and compliance frameworks.
"""

import json
from datetime import datetime
from typing import Dict, List, Optional
import argparse


class MSBGenerator:
    """Generate MSB documents with customizable parameters."""
    
    def __init__(self):
        self.template_sections = [
            "executive_summary",
            "asset_inventory",
            "access_control",
            "identity_management",
            "cryptography_key_mgmt",
            "network_security",
            "system_hardening",
            "logging_monitoring",
            "data_protection",
            "application_security",
            "compliance_governance",
            "incident_response",
            "implementation_guidance",
            "maintenance_review",
            "roles_responsibilities",
            "references"
        ]
    
    def generate_document(
        self,
        system_name: str,
        system_type: str = "SAP KMS",
        environment: str = "Production",
        risk_level: str = "High",
        compliance_frameworks: List[str] = None,
        include_sections: List[str] = None,
        output_format: str = "markdown"
    ) -> str:
        """
        Generate MSB document with specified parameters.
        
        Args:
            system_name: Name of the system/service
            system_type: Type of system (e.g., 'SAP KMS', 'SAP HANA', 'S/4HANA')
            environment: Environment type (Production, Development, QA)
            risk_level: Risk classification (Low, Moderate, High)
            compliance_frameworks: List of frameworks (ISO27001, PCI-DSS, etc.)
            include_sections: List of sections to include (None = all)
            output_format: Output format (markdown, json, html)
        
        Returns:
            Generated MSB document as string
        """
        if compliance_frameworks is None:
            compliance_frameworks = ["ISO 27001:2022", "NIST SP 800-53"]
        
        if include_sections is None:
            include_sections = self.template_sections
        
        doc = self._generate_header(system_name, system_type, environment, risk_level)
        
        if "executive_summary" in include_sections:
            doc += self._generate_executive_summary(
                system_name, system_type, environment, risk_level, compliance_frameworks
            )
        
        if "asset_inventory" in include_sections:
            doc += self._generate_asset_inventory(system_name, system_type, environment)
        
        if "cryptography_key_mgmt" in include_sections:
            doc += self._generate_key_management_section(system_type)
        
        if "access_control" in include_sections:
            doc += self._generate_access_control_section()
        
        if "logging_monitoring" in include_sections:
            doc += self._generate_logging_section()
        
        if "compliance_governance" in include_sections:
            doc += self._generate_compliance_section(compliance_frameworks)
        
        # Add other sections as placeholders
        for section in include_sections:
            if section not in [
                "executive_summary", "asset_inventory", "cryptography_key_mgmt",
                "access_control", "logging_monitoring", "compliance_governance"
            ]:
                doc += f"\n\n## {section.replace('_', ' ').title()}\n\n"
                doc += "[TO BE COMPLETED - Section placeholder]\n"
        
        doc += self._generate_footer()
        
        return doc
    
    def _generate_header(
        self, system_name: str, system_type: str, environment: str, risk_level: str
    ) -> str:
        """Generate document header."""
        date = datetime.now().strftime("%Y-%m-%d")
        return f"""# Minimum Security Baseline (MSB)
## {system_name}

**Document Information:**
- **System Name:** {system_name}
- **System Type:** {system_type}
- **Environment:** {environment}
- **Risk Level:** {risk_level}
- **Version:** 1.0
- **Date:** {date}
- **Status:** Draft

---

"""
    
    def _generate_executive_summary(
        self,
        system_name: str,
        system_type: str,
        environment: str,
        risk_level: str,
        frameworks: List[str]
    ) -> str:
        """Generate executive summary section."""
        frameworks_str = ", ".join(frameworks)
        return f"""## 1. Executive Summary

### 1.1 Purpose
This Minimum Security Baseline (MSB) document defines the essential security controls and configurations required for **{system_name}** ({system_type}) in the **{environment}** environment. This baseline ensures consistent security posture and compliance with organizational and regulatory requirements.

### 1.2 Scope
This MSB applies to:
- All {system_type} instances in {environment}
- Associated infrastructure and supporting systems
- Administrative and operational access
- Key lifecycle management operations

### 1.3 Risk Classification
**Risk Level:** {risk_level}

This classification determines:
- Required control rigor
- Audit frequency
- Incident response priority
- Access approval requirements

### 1.4 Compliance Alignment
This baseline aligns with the following frameworks:
{self._format_list(frameworks)}

### 1.5 Document Authority
This baseline is approved by:
- Chief Information Security Officer (CISO)
- System Owner
- Compliance Officer

"""
    
    def _generate_asset_inventory(
        self, system_name: str, system_type: str, environment: str
    ) -> str:
        """Generate asset inventory section."""
        return f"""## 2. Asset Inventory

### 2.1 System Classification

| Attribute | Value |
|-----------|-------|
| System Name | {system_name} |
| System Type | {system_type} |
| Environment | {environment} |
| Criticality | Critical |
| Data Classification | Highly Sensitive |
| Availability Requirement | 99.9% |

### 2.2 Components

#### 2.2.1 Core Components
- Key Management Service (KMS) servers
- Hardware Security Modules (HSM)
- Key administration interfaces
- Audit logging infrastructure

#### 2.2.2 Supporting Infrastructure
- Database servers
- Application servers
- Network infrastructure
- Backup systems

### 2.3 Data Assets
- Master encryption keys (KEK)
- Data encryption keys (DEK)
- Cryptographic certificates
- Key metadata and policies
- Audit logs and compliance records

"""
    
    def _generate_key_management_section(self, system_type: str) -> str:
        """Generate cryptography and key management section."""
        return """## 3. Cryptography & Key Management

### 3.1 Key Generation (KM-001)

**Control Requirements:**
- Use FIPS 140-2 Level 3 certified HSM
- Minimum key strengths: AES-256, RSA-4096, ECC P-384
- Generate keys within HSM security boundary
- Implement secure random number generation

**Implementation:**
1. Configure SAP Data Custodian KMS for key generation
2. Verify HSM certification and initialization
3. Document key generation procedures
4. Test key generation process

**Validation:**
- Review key generation logs
- Verify cryptographic algorithm compliance
- Confirm HSM certification

### 3.2 Key Storage (KM-002)

**Control Requirements:**
- Store master keys (KEK) in FIPS 140-2 Level 3 HSM
- Implement customer-controlled key management (BYOK/HYOK)
- Encrypt all data encryption keys (DEK) with KEK
- Never store keys in plaintext

**Implementation:**
1. Configure SAP Data Custodian KMS storage
2. Establish key wrapping for DEK encryption
3. Implement access controls on HSM
4. Document key storage architecture

**Validation:**
- Verify HSM storage of all master keys
- Audit key access patterns
- Confirm no plaintext keys in file systems

### 3.3 Key Lifecycle Management (KM-003)

**Control Requirements:**
- Manage complete key lifecycle: Generation → Active → Deactivated → Destroyed
- Implement automatic key rotation
- Maintain key archival for historical data decryption
- Secure key destruction after retention period

**Implementation:**
1. Define key state transitions in KMS
2. Configure rotation schedules:
   - KEK: Annual rotation
   - DEK: Quarterly rotation
3. Establish archival policies
4. Document destruction procedures

**Validation:**
- Review key lifecycle state transitions
- Verify rotation schedule compliance
- Audit key destruction events

### 3.4 Separation of Duties (KM-004)

**Control Requirements:**
- Key Administrator: Manage keys, NO data access
- Key User: Use keys for operations, NO admin functions
- Auditor: Read logs only, NO key or data access
- System Administrator: Manage users, NO key functions

**Implementation:**
1. Create role definitions in SAP Data Custodian KMS
2. Assign users to appropriate roles
3. Enforce role separation policies
4. Regular access reviews

**Validation:**
- Review role assignments quarterly
- Verify no conflicting role combinations
- Audit role-based access logs

### 3.5 Key Access Control (KM-005)

**Control Requirements:**
- Implement granular key access by application/tenant
- Use KMS Groups for key organization
- Apply least privilege principle
- Time-bound access for technical users

**Implementation:**
1. Create KMS Groups per application
2. Assign keys to appropriate groups
3. Configure technical user time restrictions
4. Implement approval workflows

**Validation:**
- Review group and key assignments
- Audit access permission changes
- Verify technical user time bounds

### 3.6 Cryptographic Standards (KM-008)

**Approved Algorithms:**
- **Symmetric:** AES-256-GCM, ChaCha20-Poly1305
- **Asymmetric:** RSA-4096, ECC P-384/P-521
- **Hash:** SHA-256, SHA-384, SHA-512
- **TLS:** TLS 1.2+ with PFS cipher suites

**Prohibited Algorithms:**
- MD5, SHA-1 (deprecated)
- DES, 3DES (insufficient key length)
- RSA < 2048 bits
- TLS 1.0, TLS 1.1

"""
    
    def _generate_access_control_section(self) -> str:
        """Generate access control section."""
        return """## 4. Access Control & Authentication

### 4.1 User Access Management

**Control Requirements:**
- Implement role-based access control (RBAC)
- Enforce principle of least privilege
- Mandatory multi-factor authentication (MFA)
- Regular access reviews (quarterly)

**Implementation:**
1. Define roles and permissions matrix
2. Configure MFA for all administrative access
3. Establish access request and approval process
4. Schedule quarterly access reviews

### 4.2 Privileged Access Management

**Control Requirements:**
- Separate privileged accounts from standard accounts
- Just-in-time (JIT) privileged access
- Session recording for privileged operations
- Privileged access review and approval

**Implementation:**
1. Create dedicated privileged accounts
2. Implement privileged access management (PAM) solution
3. Configure session recording
4. Establish approval workflows

### 4.3 Service Account Management

**Control Requirements:**
- Document all service accounts and their purposes
- Implement service account rotation
- Monitor service account usage
- Disable unused service accounts

"""
    
    def _generate_logging_section(self) -> str:
        """Generate logging and monitoring section."""
        return """## 5. Logging & Monitoring

### 5.1 Audit Logging (KM-009)

**Control Requirements:**
- Log all key lifecycle events
- Log all key access attempts (success and failure)
- Log all administrative actions
- Tamper-proof log storage
- Forward logs to SIEM

**Log Retention:**
- Security logs: 7 years (compliance requirement)
- Audit logs: 7 years
- Operational logs: 1 year

**Implementation:**
1. Enable comprehensive logging in SAP Data Custodian KMS
2. Configure log forwarding to SIEM
3. Implement log integrity protection
4. Establish log retention policies

### 5.2 Security Monitoring

**Control Requirements:**
- Real-time monitoring of security events
- Automated alerting on suspicious activities
- Security operations center (SOC) integration
- Incident escalation procedures

**Key Monitoring Scenarios:**
- Failed authentication attempts (threshold: 5 in 15 minutes)
- Unauthorized key access attempts
- Key lifecycle anomalies
- Policy violations
- Administrative privilege escalation

"""
    
    def _generate_compliance_section(self, frameworks: List[str]) -> str:
        """Generate compliance and governance section."""
        section = """## 6. Compliance & Governance

### 6.1 Regulatory Requirements

This baseline addresses the following compliance requirements:

"""
        for framework in frameworks:
            section += f"- {framework}\n"
        
        section += """
### 6.2 Compliance Mapping

See [Compliance Frameworks Mapping](../references/compliance-mapping.md) for detailed control-to-framework mappings.

### 6.3 Audit Schedule

- **Internal Audits:** Quarterly
- **External Audits:** Annual
- **Penetration Testing:** Annual
- **Vulnerability Assessments:** Monthly

### 6.4 Policy Documentation

Required policy documents:
- Key Management Policy
- Access Control Policy
- Incident Response Plan
- Disaster Recovery Plan
- Business Continuity Plan
- Acceptable Use Policy

"""
        return section
    
    def _generate_footer(self) -> str:
        """Generate document footer."""
        return """
---

## Document Approval

| Role | Name | Signature | Date |
|------|------|-----------|------|
| CISO | [Name] | [Signature] | [Date] |
| System Owner | [Name] | [Signature] | [Date] |
| Compliance Officer | [Name] | [Signature] | [Date] |

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | [Date] | [Author] | Initial baseline |

"""
    
    def _format_list(self, items: List[str]) -> str:
        """Format list items."""
        return "\n".join([f"- {item}" for item in items])


def main():
    """CLI interface for MSB generator."""
    parser = argparse.ArgumentParser(description="Generate MSB documents")
    parser.add_argument("system_name", help="Name of the system")
    parser.add_argument("--type", default="SAP KMS", help="System type")
    parser.add_argument("--environment", default="Production", help="Environment")
    parser.add_argument("--risk", default="High", help="Risk level")
    parser.add_argument("--frameworks", nargs="+", 
                       default=["ISO 27001:2022", "NIST SP 800-53"],
                       help="Compliance frameworks")
    parser.add_argument("--output", "-o", help="Output file path")
    
    args = parser.parse_args()
    
    generator = MSBGenerator()
    document = generator.generate_document(
        system_name=args.system_name,
        system_type=args.type,
        environment=args.environment,
        risk_level=args.risk,
        compliance_frameworks=args.frameworks
    )
    
    if args.output:
        with open(args.output, 'w') as f:
            f.write(document)
        print(f"MSB document generated: {args.output}")
    else:
        print(document)


if __name__ == "__main__":
    main()
