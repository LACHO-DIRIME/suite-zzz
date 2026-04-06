"""
TESTS/unit/test_compliance.py
Unit tests for regulatory compliance module
"""

import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime, timedelta
import json

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from SECURITY.compliance.compliance import (
    AxisCompliance,
    ComplianceFramework,
    DataCategory,
    ConsentStatus,
    ViolationSeverity,
    ComplianceViolation,
    ConsentRecord,
    AuditLog
)

class TestAxisCompliance(unittest.TestCase):
    """Test cases for AxisCompliance class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.compliance = AxisCompliance()
    
    def test_init(self):
        """Test compliance initialization"""
        self.assertIsInstance(self.compliance, AxisCompliance)
        self.assertEqual(len(self.compliance.consent_records), 0)
        self.assertEqual(len(self.compliance.audit_logs), 0)
        self.assertEqual(len(self.compliance.violations), 0)
        self.assertIsInstance(self.compliance.compliance_policies, dict)
        self.assertIsInstance(self.compliance.data_residency_rules, dict)
    
    def test_check_gdpr_compliant(self):
        """Test GDPR compliance check with compliant data"""
        # Create compliant consent record first
        consent_data = {
            "consent_id": "test_consent_1",
            "user_id": "user_123",
            "data_categories": ["personal"],
            "purposes": ["marketing"],
            "legal_basis": "consent",
            "granted_at": datetime.now().isoformat(),
            "expires_at": (datetime.now() + timedelta(days=365)).isoformat(),
            "privacy_policy_version": "1.0",
            "ip_address": "192.168.1.1",
            "user_agent": "Mozilla/5.0"
        }
        
        self.compliance.validate_consent(consent_data)
        
        # Test compliant data
        data = {
            "consent_id": "test_consent_1",
            "legal_basis": "consent",
            "required_fields": ["name", "email"],
            "collected_fields": ["name", "email"],
            "specified_purposes": ["marketing"],
            "actual_purposes": ["marketing"],
            "created_at": (datetime.now() - timedelta(days=30)).isoformat(),
            "data_fields": ["name", "email"],
            "implemented_rights": ["access", "rectification", "erasure", "portability", "objection"],
            "privacy_measures": ["data_minimization", "encryption", "access_control", "audit_logging", "pseudonymization"]
        }
        
        result = self.compliance.check_gdpr(data)
        
        self.assertEqual(result["framework"], "GDPR")
        self.assertEqual(result["status"], "compliant")
        self.assertEqual(len(result["violations"]), 0)
        self.assertEqual(result["score"], 100.0)
        self.assertEqual(result["total_violations"], 0)
        self.assertEqual(result["critical_violations"], 0)
    
    def test_check_gdpr_non_compliant(self):
        """Test GDPR compliance check with non-compliant data"""
        # Test data without consent
        data = {
            "legal_basis": "consent",
            "required_fields": ["name"],
            "collected_fields": ["name", "email", "phone", "address"],  # Excessive data
            "specified_purposes": ["marketing"],
            "actual_purposes": ["marketing", "analytics"],  # Beyond specified purposes
            "created_at": (datetime.now() - timedelta(days=400)).isoformat(),  # Too old
            "data_fields": ["name", "email", "phone", "address"],
            "implemented_rights": ["access", "rectification"],  # Missing rights
            "privacy_measures": ["encryption"],  # Insufficient privacy measures
            "user_id": "test_user_123"  # Add user_id for rights checking
        }
        
        result = self.compliance.check_gdpr(data)
        
        self.assertEqual(result["framework"], "GDPR")
        self.assertEqual(result["status"], "non_compliant")
        self.assertGreater(len(result["violations"]), 0)
        self.assertLess(result["score"], 100.0)
        self.assertGreater(result["total_violations"], 0)
        
        # Check for expected violation categories (at least one violation per category)
        violation_categories = [v["category"] for v in result["violations"]]
        expected_categories = ["consent", "data_minimization", "purpose_limitation", "storage_limitation", "data_subject_rights", "privacy_by_design"]
        
        for category in expected_categories:
            self.assertIn(category, violation_categories)
    
    def test_validate_consent_valid(self):
        """Test valid consent record validation"""
        consent_data = {
            "consent_id": "test_consent_1",
            "user_id": "user_123",
            "data_categories": ["personal", "sensitive"],
            "purposes": ["marketing", "analytics"],
            "legal_basis": "consent",
            "granted_at": datetime.now().isoformat(),
            "expires_at": (datetime.now() + timedelta(days=365)).isoformat(),
            "privacy_policy_version": "1.0",
            "ip_address": "192.168.1.1",
            "user_agent": "Mozilla/5.0"
        }
        
        result = self.compliance.validate_consent(consent_data)
        self.assertTrue(result)
        
        # Verify consent record was stored
        consent_record = self.compliance.consent_records.get("test_consent_1")
        self.assertIsNotNone(consent_record)
        self.assertEqual(consent_record.consent_id, "test_consent_1")
        self.assertEqual(consent_record.user_id, "user_123")
        self.assertEqual(consent_record.status, ConsentStatus.EXPLICIT)
    
    def test_validate_consent_invalid(self):
        """Test invalid consent record validation"""
        # Missing required fields
        consent_data = {
            "consent_id": "test_consent_2",
            "user_id": "user_123"
            # Missing data_categories, purposes, legal_basis
        }
        
        result = self.compliance.validate_consent(consent_data)
        self.assertFalse(result)
        
        # Invalid legal basis
        consent_data = {
            "consent_id": "test_consent_3",
            "user_id": "user_123",
            "data_categories": ["personal"],
            "purposes": ["marketing"],
            "legal_basis": "invalid_basis"
        }
        
        result = self.compliance.validate_consent(consent_data)
        self.assertFalse(result)
        
        # Invalid data category
        consent_data = {
            "consent_id": "test_consent_4",
            "user_id": "user_123",
            "data_categories": ["invalid_category"],
            "purposes": ["marketing"],
            "legal_basis": "consent"
        }
        
        result = self.compliance.validate_consent(consent_data)
        self.assertFalse(result)
    
    def test_check_data_residency_allowed(self):
        """Test data residency check with allowed region"""
        data = {
            "data_type": "personal"
        }
        
        # Test allowed region
        result = self.compliance.check_data_residency(data, "EU")
        self.assertTrue(result)
        
        result = self.compliance.check_data_residency(data, "US")
        self.assertTrue(result)
    
    def test_check_data_residency_not_allowed(self):
        """Test data residency check with disallowed region"""
        data = {
            "data_type": "sensitive"
        }
        
        # Test disallowed region (assuming 'XX' is not in allowed regions)
        result = self.compliance.check_data_residency(data, "XX")
        self.assertFalse(result)
    
    def test_generate_audit_report(self):
        """Test audit report generation"""
        # Add some audit logs
        self.compliance._log_audit_event(
            action="data_access",
            resource="user/123",
            outcome="success",
            details={"user_id": "123"},
            compliance_frameworks=[ComplianceFramework.GDPR]
        )
        
        self.compliance._log_audit_event(
            action="consent_granted",
            resource="consent/456",
            outcome="success",
            details={"consent_id": "456"},
            compliance_frameworks=[ComplianceFramework.GDPR, ComplianceFramework.CCPA]
        )
        
        report = self.compliance.generate_audit_report()
        
        # Check report structure
        self.assertIn("report_id", report)
        self.assertIn("generated_at", report)
        self.assertIn("period_start", report)
        self.assertIn("period_end", report)
        self.assertIn("summary", report)
        self.assertIn("framework_scores", report)
        self.assertIn("framework_activity", report)
        self.assertIn("top_violations", report)
        self.assertIn("consent_metrics", report)
        self.assertIn("data_residency_status", report)
        self.assertIn("recommendations", report)
        
        # Check summary
        summary = report["summary"]
        self.assertIn("total_actions", summary)
        self.assertIn("failed_actions", summary)
        self.assertIn("success_rate", summary)
        self.assertIn("total_violations", summary)
        self.assertIn("critical_violations", summary)
        
        # Check framework activity
        framework_activity = report["framework_activity"]
        self.assertIn("GDPR", framework_activity)
        self.assertIn("CCPA", framework_activity)
    
    def test_consent_metrics(self):
        """Test consent metrics calculation"""
        # Add various consent records
        consents = [
            {
                "consent_id": "active_1",
                "user_id": "user1",
                "data_categories": ["personal"],
                "purposes": ["marketing"],
                "legal_basis": "consent",
                "granted_at": datetime.now().isoformat(),
                "expires_at": (datetime.now() + timedelta(days=365)).isoformat(),
                "status": "explicit"
            },
            {
                "consent_id": "expired_1",
                "user_id": "user2",
                "data_categories": ["personal"],
                "purposes": ["marketing"],
                "legal_basis": "consent",
                "granted_at": (datetime.now() - timedelta(days=400)).isoformat(),
                "expires_at": (datetime.now() - timedelta(days=50)).isoformat(),
                "status": "explicit"
            },
            {
                "consent_id": "withdrawn_1",
                "user_id": "user3",
                "data_categories": ["personal"],
                "purposes": ["marketing"],
                "legal_basis": "consent",
                "granted_at": datetime.now().isoformat(),
                "withdrawn_at": datetime.now().isoformat(),
                "status": "withdrawn"
            }
        ]
        
        for consent in consents:
            self.compliance.validate_consent(consent)
        
        metrics = self.compliance._calculate_consent_metrics()
        
        self.assertEqual(metrics["total_consents"], 3)
        self.assertEqual(metrics["active_consents"], 1)
        self.assertEqual(metrics["expired_consents"], 1)
        self.assertEqual(metrics["withdrawn_consents"], 1)
        self.assertAlmostEqual(metrics["consent_rate"], 33.33, places=1)
    
    def test_compliance_policies_initialization(self):
        """Test compliance policies are properly initialized"""
        # Check GDPR policies
        gdpr_policies = self.compliance.compliance_policies["gdpr"]
        expected_gdpr_policies = [
            "consent_expiry_days",
            "data_retention_days",
            "breach_notification_hours",
            "dpia_required",
            "dpo_required",
            "privacy_by_design"
        ]
        
        for policy in expected_gdpr_policies:
            self.assertIn(policy, gdpr_policies)
        
        # Check CCPA policies
        ccpa_policies = self.compliance.compliance_policies["ccpa"]
        expected_ccpa_policies = [
            "consumer_rights_period_days",
            "opt_out_sale",
            "data_broker_registration",
            "privacy_policy_accessible"
        ]
        
        for policy in expected_ccpa_policies:
            self.assertIn(policy, ccpa_policies)
    
    def test_data_residency_rules_initialization(self):
        """Test data residency rules are properly initialized"""
        expected_data_types = [
            "personal", "sensitive", "health", "financial",
            "biometric", "children", "location", "communication"
        ]
        
        for data_type in expected_data_types:
            self.assertIn(data_type, self.compliance.data_residency_rules)
            self.assertIsInstance(self.compliance.data_residency_rules[data_type], list)
            self.assertGreater(len(self.compliance.data_residency_rules[data_type]), 0)


class TestComplianceFramework(unittest.TestCase):
    """Test cases for ComplianceFramework enum"""
    
    def test_framework_values(self):
        """Test framework enum values"""
        expected_frameworks = [
            "GDPR", "CCPA", "SOC2", "ISO27001", "HIPAA", "PCI_DSS"
        ]
        
        for framework_str in expected_frameworks:
            framework = ComplianceFramework(framework_str)
            self.assertEqual(framework.value, framework_str)


class TestDataCategory(unittest.TestCase):
    """Test cases for DataCategory enum"""
    
    def test_category_values(self):
        """Test data category enum values"""
        expected_categories = [
            "personal", "sensitive", "health", "financial",
            "biometric", "children", "location", "communication"
        ]
        
        for category_str in expected_categories:
            category = DataCategory(category_str)
            self.assertEqual(category.value, category_str)


class TestConsentStatus(unittest.TestCase):
    """Test cases for ConsentStatus enum"""
    
    def test_status_values(self):
        """Test consent status enum values"""
        expected_statuses = [
            "explicit", "implicit", "withdrawn", "expired", "pending"
        ]
        
        for status_str in expected_statuses:
            status = ConsentStatus(status_str)
            self.assertEqual(status.value, status_str)


class TestViolationSeverity(unittest.TestCase):
    """Test cases for ViolationSeverity enum"""
    
    def test_severity_values(self):
        """Test violation severity enum values"""
        expected_severities = ["low", "medium", "high", "critical"]
        
        for severity_str in expected_severities:
            severity = ViolationSeverity(severity_str)
            self.assertEqual(severity.value, severity_str)


if __name__ == '__main__':
    unittest.main()
