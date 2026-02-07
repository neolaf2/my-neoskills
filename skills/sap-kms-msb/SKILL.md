---
name: sap-kms-msb
description: 'Generate and refine Minimum Security Baseline (MSB) documents for SAP
  Key Management Service (KMS) and related SAP security environments. Use this skill
  when users need to: (1) Create MSB documents for SAP KMS, SAP HANA, S/4HANA or other
  SAP systems with key management requirements, (2) Define security controls for cryptographic
  key management, (3) Map security requirements to compliance frameworks (ISO 27001,
  NIST, PCI-DSS, GDPR), (4) Perform gap analysis on existing security controls, (5)
  Customize MSB templates for different environments and risk levels. The skill includes
  an interactive interview workflow to gather requirements systematically.'
version: 0.1.0
author: ''
tags:
- claude:local
---

# Minimum Security Baseline (MSB) Generator

## Overview

This skill generates comprehensive Minimum Security Baseline documents using a structured interview-driven approach. While it was initially developed for SAP Key Management Service (KMS) environments, the framework is extensible to other systems and services.

## Core Capabilities

1. **Interactive Interview Workflow**: Systematically gather requirements through structured questions
2. **Template-Based Document Generation**: Generate MSB documents following enterprise standards
3. **SAP KMS Security Controls**: 15+ predefined key management controls (KM-001 through KM-015)
4. **Compliance Framework Mapping**: Map controls to ISO 27001, NIST, PCI-DSS, SOC 2, GDPR
5. **Gap Analysis**: Validate implemented controls and identify security gaps
6. **Extensibility**: Framework adaptable to non-SAP systems

## When to Use This Skill

Trigger this skill when users mention:
- "minimum security baseline" or "MSB" or "security baseline"
- "SAP KMS", "SAP Data Custodian", "SAP HANA security", "S/4HANA security"
- "key management controls" or "cryptographic controls"
- "compliance requirements" or "security documentation"
- "gap analysis" or "control validation"
- "create security baseline" or "define security controls"

## Primary Workflow: Interview-Driven Generation

### Step 1: Determine Scope and Approach

**First, understand what the user needs:**

Ask clarifying questions:
- "What system or service is this MSB for?" (e.g., SAP KMS, database, web service)
- "Is this for a new deployment or existing system?"
- "Do you have existing security requirements, or should we start from scratch?"
- "Do you prefer an interactive interview or should I use defaults?"

**Decision Tree:**
```
User wants MSB →
  ├─ For SAP KMS/HANA/S/4HANA?
  │    ├─ YES → Use SAP KMS example as starting point (references/sap-kms-controls.md)
  │    └─ NO → Use generic template (references/msb-template-specification.md)
  │
  └─ Approach preference?
       ├─ Interactive → Use interview workflow (Step 2)
       ├─ Quick generation → Use programmatic generation (Step 3)
       └─ Customization → Manual construction (Step 4)
```

### Step 2: Interactive Interview Workflow (Recommended)

**The interview systematically gathers ALL required information before generation.**

Use the interview script for thorough requirements gathering:

```bash
python3 scripts/interview_workflow.py
```

**The interview covers 9 sections:**

1. **Administrative Provisions** - Document metadata, owner, approvers
2. **Introduction & Scope** - Service name, purpose, what's included/excluded
3. **Target Audience** - Who uses this document
4. **Applicability** - Environments, deployment models, geography
5. **Assumptions** - Prerequisites and dependencies
6. **Responsibilities** - Roles and duties
7. **Compliance** - Required frameworks and regulations
8. **Warnings** - Risks and precautions
9. **Controls** - Required control categories and risk level

**Interview Question Examples:**

*Section 1 - Administrative:*
- "Document Title: ___"
- "Document Owner (name/team): ___"
- "Effective Date: ___"
- "Who needs to approve this? ___"

*Section 2 - Introduction:*
- "Service/Product Name: ___"
- "Service Type (e.g., 'SAP KMS', 'Database', 'Web Service'): ___"
- "Environment (Production/Development/All): ___"
- "Brief purpose statement: ___"
- "What is INCLUDED in scope: ___"
- "What is EXCLUDED from scope: ___"

