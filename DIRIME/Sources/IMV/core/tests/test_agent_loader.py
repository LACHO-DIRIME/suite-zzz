# test_agent_loader.py — LOW_RAM compatible
# Unit tests for AGENT_LOADER - Session 2 Sprint 4

import pytest
import time
import tempfile
import os
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from IMV.core.agent_loader import (
    AgentLoaderRegistry, AgentLoader, AgentLastDinnerIntegration,
    AgentDefinition, AgentSession, AgentType, AgentStatus,
    cleanup_agent_memory, get_agent_memory_usage
)


class TestAgentDefinition:
    """Test AgentDefinition data class."""
    
    def test_agent_definition_creation(self):
        """Test creating AgentDefinition."""
        agent_def = AgentDefinition(
            agent_id="test_agent",
            agent_type=AgentType.GREEN,
            genesis="SUITE SOBERANA",
            version="1.0",
            tipo="AGENTE ASISTENTE",
            padre="rational_day.theater",
            operations={"test_op": "test operation"},
            metadata={"term": "active"},
            file_path="/test/path/agent.green",
            loaded_at=time.time()
        )
        
        assert agent_def.agent_id == "test_agent"
        assert agent_def.agent_type == AgentType.GREEN
        assert agent_def.genesis == "SUITE SOBERANA"
        assert agent_def.version == "1.0"
        assert agent_def.tipo == "AGENTE ASISTENTE"
        assert agent_def.padre == "rational_day.theater"
        assert agent_def.operations["test_op"] == "test operation"
        assert agent_def.metadata["term"] == "active"
        assert agent_def.file_path == "/test/path/agent.green"
        assert agent_def.loaded_at > 0
    
    def test_agent_definition_defaults(self):
        """Test AgentDefinition with default values."""
        agent_def = AgentDefinition(
            agent_id="test_agent",
            agent_type=AgentType.BLUE,
            genesis="UNKNOWN",
            version="1.0",
            tipo="AGENTE",
            padre="UNKNOWN",
            operations={},
            metadata={},
            file_path="/test/path/agent.blue",
            loaded_at=time.time()
        )
        
        assert agent_def.operations == {}
        assert agent_def.metadata == {}


class TestAgentSession:
    """Test AgentSession data class."""
    
    def test_agent_session_creation(self):
        """Test creating AgentSession."""
        session = AgentSession(
            agent_id="test_agent",
            session_id="abc123",
            user_alias="test_user",
            created_at=time.time(),
            status="active"
        )
        
        assert session.agent_id == "test_agent"
        assert session.session_id == "abc123"
        assert session.user_alias == "test_user"
        assert session.created_at > 0
        assert session.status == "active"
        assert session.context == {}
    
    def test_agent_session_with_context(self):
        """Test AgentSession with context."""
        context = {"last_operation": "test_op", "counter": 5}
        session = AgentSession(
            agent_id="test_agent",
            session_id="def456",
            user_alias="another_user",
            created_at=time.time(),
            status="active",
            context=context
        )
        
        assert session.context == context
        assert session.context["last_operation"] == "test_op"
        assert session.context["counter"] == 5


