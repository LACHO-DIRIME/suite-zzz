# test_social_components.py — LOW_RAM compatible
# Unit tests for SOCIAL_COMPONENTS - Session 2 Sprint 4

import pytest
import time
import tempfile
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from IMV.core.social_components import (
    SocialComponentsRegistry, SocialScheduler, SocialMasking, SocialNote,
    Task, ProtectedData, LogEntry, SocialComponentStatus, SchedulerStatus,
    MaskingStatus, NoteStatus, cleanup_social_memory, get_social_memory_usage
)


class TestSocialComponent:
    """Test base SocialComponent functionality."""
    
    def test_component_initialization(self):
        """Test basic component initialization."""
        from IMV.core.social_components import SocialComponent
        
        component = SocialComponent("test_component", "test")
        assert component.component_id == "test_component"
        assert component.component_type == "test"
        assert component.status == SocialComponentStatus.INACTIVE
        assert component.created_at > 0
        assert component.last_activity > 0
        assert component.metadata == {}
    
    def test_component_activation(self):
        """Test component activation/deactivation."""
        from IMV.core.social_components import SocialComponent
        
        component = SocialComponent("test_component", "test")
        
        # Test activation
        assert component.activate() is True
        assert component.status == SocialComponentStatus.ACTIVE
        
        # Test deactivation
        assert component.deactivate() is True
        assert component.status == SocialComponentStatus.INACTIVE
    
    def test_component_status_report(self):
        """Test component status reporting."""
        from IMV.core.social_components import SocialComponent
        
        component = SocialComponent("test_component", "test")
        component.activate()
        
        report = component.get_status_report()
        assert report["component_id"] == "test_component"
        assert report["component_type"] == "test"
        assert report["status"] == "active"
        assert "created_at" in report
        assert "last_activity" in report


class TestSocialScheduler:
    """Test SOCIAL_SCHEDULER functionality."""
    
    def setup_method(self):
        """Setup scheduler for tests."""
        self.scheduler = SocialScheduler()
        self.scheduler.activate()
    
    def teardown_method(self):
        """Cleanup after tests."""
        if hasattr(self.scheduler, 'cleanup_expired_tasks'):
            self.scheduler.cleanup_expired_tasks()
    
    def test_scheduler_initialization(self):
        """Test scheduler initialization."""
        assert self.scheduler.component_id == "social_scheduler"
        assert self.scheduler.component_type == "scheduler"
        assert self.scheduler.scheduler_status == SchedulerStatus.SCHEDULER_READY
        assert self.scheduler.max_pending_tasks == 1000
        assert self.scheduler.polling_interval == 1.0
    
    def test_task_creation(self):
        """Test task creation and validation."""
        task = Task(
            id="test_task_001",
            priority=1,
            component="test",
            action="test_action",
            data={"test": True},
            created_at=time.time(),
            scheduled_at=time.time()
        )
        
        assert task.id == "test_task_001"
        assert task.priority == 1
        assert task.component == "test"
        assert task.action == "test_action"
        assert task.data["test"] is True
        assert task.dependencies == []
    
    def test_add_task(self):
        """Test adding tasks to scheduler."""
        task = Task(
            id="test_task_001",
            priority=1,
            component="test",
            action="test_action",
            data={"test": True},
            created_at=time.time(),
            scheduled_at=time.time()
        )
        
        success = self.scheduler.add_task(task)
        assert success is True
        
        status = self.scheduler.get_scheduler_status()
        assert status["pending_tasks"] == 1
    
    def test_get_next_task(self):
        """Test retrieving next task."""
        task = Task(
            id="test_task_001",
            priority=1,
            component="test",
            action="test_action",
            data={"test": True},
            created_at=time.time(),
            scheduled_at=time.time()
        )
        
        self.scheduler.add_task(task)
        next_task = self.scheduler.get_next_task()
        
        assert next_task is not None
        assert next_task.id == "test_task_001"
        assert next_task.priority == 1
    
    def test_complete_task(self):
        """Test completing tasks."""
        task = Task(
            id="test_task_001",
            priority=1,
            component="test",
            action="test_action",
            data={"test": True},
            created_at=time.time(),
            scheduled_at=time.time()
        )
        
        self.scheduler.add_task(task)
        
        # Complete successfully
        success = self.scheduler.complete_task(task.id, True)
        assert success is True
        
        # Next task should be None (completed)
        next_task = self.scheduler.get_next_task()
        assert next_task is None
    
    def test_task_priority_ordering(self):
        """Test that tasks are ordered by priority."""
        # Add tasks with different priorities
        high_priority = Task(
            id="high_task",
            priority=1,
            component="test",
            action="high_action",
            data={},
            created_at=time.time(),
            scheduled_at=time.time()
        )
        
        low_priority = Task(
            id="low_task",
            priority=3,
            component="test",
            action="low_action",
            data={},
            created_at=time.time(),
            scheduled_at=time.time()
        )
        
        # Add in reverse order
        self.scheduler.add_task(low_priority)
        self.scheduler.add_task(high_priority)
        
        # Should get high priority first
        next_task = self.scheduler.get_next_task()
        assert next_task.id == "high_task"
        assert next_task.priority == 1
    
    def test_scheduler_status(self):
        """Test scheduler status reporting."""
        status = self.scheduler.get_scheduler_status()
        
        assert "scheduler_status" in status
        assert "pending_tasks" in status
        assert "max_pending" in status
        assert "polling_interval" in status
        assert "running" in status
        assert "database_path" in status