*Section 7 - Compliance:*
```
Common frameworks:
  1. ISO/IEC 27001:2022
  2. NIST SP 800-53 Rev 5
  3. PCI-DSS v4.0
  4. SOC 2 Type II
  5. GDPR
  6. HIPAA
Select applicable frameworks: ___
```

*Section 9 - Controls:*
```
Which control categories are needed?
  1. Installation
  2. Surface Area Reduction
  3. Access Controls - Authentication
  4. Authorization - Privileges and Roles
  5. Confidentiality - Encryption
  6. Backups and Restoral
  7. Monitoring
  8. Other Security Settings
Select categories: ___

Risk classification:
  1. Low (Dev/Test, non-sensitive)
  2. Moderate (Pre-prod, moderate sensitivity)
  3. High (Production, sensitive/regulated)
Select risk level: ___
```

**Interview Output:**
The interview exports requirements to JSON file:
```json
{
  "administrative": {...},
  "introduction": {...},
  "target_audience": {...},
  "applicability": {...},
  "assumptions": {...},
  "responsibilities": {...},
  "compliance": {...},
  "warnings": {...},
  "controls": {...}
}
```

**After Interview:**
Save responses and proceed to document generation with complete context.

---

### Step 3: Programmatic Generation (Quick Start)

When user provides basic parameters upfront or wants quick generation:

```bash
python3 scripts/generate_msb.py "Production KMS" \
  --type "SAP KMS" \
  --environment "Production" \
  --risk "High" \
  --frameworks "ISO 27001:2022" "PCI-DSS" "GDPR" \
  --output /mnt/user-data/outputs/msb-production-kms.md
```

**Parameters:**
- `system_name`: Name of the system (required)
- `--type`: System type (default: "SAP KMS")
- `--environment`: Production/Development/QA (default: "Production")
- `--risk`: Low/Moderate/High (default: "High")
- `--frameworks`: List of compliance frameworks
- `--output`: Output file path

**Use this approach when:**
- User provides clear parameters upfront
- Need quick baseline for initial review
- Familiar with standard MSB structure

---

### Step 4: Manual Construction (Maximum Control)

For complex or highly customized baselines, construct manually.

**Process:**
1. Review template specification: `view references/msb-template-specification.md`
2. For SAP KMS, also review: `view references/sap-kms-controls.md`
3. Review sample: `view examples/SAP-KMS-MSB-Sample.md` (if available in outputs)
4. Build document section-by-section following the template

**Template Structure (9 main sections):**
```
1. Overview
   1.1 Administrative Provisions
   1.2 Introduction
   1.3 Purpose
   1.4 Target Audience
   1.5 Applicability
   1.6 Assumptions
   1.7 Responsibilities
   1.8 Compliance
   1.9 Warnings

2. MSB Overview
   2.1 Organization

3. Minimum Security Baseline
   3.1 Installation
   3.2 Surface Area Reduction
   3.3 Access Controls – Authentication
   3.4 Authorization – Privileges and Roles
   3.5 Confidentiality – Encryption
   3.6 Backups and Restoral
   3.7 Monitoring
   3.8 Other Security Settings

4. Glossary

5. References
   5.1 Internal Documents
   5.2 External Resources
```

**Control Documentation Format:**
```markdown
### Control ID: [CATEGORY-###]

**Title**: [Descriptive Control Title]

**Priority**: [Critical | High | Medium | Low]

**Requirements**:
- [Specific measurable requirement]
- [Another requirement]

**Implementation**:
1. [Step-by-step procedure]
2. [Commands/configuration]
3. [Verification steps]

**Validation**:
- [ ] [Specific check to perform]
- [ ] [Expected result]

**Compliance Mapping**:
- ISO 27001:2022: [Control reference]
- NIST SP 800-53: [Control reference]
- PCI-DSS: [Requirement reference]
```

---

### Step 5: Refinement and Iteration

**After initial generation, refine the MSB through iterative discussion:**

Ask refinement questions:
- "Are there any controls that don't apply to your environment?"
- "Do you need more detail on any specific control?"
- "Are there additional controls not covered?"
- "Should any priority levels be adjusted?"
- "Do you need implementation commands for specific systems?"