class TestAgentLoader:
    """Test AgentLoader functionality."""
    
    def setup_method(self):
        """Setup agent loader for tests."""
        self.loader = AgentLoader()
    
    def test_loader_initialization(self):
        """Test loader initialization."""
        assert self.loader.agents_dir == Path("RUNTIME/AGENTS")
        assert self.loader.max_loaded_agents == 20
        assert self.loader.max_active_sessions == 50
        assert len(self.loader.loaded_agents) == 0
        assert len(self.loader.active_sessions) == 0
    
    def test_discover_agents(self):
        """Test agent discovery."""
        agents = self.loader.discover_agents()
        
        # Should find some agents in the test environment
        assert isinstance(agents, list)
        assert len(agents) > 0
        
        # Check that paths are strings
        for agent_path in agents:
            assert isinstance(agent_path, str)
            assert agent_path.endswith(('.green', '.blue'))
    
    def test_parse_agent_file(self):
        """Test parsing agent files."""
        agents = self.loader.discover_agents()
        
        if agents:
            # Try to parse first found agent
            agent_def = self.loader.parse_agent_file(agents[0])
            
            if agent_def:
                assert isinstance(agent_def, AgentDefinition)
                assert agent_def.agent_id is not None
                assert agent_def.agent_type in [AgentType.GREEN, AgentType.BLUE]
                assert agent_def.file_path == agents[0]
                assert agent_def.loaded_at > 0
    
    def test_load_agent(self):
        """Test loading agents."""
        agents = self.loader.discover_agents()
        
        if agents:
            # Get agent ID from first agent
            first_agent = agents[0]
            agent_id = Path(first_agent).stem
            
            # Load agent
            success = self.loader.load_agent(agent_id)
            
            if success:
                assert agent_id in self.loader.loaded_agents
                agent_def = self.loader.get_agent(agent_id)
                assert agent_def is not None
                assert agent_def.agent_id == agent_id
    
    def test_load_nonexistent_agent(self):
        """Test loading non-existent agent."""
        success = self.loader.load_agent("nonexistent_agent")
        assert success is False
    
    def test_unload_agent(self):
        """Test unloading agents."""
        agents = self.loader.discover_agents()
        
        if agents:
            # Load an agent first
            agent_id = Path(agents[0]).stem
            self.loader.load_agent(agent_id)
            
            # Then unload it
            success = self.loader.unload_agent(agent_id)
            assert success is True
            assert agent_id not in self.loader.loaded_agents
    
    def test_unload_nonexistent_agent(self):
        """Test unloading non-existent agent."""
        success = self.loader.unload_agent("nonexistent_agent")
        assert success is False
    
    def test_list_loaded_agents(self):
        """Test listing loaded agents."""
        # Initially empty
        all_agents = self.loader.list_loaded_agents()
        assert isinstance(all_agents, list)
        assert len(all_agents) == 0
        
        # Load some agents
        agents = self.loader.discover_agents()
        loaded_count = 0
        
        for agent_path in agents[:3]:  # Load up to 3 agents
            agent_id = Path(agent_path).stem
            if self.loader.load_agent(agent_id):
                loaded_count += 1
        
        # Check list
        all_agents = self.loader.list_loaded_agents()
        assert len(all_agents) == loaded_count
        
        # Filter by type
        green_agents = self.loader.list_loaded_agents(AgentType.GREEN)
        blue_agents = self.loader.list_loaded_agents(AgentType.BLUE)
        
        assert isinstance(green_agents, list)
        assert isinstance(blue_agents, list)
        assert len(green_agents) + len(blue_agents) == loaded_count
    
    def test_create_session(self):
        """Test creating agent sessions."""
        agents = self.loader.discover_agents()
        
        if agents:
            # Load an agent first
            agent_id = Path(agents[0]).stem
            if self.loader.load_agent(agent_id):
                # Create session
                session_id = self.loader.create_session(agent_id, "test_user")
                
                if session_id:
                    assert isinstance(session_id, str)
                    assert len(session_id) == 16  # SHA256 hash truncated
                    assert session_id in self.loader.active_sessions
                    
                    session = self.loader.get_session(session_id)
                    assert session is not None
                    assert session.agent_id == agent_id
                    assert session.user_alias == "test_user"
                    assert session.status == "active"
    
    def test_create_session_unloaded_agent(self):
        """Test creating session for unloaded agent."""
        session_id = self.loader.create_session("nonexistent_agent", "test_user")
        assert session_id is None
    
    def test_close_session(self):
        """Test closing agent sessions."""
        agents = self.loader.discover_agents()
        
        if agents:
            # Load agent and create session
            agent_id = Path(agents[0]).stem
            if self.loader.load_agent(agent_id):
                session_id = self.loader.create_session(agent_id, "test_user")
                
                if session_id:
                    # Close session
                    success = self.loader.close_session(session_id)
                    assert success is True
                    assert session_id not in self.loader.active_sessions
    
    def test_close_nonexistent_session(self):
        """Test closing non-existent session."""
        success = self.loader.close_session("nonexistent_session")
        assert success is False
    
    def test_get_agent_status(self):
        """Test getting agent status."""
        agents = self.loader.discover_agents()
        
        if agents:
            agent_id = Path(agents[0]).stem
            
            # Status for unloaded agent
            status = self.loader.get_agent_status(agent_id)
            assert status["status"] == "not_loaded"
            
            # Load agent and check status
            if self.loader.load_agent(agent_id):
                status = self.loader.get_agent_status(agent_id)
                assert status["status"] == "loaded"
                assert "agent_type" in status
                assert "genesis" in status
                assert "version" in status
                assert "operations_count" in status
                assert "active_sessions" in status
                assert "loaded_at" in status
                assert "file_path" in status
    
    def test_get_loader_status(self):
        """Test getting loader status."""
        status = self.loader.get_loader_status()
        
        assert "loaded_agents" in status
        assert "max_loaded" in status
        assert "green_agents" in status
        assert "blue_agents" in status
        assert "active_sessions" in status
        assert "max_sessions" in status
        assert "agents_directory" in status
        
        assert status["loaded_agents"] == len(self.loader.loaded_agents)
        assert status["max_loaded"] == self.loader.max_loaded_agents
        assert status["active_sessions"] == len(self.loader.active_sessions)
        assert status["max_sessions"] == self.loader.max_active_sessions
    
    def test_max_loaded_agents_limit(self):
        """Test maximum loaded agents limit."""
        # Set a low limit for testing
        self.loader.max_loaded_agents = 2
        
        agents = self.loader.discover_agents()
        loaded_count = 0
        
        # Try to load more than the limit
        for agent_path in agents[:5]:  # Try to load 5 agents
            agent_id = Path(agent_path).stem
            if self.loader.load_agent(agent_id):
                loaded_count += 1
        
        # Should not exceed limit
        assert len(self.loader.loaded_agents) <= 2
    
    def test_max_sessions_limit(self):
        """Test maximum active sessions limit."""
        # Set a low limit for testing
        self.loader.max_active_sessions = 2
        
        agents = self.loader.discover_agents()
        
        # Load one agent
        if agents:
            agent_id = Path(agents[0]).stem
            if self.loader.load_agent(agent_id):
                # Try to create more sessions than limit
                session_count = 0
                for i in range(5):
                    session_id = self.loader.create_session(agent_id, f"user_{i}")
                    if session_id:
                        session_count += 1
                
                # Should not exceed limit
                assert len(self.loader.active_sessions) <= 2