class TestSocialMasking:
    """Test SOCIAL_MASKING functionality."""
    
    def setup_method(self):
        """Setup masking for tests."""
        self.masking = SocialMasking()
        self.masking.activate()
    
    def test_masking_initialization(self):
        """Test masking initialization."""
        assert self.masking.component_id == "social_masking"
        assert self.masking.component_type == "masking"
        assert self.masking.masking_status == MaskingStatus.MASKING_SECURE
        assert self.masking.max_cache_size == 100
        assert len(self.masking.protection_cache) == 0
    
    def test_protect_data(self):
        """Test data protection."""
        test_data = {
            "username": "testuser",
            "password": "secret123",
            "token": "abc123xyz",
            "public_info": "visible_data"
        }
        
        protected = self.masking.protect_data(test_data)
        
        assert isinstance(protected, ProtectedData)
        assert protected.original_data == test_data
        assert protected.protection_level == "standard"
        assert protected.access_required == "user"
        assert protected.created_at > 0
        
        # Check masking
        assert "password" in protected.masked_data
        assert protected.masked_data["password"] != "secret123"
        assert "secr***" in protected.masked_data["password"]
        
        # Public info should remain unchanged
        assert protected.masked_data["public_info"] == "visible_data"
    
    def test_protect_data_high_level(self):
        """Test high level protection."""
        test_data = {"password": "secret123", "api_key": "xyz789"}
        
        protected = self.masking.protect_data(test_data, "high", "admin")
        
        assert protected.protection_level == "high"
        assert protected.access_required == "admin"
        assert protected.masked_data["password"] == "***REDACTED***"
        assert protected.masked_data["api_key"] == "***REDACTED***"
    
    def test_reveal_data(self):
        """Test data revelation."""
        test_data = {"password": "secret123", "user": "test"}
        
        # Protect data
        protected = self.masking.protect_data(test_data)
        data_id = list(self.masking.protection_cache.keys())[-1]
        
        # Reveal with correct access level
        revealed = self.masking.reveal_data(data_id, "user")
        assert revealed is not None
        assert revealed == test_data
        
        # Try to reveal with insufficient access
        revealed_denied = self.masking.reveal_data(data_id, "public")
        assert revealed_denied is None
    
    def test_cache_limit(self):
        """Test cache size limit."""
        self.masking.max_cache_size = 3
        
        # Add more items than cache limit
        for i in range(5):
            test_data = {"item": f"value_{i}"}
            self.masking.protect_data(test_data)
        
        # Cache should not exceed limit
        assert len(self.masking.protection_cache) <= 3
    
    def test_masking_status(self):
        """Test masking status reporting."""
        status = self.masking.get_masking_status()
        
        assert "masking_status" in status
        assert "cached_items" in status
        assert "max_cache_size" in status
        assert "database_path" in status