**Common Refinements:**

For **SAP HANA Integration**:
- Add HANA persistence encryption details
- Include Local Secure Store (LSS) configuration
- Specify KEK retrieval procedures

For **Multi-Cloud**:
- Add BYOK/HYOK implementation patterns
- Include cloud-specific integrations (AWS KMS, Azure Key Vault, GCP KMS)
- Document cross-cloud key policies

For **Specific Compliance**:
- Add framework-specific controls
- Include evidence collection procedures
- Add audit preparation guidance

For **Risk Adjustments**:
- Increase/decrease control rigor based on environment
- Adjust SLAs and timeframes
- Modify priority classifications

---

## Reference Materials

### Always Review Before Generation:

1. **MSB Template Specification** (`references/msb-template-specification.md`)
   - Complete section-by-section guide
   - Interview questions for each section
   - Control documentation format
   - Environment-specific variations

### Review When Relevant:

2. **SAP KMS Controls** (`references/sap-kms-controls.md`)
   - 15 predefined KM-001 to KM-015 controls
   - SAP-specific implementation guidance
   - HANA/S/4HANA integration details

3. **Compliance Mapping** (`references/compliance-mapping.md`)
   - Framework-to-control mappings
   - Compliance matrix templates
   - Regional regulations

### Review as Examples:

4. **Sample MSB** (Generated in outputs)
   - Complete SAP KMS MSB example
   - Real-world control implementations
   - Professional formatting

---

## Gap Analysis (Optional)

When user wants to assess current state against baseline:

```python
# Define current implementation status
current_status = {
    "INST-001": "implemented",
    "INST-002": "partial",
    "AUTH-001": "implemented",
    "AUTH-002": "partial",
    "ENC-001": "implemented",
    # ... etc
}

# Run validation
from scripts.validate_controls import ControlValidator
validator = ControlValidator()
report = validator.generate_gap_report(current_status)
print(report)
```

**Status Values:**
- `"implemented"` - Fully implemented
- `"partial"` - Partially implemented
- `"planned"` - Planned but not implemented
- `"not_implemented"` - Not implemented
- `"not_applicable"` - Not relevant

**Gap Report Includes:**
- Compliance percentage
- Gaps by priority (Critical/High/Medium)
- Prioritized recommendations
- Suggested remediation timeline

---

## Control Categories Overview

### For SAP KMS Environments

**Critical Priority Controls:**
- KM-001: Key Generation (FIPS 140-2 Level 3 HSM)
- KM-002: Key Storage (Master keys in HSM)
- KM-003: Key Lifecycle Management
- KM-004: Separation of Duties
- KM-008: Cryptographic Algorithm Standards
- KM-009: Key Usage Auditing
- KM-012: Key Compromise Response

**High Priority Controls:**
- KM-005: Key Access Control
- KM-006: Key Rotation
- KM-007: Key Backup and Recovery
- KM-010: HANA Integration
- KM-013: Secure Key Transport
- KM-014: Key Deletion and Destruction
- KM-015: Key Policy Enforcement

### Generic Control Categories

For non-SAP systems, use standard categories:
- Installation: Secure setup and initial configuration
- Surface Area Reduction: Minimize attack surface
- Authentication: User and service authentication
- Authorization: RBAC and least privilege
- Encryption: Data protection at rest and in transit
- Backups: Recovery and business continuity
- Monitoring: Logging, alerting, SIEM integration
- Other Security: Patching, vulnerability management, incident response

---

## Output Quality Standards

Generated MSB documents must:

1. **Be Complete**: Cover all 9 main sections
2. **Be Specific**: Include concrete implementation steps with commands
3. **Be Measurable**: Provide clear validation procedures
4. **Be Compliant**: Map controls to specified frameworks
5. **Be Actionable**: Operations teams can implement directly from document
6. **Be Maintained**: Include version control and review schedules

**Document Metadata Requirements:**
- System name and type
- Environment classification
- Risk level
- Version number and date
- Approval signatures section
- Revision history table

---

## Common Use Cases

