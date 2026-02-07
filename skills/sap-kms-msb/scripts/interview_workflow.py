#!/usr/bin/env python3
"""
MSB Interview Workflow

Interactive interview process to gather requirements for MSB document generation.
This script guides users through a structured interview to collect all necessary
information before generating a comprehensive MSB document.
"""

import json
from typing import Dict, List, Optional
from datetime import datetime


class MSBInterviewer:
    """Interactive interview workflow for MSB requirements gathering."""
    
    def __init__(self):
        self.responses = {}
        self.sections = [
            "administrative",
            "introduction",
            "target_audience",
            "applicability",
            "assumptions",
            "responsibilities",
            "compliance",
            "warnings",
            "controls"
        ]
    
    def conduct_interview(self) -> Dict:
        """
        Conduct full interview workflow.
        
        Returns:
            Dictionary containing all gathered requirements
        """
        print("=" * 70)
        print("MSB Document Requirements Interview")
        print("=" * 70)
        print("\nThis interview will help gather all necessary information to")
        print("generate a comprehensive Minimum Security Baseline document.\n")
        
        # Administrative Provisions
        self.responses['administrative'] = self._interview_administrative()
        
        # Introduction and Scope
        self.responses['introduction'] = self._interview_introduction()
        
        # Target Audience
        self.responses['target_audience'] = self._interview_target_audience()
        
        # Applicability
        self.responses['applicability'] = self._interview_applicability()
        
        # Assumptions
        self.responses['assumptions'] = self._interview_assumptions()
        
        # Responsibilities
        self.responses['responsibilities'] = self._interview_responsibilities()
        
        # Compliance
        self.responses['compliance'] = self._interview_compliance()
        
        # Warnings
        self.responses['warnings'] = self._interview_warnings()
        
        # Control Requirements
        self.responses['controls'] = self._interview_controls()
        
        # Summary
        self._display_summary()
        
        return self.responses
    
    def _interview_administrative(self) -> Dict:
        """Gather administrative provisions."""
        print("\n" + "=" * 70)
        print("SECTION 1: Administrative Provisions")
        print("=" * 70)
        
        admin = {}
        admin['document_title'] = input("\nDocument Title: ").strip()
        admin['document_owner'] = input("Document Owner (name/team): ").strip()
        admin['prepared_by'] = input("Prepared By (author): ").strip()
        admin['effective_date'] = input("Effective Date (YYYY-MM-DD) [or press Enter for today]: ").strip()
        if not admin['effective_date']:
            admin['effective_date'] = datetime.now().strftime("%Y-%m-%d")
        
        # Approvers
        print("\nApprovers (press Enter on name to finish):")
        admin['approvers'] = []
        while True:
            name = input("  Approver Name: ").strip()
            if not name:
                break
            title = input("  Approver Title: ").strip()
            admin['approvers'].append({"name": name, "title": title})
        
        return admin
    
    def _interview_introduction(self) -> Dict:
        """Gather introduction and scope information."""
        print("\n" + "=" * 70)
        print("SECTION 2: Introduction and Scope")
        print("=" * 70)
        
        intro = {}
        intro['service_name'] = input("\nService/Product Name: ").strip()
        intro['service_type'] = input("Service Type (e.g., 'SAP KMS', 'Database', 'Web Service'): ").strip()
        intro['environment'] = input("Environment (Production/Development/All): ").strip()
        
        print("\nPurpose - Why does this MSB exist?")
        intro['purpose'] = input("  Brief purpose statement: ").strip()
        
        print("\nScope - What does this MSB cover?")
        intro['scope_included'] = input("  What is INCLUDED: ").strip()
        intro['scope_excluded'] = input("  What is EXCLUDED: ").strip()
        intro['versions'] = input("  Applicable versions/releases: ").strip()
        
        return intro
    
    def _interview_target_audience(self) -> Dict:
        """Identify target audience."""
        print("\n" + "=" * 70)
        print("SECTION 3: Target Audience")
        print("=" * 70)
        
        audience = {}
        print("\nWho should use this document? (Enter one per line, blank to finish)")
        
        suggested_roles = [
            "System Administrators",
            "Security Engineers",
            "DevOps Teams",
            "Security Auditors",
            "Compliance Officers",
            "Service Owners"
        ]
        
        print("\nSuggested roles:")
        for i, role in enumerate(suggested_roles, 1):
            print(f"  {i}. {role}")
        
        print("\nEnter roles (or numbers from suggestions):")
        audience['roles'] = []
        while True:
            role = input("  Role: ").strip()
            if not role:
                break
            # Check if it's a number reference
            if role.isdigit() and 1 <= int(role) <= len(suggested_roles):
                audience['roles'].append(suggested_roles[int(role) - 1])
            else:
                audience['roles'].append(role)
        
        return audience
    
    def _interview_applicability(self) -> Dict:
        """Define where and when the MSB applies."""
        print("\n" + "=" * 70)
        print("SECTION 4: Applicability")
        print("=" * 70)
        
        applicability = {}
        
        print("\nWhich environments must follow this baseline?")
        print("Options: Production, Staging, Development, DR, All")
        applicability['environments'] = input("  Environments: ").strip()
        
        print("\nDeployment models:")
        print("Options: Cloud, On-premises, Hybrid, All")
        applicability['deployment_models'] = input("  Deployment models: ").strip()
        
        applicability['geographic_regions'] = input("\nGeographic scope (Global/Specific regions): ").strip()
        
        print("\nControl classification:")
        applicability['mandatory_controls'] = input("  Are all controls mandatory? (yes/no): ").strip().lower() == 'yes'
        
        return applicability
    
    def _interview_assumptions(self) -> Dict:
        """Gather prerequisites and assumptions."""
        print("\n" + "=" * 70)
        print("SECTION 5: Assumptions and Prerequisites")
        print("=" * 70)
        
        assumptions = {}
        print("\nWhat infrastructure or prerequisites are assumed? (blank to finish)")
        
        suggested_assumptions = [
            "Operating system is maintained at current patch level",
            "Network segmentation is implemented",
            "Identity and access management system is available",
            "Logging infrastructure is in place",
            "Backup systems are operational"
        ]
        
        print("\nCommon assumptions:")
        for i, assumption in enumerate(suggested_assumptions, 1):
            print(f"  {i}. {assumption}")
        
        print("\nEnter assumptions (or numbers from suggestions):")
        assumptions['list'] = []
        while True:
            assumption = input("  Assumption: ").strip()
            if not assumption:
                break
            if assumption.isdigit() and 1 <= int(assumption) <= len(suggested_assumptions):
                assumptions['list'].append(suggested_assumptions[int(assumption) - 1])
            else:
                assumptions['list'].append(assumption)
        
        return assumptions
    
    def _interview_responsibilities(self) -> Dict:
        """Define roles and responsibilities."""
        print("\n" + "=" * 70)
        print("SECTION 6: Roles and Responsibilities")
        print("=" * 70)
        
        responsibilities = {}
        
        print("\nDefine key roles:")
        responsibilities['system_owner'] = input("  System Owner: ").strip()
        responsibilities['security_admin'] = input("  Security Administrator: ").strip()
        responsibilities['system_admin'] = input("  System Administrator: ").strip()
        responsibilities['auditor'] = input("  Security Auditor: ").strip()
        responsibilities['compliance_officer'] = input("  Compliance Officer: ").strip()
        
        # Add any custom roles
        print("\nAdditional custom roles (blank to finish):")
        responsibilities['custom_roles'] = []
        while True:
            role_name = input("  Role name: ").strip()
            if not role_name:
                break
            role_desc = input("  Role responsibility: ").strip()
            responsibilities['custom_roles'].append({"role": role_name, "responsibility": role_desc})
        
        return responsibilities
    
    def _interview_compliance(self) -> Dict:
        """Identify compliance requirements."""
        print("\n" + "=" * 70)
        print("SECTION 7: Compliance Requirements")
        print("=" * 70)
        
        compliance = {}
        
        common_frameworks = [
            "ISO/IEC 27001:2022",
            "NIST SP 800-53 Rev 5",
            "PCI-DSS v4.0",
            "SOC 2 Type II",
            "GDPR",
            "HIPAA",
            "CIS Controls v8",
            "FedRAMP"
        ]
        
        print("\nCommon frameworks:")
        for i, framework in enumerate(common_frameworks, 1):
            print(f"  {i}. {framework}")
        
        print("\nSelect applicable frameworks (enter numbers or names, blank to finish):")
        compliance['frameworks'] = []
        while True:
            framework = input("  Framework: ").strip()
            if not framework:
                break
            if framework.isdigit() and 1 <= int(framework) <= len(common_frameworks):
                compliance['frameworks'].append(common_frameworks[int(framework) - 1])
            else:
                compliance['frameworks'].append(framework)
        
        compliance['industry_specific'] = input("\nIndustry-specific regulations (if any): ").strip()
        compliance['regional_requirements'] = input("Regional regulatory requirements (if any): ").strip()
        
        return compliance
    
    def _interview_warnings(self) -> Dict:
        """Gather warnings and precautions."""
        print("\n" + "=" * 70)
        print("SECTION 8: Warnings and Precautions")
        print("=" * 70)
        
        warnings = {}
        print("\nWhat warnings should be included before applying settings?")
        print("(blank to finish)")
        
        warnings['list'] = []
        while True:
            warning = input("  Warning: ").strip()
            if not warning:
                break
            warnings['list'].append(warning)
        
        # Add rollback information
        warnings['rollback_plan'] = input("\nRollback plan summary: ").strip()
        warnings['testing_required'] = input("Testing requirements: ").strip()
        
        return warnings
    
    def _interview_controls(self) -> Dict:
        """Gather information about required controls."""
        print("\n" + "=" * 70)
        print("SECTION 9: Control Requirements")
        print("=" * 70)
        
        controls = {}
        
        control_categories = [
            "Installation",
            "Surface Area Reduction",
            "Access Controls - Authentication",
            "Authorization - Privileges and Roles",
            "Confidentiality - Encryption",
            "Backups and Restoral",
            "Monitoring",
            "Other Security Settings"
        ]
        
        print("\nWhich control categories are needed? (Enter numbers, blank to finish)")
        for i, category in enumerate(control_categories, 1):
            print(f"  {i}. {category}")
        
        controls['selected_categories'] = []
        while True:
            selection = input("\nCategory number: ").strip()
            if not selection:
                break
            if selection.isdigit() and 1 <= int(selection) <= len(control_categories):
                category = control_categories[int(selection) - 1]
                if category not in controls['selected_categories']:
                    controls['selected_categories'].append(category)
                    print(f"  ✓ Added: {category}")
        
        # For each selected category, gather high-level requirements
        controls['category_details'] = {}
        for category in controls['selected_categories']:
            print(f"\n{category} - Key requirements:")
            details = input("  Brief description of requirements: ").strip()
            controls['category_details'][category] = details
        
        # Risk classification
        print("\nRisk classification for this system:")
        print("  1. Low (Dev/Test, non-sensitive)")
        print("  2. Moderate (Pre-prod, moderate sensitivity)")
        print("  3. High (Production, sensitive/regulated)")
        risk_choice = input("Select risk level (1-3): ").strip()
        risk_map = {"1": "Low", "2": "Moderate", "3": "High"}
        controls['risk_level'] = risk_map.get(risk_choice, "Moderate")
        
        return controls
    
    def _display_summary(self):
        """Display summary of gathered information."""
        print("\n" + "=" * 70)
        print("INTERVIEW COMPLETE - SUMMARY")
        print("=" * 70)
        
        print(f"\nDocument: {self.responses['administrative']['document_title']}")
        print(f"Service: {self.responses['introduction']['service_name']}")
        print(f"Environment: {self.responses['introduction']['environment']}")
        print(f"Risk Level: {self.responses['controls']['risk_level']}")
        print(f"\nCompliance Frameworks: {', '.join(self.responses['compliance']['frameworks'])}")
        print(f"\nControl Categories:")
        for category in self.responses['controls']['selected_categories']:
            print(f"  • {category}")
        
        print("\n" + "=" * 70)
    
    def export_json(self, filepath: str):
        """Export responses to JSON file."""
        with open(filepath, 'w') as f:
            json.dump(self.responses, f, indent=2)
        print(f"\n✓ Interview responses saved to: {filepath}")
    
    def export_yaml(self, filepath: str):
        """Export responses to YAML file."""
        import yaml
        with open(filepath, 'w') as f:
            yaml.dump(self.responses, f, default_flow_style=False)
        print(f"\n✓ Interview responses saved to: {filepath}")


def main():
    """Run the interview workflow."""
    interviewer = MSBInterviewer()
    
    try:
        responses = interviewer.conduct_interview()
        
        # Ask if user wants to save responses
        save = input("\nSave interview responses? (yes/no): ").strip().lower()
        if save == 'yes':
            filename = input("Filename (without extension): ").strip()
            if not filename:
                filename = f"msb-interview-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
            
            interviewer.export_json(f"{filename}.json")
            print(f"\nUse this file with: python3 generate_msb.py --from-interview {filename}.json")
    
    except KeyboardInterrupt:
        print("\n\nInterview cancelled.")
        return
    except Exception as e:
        print(f"\n\nError: {e}")
        return


if __name__ == "__main__":
    main()