class TestSocialNote:
    """Test SOCIAL_NOTE functionality."""
    
    def setup_method(self):
        """Setup note for tests."""
        self.note = SocialNote()
        self.note.activate()
    
    def test_note_initialization(self):
        """Test note initialization."""
        assert self.note.component_id == "social_note"
        assert self.note.component_type == "note"
        assert self.note.note_status == NoteStatus.NOTE_READY
        assert self.note.batch_size == 50
        assert self.note.max_log_entries == 10000
        assert len(self.note.batch_buffer) == 0
    
    def test_log_event(self):
        """Test event logging."""
        success = self.note.log_event("test_component", "INFO", "Test message")
        assert success is True
        
        # Check buffer
        assert len(self.note.batch_buffer) == 1
        assert self.note.batch_buffer[0].component == "test_component"
        assert self.note.batch_buffer[0].level == "INFO"
        assert self.note.batch_buffer[0].message == "Test message"
    
    def test_log_event_with_data(self):
        """Test event logging with data."""
        test_data = {"key": "value", "number": 42}
        success = self.note.log_event("test_component", "DEBUG", "Debug message", test_data)
        assert success is True
        
        entry = self.note.batch_buffer[0]
        assert entry.data == test_data
        assert entry.data["key"] == "value"
        assert entry.data["number"] == 42
    
    def test_batch_flush(self):
        """Test batch flushing."""
        # Add multiple entries
        for i in range(55):  # More than batch_size
            self.note.log_event("test", "INFO", f"Message {i}")
        
        # Should trigger flush
        assert len(self.note.batch_buffer) <= 50
        
        status = self.note.get_note_status()
        assert status["total_logs"] > 0
    
    def test_get_logs(self):
        """Test retrieving logs."""
        # Add some test logs
        self.note.log_event("comp1", "INFO", "Message 1")
        self.note.log_event("comp2", "ERROR", "Message 2")
        self.note.log_event("comp1", "DEBUG", "Message 3")
        
        # Force flush
        self.note._flush_batch()
        
        # Get all logs
        all_logs = self.note.get_logs()
        assert len(all_logs) == 3
        
        # Filter by component
        comp1_logs = self.note.get_logs(component="comp1")
        assert len(comp1_logs) == 2
        assert all(log.component == "comp1" for log in comp1_logs)
        
        # Filter by level
        error_logs = self.note.get_logs(level="ERROR")
        assert len(error_logs) == 1
        assert error_logs[0].level == "ERROR"
    
    def test_log_limit(self):
        """Test log entry limit."""
        self.note.max_log_entries = 10
        
        # Add more entries than limit
        for i in range(15):
            self.note.log_event("test", "INFO", f"Message {i}")
        
        self.note._flush_batch()
        self.note._cleanup_old_logs()
        
        status = self.note.get_note_status()
        assert status["total_logs"] <= 10
    
    def test_note_status(self):
        """Test note status reporting."""
        status = self.note.get_note_status()
        
        assert "note_status" in status
        assert "total_logs" in status
        assert "buffer_size" in status
        assert "batch_size" in status
        assert "max_log_entries" in status