### Use Case 1: New SAP KMS Deployment
**Scenario**: Deploying SAP Data Custodian KMS in production  
**Workflow**: Interview → SAP KMS controls → High risk → ISO 27001/PCI-DSS  
**Output**: Full baseline with all critical controls

### Use Case 2: Existing System Documentation
**Scenario**: Document security controls for existing SAP HANA  
**Workflow**: Manual construction → Gap analysis → Remediation plan  
**Output**: Current state + roadmap to compliance

### Use Case 3: Multi-Cloud KMS
**Scenario**: Deploy KMS across AWS, Azure, on-premises  
**Workflow**: Interview → Include KM-011 → Cloud-specific sections  
**Output**: Multi-cloud baseline with BYOK/HYOK patterns

### Use Case 4: Audit Preparation
**Scenario**: Prepare for ISO 27001 certification audit  
**Workflow**: Review existing MSB → Gap analysis → Remediation → Evidence collection  
**Output**: Audit-ready documentation package

### Use Case 5: Non-SAP System
**Scenario**: Create MSB for PostgreSQL database cluster  
**Workflow**: Interview → Generic template → Adapt controls  
**Output**: Database-specific MSB following same structure

---

## Extending Beyond SAP KMS

This skill is designed to be extensible. To create MSB for other systems:

1. **Use the same interview workflow** - Questions are system-agnostic
2. **Adapt control categories** - Replace KMS-specific controls with relevant ones
3. **Maintain structure** - Keep 9-section format for consistency
4. **Reference standards** - Map to same compliance frameworks

**Example: Creating MSB for Web Application**

Replace KMS controls with:
- **Installation**: Secure deployment, container hardening
- **Surface Area**: API endpoint restriction, unused route removal
- **Authentication**: OAuth/OIDC, API key management
- **Authorization**: JWT validation, scope-based access
- **Encryption**: TLS 1.3, certificate management
- **Monitoring**: WAF logs, API usage monitoring
- **Security**: OWASP Top 10 mitigations, dependency scanning

---

## Integration with Other Skills

This skill works well with:
- **docx**: Convert markdown MSB to professional Word documents
- **pptx**: Create executive presentations
- **xlsx**: Generate control tracking matrices
- **pdf**: Create final approved policy documents

**Example Workflow:**
1. Generate MSB markdown (this skill)
2. Convert to professional Word doc (docx skill)
3. Create executive summary slides (pptx skill)
4. Generate control tracking spreadsheet (xlsx skill)
5. Produce final signed PDF (pdf skill)

---

## Best Practices

1. **Always Start with Interview**: Get complete requirements before generation
2. **Review References**: Read relevant reference files for context
3. **Prioritize Controls**: Focus on Critical controls first
4. **Be Specific**: Include actual commands and configurations
5. **Make It Testable**: Each control needs clear validation procedures
6. **Document Assumptions**: Note dependencies and prerequisites
7. **Version Control**: Maintain clear revision history
8. **Regular Reviews**: Schedule periodic baseline updates
9. **Stakeholder Input**: Involve security, operations, and compliance teams
10. **Test Procedures**: Validate implementation steps work as documented

---

## Troubleshooting

**Issue**: User unsure about control categories  
**Solution**: Review the SAP KMS sample or ask "What security areas are you most concerned about?"

**Issue**: Too many controls for simple deployment  
**Solution**: Focus on Critical priority only, defer Medium priority controls

**Issue**: Compliance framework not covered  
**Solution**: Use closest equivalent framework, note customization needed

**Issue**: Interview feels too long  
**Solution**: Offer quick generation with minimal parameters, iterate later

**Issue**: User needs MSB for non-SAP system  
**Solution**: Use interview workflow, adapt controls to system type, maintain structure

---

## Notes

- SAP-specific controls align with SAP Security Baseline recommendations and NIST SP 800-57
- Interview workflow ensures no critical requirements are missed
- Template structure follows enterprise security documentation standards
- Skill is extensible beyond SAP to any system requiring security baseline
- Gap analysis tool helps prioritize remediation efforts
- All outputs should be reviewed by security and compliance teams before approval