class TestAgentLastDinnerIntegration:
    """Test AgentLastDinnerIntegration functionality."""
    
    def setup_method(self):
        """Setup integration for tests."""
        from IMV.core.agent_loader import AgentLoader
        self.loader = AgentLoader()
        self.integration = AgentLastDinnerIntegration(self.loader)
    
    def test_integration_initialization(self):
        """Test integration initialization."""
        assert self.integration.agent_loader is self.loader
    
    def test_execute_agent_operation_success(self):
        """Test successful agent operation execution."""
        agents = self.loader.discover_agents()
        
        if agents:
            # Load agent and create session
            agent_id = Path(agents[0]).stem
            if self.loader.load_agent(agent_id):
                session_id = self.loader.create_session(agent_id, "test_user")
                
                if session_id:
                    # Get available operations
                    agent = self.loader.get_agent(agent_id)
                    if agent and agent.operations:
                        operation = list(agent.operations.keys())[0]
                        
                        # Execute operation
                        result = self.integration.execute_agent_operation(
                            session_id, operation, {"test": True}
                        )
                        
                        assert result["status"] == "success"
                        assert result["session_id"] == session_id
                        assert result["agent_id"] == agent_id
                        assert result["operation"] == operation
                        assert "timestamp" in result
    
    def test_execute_agent_operation_invalid_session(self):
        """Test execution with invalid session."""
        result = self.integration.execute_agent_operation(
            "invalid_session", "test_operation"
        )
        
        assert result["error"] == "session_not_active"
    
    def test_execute_agent_operation_invalid_operation(self):
        """Test execution with invalid operation."""
        agents = self.loader.discover_agents()
        
        if agents:
            agent_id = Path(agents[0]).stem
            if self.loader.load_agent(agent_id):
                session_id = self.loader.create_session(agent_id, "test_user")
                
                if session_id:
                    # Try to execute non-existent operation
                    result = self.integration.execute_agent_operation(
                        session_id, "nonexistent_operation"
                    )
                    
                    assert result["error"] == "operation_not_found"
    
    def test_get_agent_operations(self):
        """Test getting agent operations."""
        agents = self.loader.discover_agents()
        
        if agents:
            agent_id = Path(agents[0]).stem
            
            # Operations for unloaded agent
            operations = self.integration.get_agent_operations(agent_id)
            assert operations == []
            
            # Operations for loaded agent
            if self.loader.load_agent(agent_id):
                operations = self.integration.get_agent_operations(agent_id)
                assert isinstance(operations, list)
                
                agent = self.loader.get_agent(agent_id)
                if agent:
                    assert len(operations) == len(agent.operations)
                    for op in agent.operations:
                        assert op in operations
    
    def test_validate_agent_session(self):
        """Test validating agent sessions."""
        agents = self.loader.discover_agents()
        
        if agents:
            agent_id = Path(agents[0]).stem
            if self.loader.load_agent(agent_id):
                session_id = self.loader.create_session(agent_id, "test_user")
                
                if session_id:
                    # Valid session
                    is_valid = self.integration.validate_agent_session(session_id)
                    assert is_valid is True
                    
                    # Close session and validate
                    self.loader.close_session(session_id)
                    is_valid = self.integration.validate_agent_session(session_id)
                    assert is_valid is False
        
        # Invalid session
        is_valid = self.integration.validate_agent_session("invalid_session")
        assert is_valid is False