class TestSocialComponentsRegistry:
    """Test SocialComponentsRegistry functionality."""
    
    def test_registry_singleton(self):
        """Test registry singleton pattern."""
        registry1 = SocialComponentsRegistry.get()
        registry2 = SocialComponentsRegistry.get()
        
        assert registry1 is registry2
        assert id(registry1) == id(registry2)
    
    def test_registry_initialization(self):
        """Test registry initialization."""
        registry = SocialComponentsRegistry()
        
        assert "social_scheduler" in registry._components
        assert "social_masking" in registry._components
        assert "social_note" in registry._components
        assert len(registry._components) == 3
    
    def test_get_component(self):
        """Test getting components from registry."""
        registry = SocialComponentsRegistry.get()
        
        scheduler = registry.get_component("social_scheduler")
        assert scheduler is not None
        assert scheduler.component_id == "social_scheduler"
        
        masking = registry.get_component("social_masking")
        assert masking is not None
        assert masking.component_id == "social_masking"
        
        note = registry.get_component("social_note")
        assert note is not None
        assert note.component_id == "social_note"
        
        # Non-existent component
        none_comp = registry.get_component("non_existent")
        assert none_comp is None
    
    def test_activate_all(self):
        """Test activating all components."""
        registry = SocialComponentsRegistry.get()
        
        results = registry.activate_all()
        
        assert len(results) == 3
        assert all(results.values()) is True
        
        # Check all components are active
        report = registry.status_report()
        assert report["active_components"] == 3
    
    def test_status_report(self):
        """Test registry status reporting."""
        registry = SocialComponentsRegistry.get()
        registry.activate_all()
        
        report = registry.status_report()
        
        assert "registry_status" in report
        assert "total_components" in report
        assert "active_components" in report
        assert "components" in report
        
        assert report["total_components"] == 3
        assert report["active_components"] == 3
        assert len(report["components"]) == 3


class TestLowRAMUtilities:
    """Test LOW_RAM utility functions."""
    
    def test_cleanup_social_memory(self):
        """Test memory cleanup utility."""
        # Should not raise any exceptions
        cleanup_social_memory()
    
    def test_get_social_memory_usage(self):
        """Test memory usage reporting."""
        usage = get_social_memory_usage()
        
        assert "total_objects" in usage
        assert "collectable_objects" in usage
        assert "gc_stats" in usage
        
        assert isinstance(usage["total_objects"], int)
        assert isinstance(usage["collectable_objects"], int)


class TestIntegration:
    """Integration tests for social components."""
    
    def test_scheduler_masking_integration(self):
        """Test integration between scheduler and masking."""
        registry = SocialComponentsRegistry.get()
        registry.activate_all()
        
        scheduler = registry.get_component("social_scheduler")
        masking = registry.get_component("social_masking")
        
        # Create task with sensitive data
        sensitive_data = {"password": "secret123", "operation": "test"}
        protected = masking.protect_data(sensitive_data)
        
        # Add task with protected data
        task = Task(
            id="secure_task",
            priority=1,
            component="secure_component",
            action="secure_operation",
            data=protected.masked_data,
            created_at=time.time(),
            scheduled_at=time.time()
        )
        
        success = scheduler.add_task(task)
        assert success is True
        
        # Retrieve and verify
        next_task = scheduler.get_next_task()
        assert next_task is not None
        assert next_task.data == protected.masked_data
    
    def test_all_components_workflow(self):
        """Test complete workflow with all components."""
        registry = SocialComponentsRegistry.get()
        registry.activate_all()
        
        scheduler = registry.get_component("social_scheduler")
        masking = registry.get_component("social_masking")
        note = registry.get_component("social_note")
        
        # 1. Protect sensitive data
        user_data = {"username": "testuser", "password": "secret123"}
        protected = masking.protect_data(user_data, "high", "admin")
        
        # 2. Log the protection
        note.log_event("security", "INFO", "User data protected", {"user": "testuser"})
        
        # 3. Schedule processing task
        task = Task(
            id="process_user",
            priority=1,
            component="user_processor",
            action="process_user_data",
            data=protected.masked_data,
            created_at=time.time(),
            scheduled_at=time.time()
        )
        
        scheduler.add_task(task)
        
        # 4. Get and complete task
        next_task = scheduler.get_next_task()
        assert next_task is not None
        assert next_task.id == "process_user"
        
        scheduler.complete_task(next_task.id, True)
        
        # 5. Log completion
        note.log_event("scheduler", "INFO", "Task completed", {"task_id": next_task.id})
        
        # 6. Verify everything worked
        status = registry.status_report()
        assert status["active_components"] == 3
        
        note_status = note.get_note_status()
        assert note_status["total_logs"] >= 2


if __name__ == "__main__":
    # Run tests directly
    pytest.main([__file__, "-v"])
