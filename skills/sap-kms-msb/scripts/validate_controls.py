#!/usr/bin/env python3
"""
MSB Control Validator and Gap Analyzer

Validates implemented controls against MSB requirements and generates gap analysis reports.
"""

import json
from typing import Dict, List, Tuple
from datetime import datetime


class ControlValidator:
    """Validate security controls and identify gaps."""
    
    # Define standard KMS controls
    STANDARD_CONTROLS = {
        "KM-001": {"title": "Key Generation", "category": "Key Management", "priority": "Critical"},
        "KM-002": {"title": "Key Storage", "category": "Key Management", "priority": "Critical"},
        "KM-003": {"title": "Key Lifecycle Management", "category": "Key Management", "priority": "Critical"},
        "KM-004": {"title": "Separation of Duties", "category": "Access Control", "priority": "Critical"},
        "KM-005": {"title": "Key Access Control", "category": "Access Control", "priority": "High"},
        "KM-006": {"title": "Key Rotation", "category": "Key Management", "priority": "High"},
        "KM-007": {"title": "Key Backup and Recovery", "category": "Data Protection", "priority": "High"},
        "KM-008": {"title": "Cryptographic Algorithm Standards", "category": "Key Management", "priority": "Critical"},
        "KM-009": {"title": "Key Usage Auditing", "category": "Logging", "priority": "Critical"},
        "KM-010": {"title": "HANA Integration", "category": "Application Security", "priority": "High"},
        "KM-011": {"title": "Multi-Cloud Key Management", "category": "Key Management", "priority": "Medium"},
        "KM-012": {"title": "Key Compromise Response", "category": "Incident Response", "priority": "Critical"},
        "KM-013": {"title": "Secure Key Transport", "category": "Key Management", "priority": "High"},
        "KM-014": {"title": "Key Deletion and Destruction", "category": "Key Management", "priority": "High"},
        "KM-015": {"title": "Key Policy Enforcement", "category": "Governance", "priority": "High"},
    }
    
    def __init__(self):
        self.controls = self.STANDARD_CONTROLS.copy()
    
    def validate_controls(self, implemented_controls: Dict[str, str]) -> Dict:
        """
        Validate implemented controls against requirements.
        
        Args:
            implemented_controls: Dict mapping control_id to implementation_status
                Status values: "implemented", "partial", "planned", "not_applicable"
        
        Returns:
            Validation report with gaps and recommendations
        """
        report = {
            "timestamp": datetime.now().isoformat(),
            "total_controls": len(self.controls),
            "implemented": 0,
            "partial": 0,
            "planned": 0,
            "not_implemented": 0,
            "not_applicable": 0,
            "gaps": [],
            "recommendations": []
        }
        
        for control_id, control_info in self.controls.items():
            status = implemented_controls.get(control_id, "not_implemented")
            
            if status == "implemented":
                report["implemented"] += 1
            elif status == "partial":
                report["partial"] += 1
                report["gaps"].append({
                    "control_id": control_id,
                    "title": control_info["title"],
                    "priority": control_info["priority"],
                    "status": "partial",
                    "category": control_info["category"]
                })
            elif status == "planned":
                report["planned"] += 1
                report["gaps"].append({
                    "control_id": control_id,
                    "title": control_info["title"],
                    "priority": control_info["priority"],
                    "status": "planned",
                    "category": control_info["category"]
                })
            elif status == "not_applicable":
                report["not_applicable"] += 1
            else:  # not_implemented
                report["not_implemented"] += 1
                report["gaps"].append({
                    "control_id": control_id,
                    "title": control_info["title"],
                    "priority": control_info["priority"],
                    "status": "not_implemented",
                    "category": control_info["category"]
                })
        
        # Generate recommendations
        report["recommendations"] = self._generate_recommendations(report["gaps"])
        
        return report
    
    def _generate_recommendations(self, gaps: List[Dict]) -> List[str]:
        """Generate prioritized recommendations based on gaps."""
        recommendations = []
        
        # Prioritize critical controls
        critical_gaps = [g for g in gaps if g["priority"] == "Critical" and g["status"] != "planned"]
        if critical_gaps:
            recommendations.append(
                f"URGENT: Address {len(critical_gaps)} critical control gaps immediately: " +
                ", ".join([g["control_id"] for g in critical_gaps])
            )
        
        # Group by category
        categories = {}
        for gap in gaps:
            cat = gap["category"]
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(gap)
        
        # Recommend by category
        for category, category_gaps in categories.items():
            if len(category_gaps) > 2:
                recommendations.append(
                    f"Focus on {category} controls: {len(category_gaps)} gaps identified"
                )
        
        # Recommend completing partial implementations
        partial_gaps = [g for g in gaps if g["status"] == "partial"]
        if partial_gaps:
            recommendations.append(
                f"Complete {len(partial_gaps)} partially implemented controls to reach full compliance"
            )
        
        return recommendations
    
    def generate_gap_report(self, implemented_controls: Dict[str, str]) -> str:
        """Generate a formatted gap analysis report."""
        report_data = self.validate_controls(implemented_controls)
        
        report = f"""# MSB Gap Analysis Report
Generated: {report_data['timestamp']}

## Summary

| Metric | Count | Percentage |
|--------|-------|------------|
| Total Controls | {report_data['total_controls']} | 100% |
| Implemented | {report_data['implemented']} | {report_data['implemented']/report_data['total_controls']*100:.1f}% |
| Partial | {report_data['partial']} | {report_data['partial']/report_data['total_controls']*100:.1f}% |
| Planned | {report_data['planned']} | {report_data['planned']/report_data['total_controls']*100:.1f}% |
| Not Implemented | {report_data['not_implemented']} | {report_data['not_implemented']/report_data['total_controls']*100:.1f}% |
| Not Applicable | {report_data['not_applicable']} | {report_data['not_applicable']/report_data['total_controls']*100:.1f}% |

## Compliance Score

**Overall Compliance: {(report_data['implemented'] + report_data['partial']*0.5)/report_data['total_controls']*100:.1f}%**

Target: 100% for production systems

## Identified Gaps

"""
        # Group gaps by priority
        critical_gaps = [g for g in report_data['gaps'] if g['priority'] == 'Critical']
        high_gaps = [g for g in report_data['gaps'] if g['priority'] == 'High']
        medium_gaps = [g for g in report_data['gaps'] if g['priority'] == 'Medium']
        
        if critical_gaps:
            report += "\n### Critical Priority Gaps\n\n"
            report += "| Control ID | Title | Status | Category |\n"
            report += "|------------|-------|--------|----------|\n"
            for gap in critical_gaps:
                report += f"| {gap['control_id']} | {gap['title']} | {gap['status']} | {gap['category']} |\n"
        
        if high_gaps:
            report += "\n### High Priority Gaps\n\n"
            report += "| Control ID | Title | Status | Category |\n"
            report += "|------------|-------|--------|----------|\n"
            for gap in high_gaps:
                report += f"| {gap['control_id']} | {gap['title']} | {gap['status']} | {gap['category']} |\n"
        
        if medium_gaps:
            report += "\n### Medium Priority Gaps\n\n"
            report += "| Control ID | Title | Status | Category |\n"
            report += "|------------|-------|--------|----------|\n"
            for gap in medium_gaps:
                report += f"| {gap['control_id']} | {gap['title']} | {gap['status']} | {gap['category']} |\n"
        
        # Add recommendations
        report += "\n## Recommendations\n\n"
        for i, rec in enumerate(report_data['recommendations'], 1):
            report += f"{i}. {rec}\n"
        
        # Add remediation timeline
        report += "\n## Suggested Remediation Timeline\n\n"
        report += "- **Week 1-2:** Address all Critical priority gaps\n"
        report += "- **Week 3-6:** Implement High priority controls\n"
        report += "- **Week 7-12:** Complete Medium priority controls\n"
        report += "- **Ongoing:** Complete partial implementations and planned controls\n"
        
        return report
    
    def export_json(self, implemented_controls: Dict[str, str], output_path: str):
        """Export validation report as JSON."""
        report = self.validate_controls(implemented_controls)
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)


def example_usage():
    """Example usage of the control validator."""
    
    # Example: Current implementation status
    current_implementation = {
        "KM-001": "implemented",
        "KM-002": "implemented",
        "KM-003": "partial",
        "KM-004": "implemented",
        "KM-005": "partial",
        "KM-006": "planned",
        "KM-007": "not_implemented",
        "KM-008": "implemented",
        "KM-009": "partial",
        "KM-010": "not_applicable",  # Not using HANA
        "KM-011": "planned",
        "KM-012": "not_implemented",
        "KM-013": "implemented",
        "KM-014": "partial",
        "KM-015": "planned",
    }
    
    validator = ControlValidator()
    report = validator.generate_gap_report(current_implementation)
    print(report)


if __name__ == "__main__":
    example_usage()