class TestAgentLoaderRegistry:
    """Test AgentLoaderRegistry functionality."""
    
    def test_registry_singleton(self):
        """Test registry singleton pattern."""
        registry1 = AgentLoaderRegistry.get()
        registry2 = AgentLoaderRegistry.get()
        
        assert registry1 is registry2
        assert id(registry1) == id(registry2)
    
    def test_registry_initialization(self):
        """Test registry initialization."""
        registry = AgentLoaderRegistry()
        
        assert hasattr(registry, 'loader')
        assert hasattr(registry, 'last_dinner')
        assert isinstance(registry.loader, AgentLoader)
        assert isinstance(registry.last_dinner, AgentLastDinnerIntegration)
    
    def test_get_loader(self):
        """Test getting loader from registry."""
        registry = AgentLoaderRegistry.get()
        loader = registry.get_loader()
        
        assert isinstance(loader, AgentLoader)
        assert loader is registry.loader
    
    def test_get_last_dinner(self):
        """Test getting LAST_DINNER integration from registry."""
        registry = AgentLoaderRegistry.get()
        last_dinner = registry.get_last_dinner()
        
        assert isinstance(last_dinner, AgentLastDinnerIntegration)
        assert last_dinner is registry.last_dinner


class TestLowRAMUtilities:
    """Test LOW_RAM utility functions."""
    
    def test_cleanup_agent_memory(self):
        """Test memory cleanup utility."""
        # Should not raise any exceptions
        cleanup_agent_memory()
    
    def test_get_agent_memory_usage(self):
        """Test memory usage reporting."""
        usage = get_agent_memory_usage()
        
        assert "total_objects" in usage
        assert "collectable_objects" in usage
        assert "gc_stats" in usage
        
        assert isinstance(usage["total_objects"], int)
        assert isinstance(usage["collectable_objects"], int)


class TestIntegration:
    """Integration tests for agent loader."""
    
    def test_complete_workflow(self):
        """Test complete agent workflow."""
        registry = AgentLoaderRegistry.get()
        loader = registry.get_loader()
        last_dinner = registry.get_last_dinner()
        
        # 1. Discover agents
        agents = loader.discover_agents()
        assert len(agents) > 0
        
        # 2. Load an agent
        agent_id = Path(agents[0]).stem
        success = loader.load_agent(agent_id)
        
        if success:
            # 3. Create session
            session_id = loader.create_session(agent_id, "test_user")
            
            if session_id:
                # 4. Get operations
                operations = last_dinner.get_agent_operations(agent_id)
                assert isinstance(operations, list)
                
                # 5. Execute operation if available
                if operations:
                    result = last_dinner.execute_agent_operation(
                        session_id, operations[0], {"test": True}
                    )
                    assert result["status"] == "success"
                
                # 6. Close session
                close_success = loader.close_session(session_id)
                assert close_success is True
            
            # 7. Unload agent
            unload_success = loader.unload_agent(agent_id)
            assert unload_success is True
        
        # 8. Check final status
        status = loader.get_loader_status()
        assert "loaded_agents" in status
        assert "active_sessions" in status
    
    def test_multiple_agents_workflow(self):
        """Test workflow with multiple agents."""
        registry = AgentLoaderRegistry.get()
        loader = registry.get_loader()
        
        # Load multiple agents
        agents = loader.discover_agents()
        loaded_agents = []
        
        for agent_path in agents[:3]:  # Load up to 3 agents
            agent_id = Path(agent_path).stem
            if loader.load_agent(agent_id):
                loaded_agents.append(agent_id)
        
        # Create sessions for all loaded agents
        sessions = []
        for agent_id in loaded_agents:
            session_id = loader.create_session(agent_id, f"user_{agent_id}")
            if session_id:
                sessions.append((agent_id, session_id))
        
        # Verify all sessions are valid
        last_dinner = registry.get_last_dinner()
        for agent_id, session_id in sessions:
            is_valid = last_dinner.validate_agent_session(session_id)
            assert is_valid is True
        
        # Close all sessions
        for agent_id, session_id in sessions:
            success = loader.close_session(session_id)
            assert success is True
        
        # Unload all agents
        for agent_id in loaded_agents:
            success = loader.unload_agent(agent_id)
            assert success is True
        
        # Verify cleanup
        status = loader.get_loader_status()
        assert status["loaded_agents"] == 0
        assert status["active_sessions"] == 0


if __name__ == "__main__":
    # Run tests directly
    pytest.main([__file__, "-v"])
