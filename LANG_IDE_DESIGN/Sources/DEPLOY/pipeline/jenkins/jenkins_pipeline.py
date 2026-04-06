"""
DEPLOY/pipeline/jenkins/jenkins_pipeline.py
Jenkins CI/CD pipeline for LANG_DESIGN_IDE
Primary source: COOKIE_DOG_Technical_Specifications.txt
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
from enum import Enum
import os
import json
import time
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime

class TriggerType(Enum):
    """Jenkins trigger types"""
    SCM = "scm"
    TIMER = "timer"
    UPSTREAM = "upstream"
    MANUAL = "manual"
    CRON = "cron"
    POLLSCM = "pollscm"

class BuildType(Enum):
    """Jenkins build types"""
    MAVEN = "maven"
    GRADLE = "gradle"
    PYTHON = "python"
    DOCKER = "docker"
    PIPELINE = "pipeline"
    FREESTYLE = "freestyle"

class ToolType(Enum):
    """Jenkins tool types"""
    GIT = "git"
    DOCKER = "docker"
    KUBERNETES = "kubernetes"
    SONARQUBE = "sonarqube"
    JUNIT = "junit"
    COBERTURA = "cobertura"
    CHECKSTYLE = "checkstyle"

class AgentType(Enum):
    """Jenkins agent types"""
    ANY = "any"
    LINUX = "linux"
    WINDOWS = "windows"
    DOCKER = "docker"
    KUBERNETES_AGENT = "kubernetes"
    LABEL_SPECIFIC = "label"

@dataclass
class JenkinsTool:
    """Jenkins tool definition"""
    name: str
    tool_type: ToolType
    installation: str
    configuration: Dict[str, Any]
    version: str

@dataclass
class JenkinsAgent:
    """Jenkins agent definition"""
    name: str
    agent_type: AgentType
    label: str
    docker_image: str
    working_dir: str
    environment: Dict[str, str]
    custom_workspace: str

@dataclass
class JenkinsStage:
    """Jenkins pipeline stage definition"""
    name: str
    steps: List[Dict[str, Any]]
    when: str
    post: List[Dict[str, Any]]
    fail_fast: bool
    parallel: bool

@dataclass
class JenkinsPipeline:
    """Jenkins pipeline definition"""
    name: str
    agent: JenkinsAgent
    environment: Dict[str, str]
    tools: List[JenkinsTool]
    triggers: List[Dict[str, Any]]
    options: Dict[str, Any]
    parameters: List[Dict[str, Any]]
    stages: List[JenkinsStage]
    post: List[Dict[str, Any]]
    libraries: List[str]

class JenkinsPipelineManager:
    """Jenkins CI/CD pipeline management"""
    
    def __init__(self):
        self.pipelines: Dict[str, JenkinsPipeline] = {}
        self.stages: Dict[str, JenkinsStage] = {}
        self.tools: Dict[str, JenkinsTool] = {}
        self.agents: Dict[str, JenkinsAgent] = {}
        self.environments: Dict[str, Any] = {}
        self.credentials: Dict[str, Any] = {}
        self.plugins: Dict[str, Any] = {}
        
        # Initialize default configurations
        self._initialize_default_pipelines()
        self._initialize_default_stages()
        self._initialize_default_tools()
        self._initialize_default_agents()
        self._initialize_default_environments()
    
    def create_ci_pipeline(self, config: Dict[str, Any]) -> JenkinsPipeline:
        """Create CI pipeline"""
        pipeline = JenkinsPipeline(
            name=config.get("name", "CI Pipeline"),
            agent=self._create_agent(config.get("agent", {})),
            environment=config.get("environment", {}),
            tools=self._create_tools(config.get("tools", {})),
            triggers=self._create_triggers(config.get("triggers", {})),
            options=config.get("options", {}),
            parameters=self._create_parameters(config.get("parameters", {})),
            stages=self._create_ci_stages(config.get("stages", {})),
            post=self._create_post_actions(config.get("post", {})),
            libraries=config.get("libraries", [])
        )
        
        self.pipelines[pipeline.name] = pipeline
        return pipeline
    
    def create_cd_pipeline(self, config: Dict[str, Any]) -> JenkinsPipeline:
        """Create CD pipeline"""
        pipeline = JenkinsPipeline(
            name=config.get("name", "CD Pipeline"),
            agent=self._create_agent(config.get("agent", {})),
            environment=config.get("environment", {}),
            tools=self._create_tools(config.get("tools", {})),
            triggers=self._create_triggers(config.get("triggers", {})),
            options=config.get("options", {}),
            parameters=self._create_parameters(config.get("parameters", {})),
            stages=self._create_cd_stages(config.get("stages", {})),
            post=self._create_post_actions(config.get("post", {})),
            libraries=config.get("libraries", [])
        )
        
        self.pipelines[pipeline.name] = pipeline
        return pipeline
    
    def create_security_pipeline(self, config: Dict[str, Any]) -> JenkinsPipeline:
        """Create security scanning pipeline"""
        pipeline = JenkinsPipeline(
            name=config.get("name", "Security Pipeline"),
            agent=self._create_agent(config.get("agent", {})),
            environment=config.get("environment", {}),
            tools=self._create_tools(config.get("tools", {})),
            triggers=self._create_triggers(config.get("triggers", {})),
            options=config.get("options", {}),
            parameters=self._create_parameters(config.get("parameters", {})),
            stages=self._create_security_stages(config.get("stages", {})),
            post=self._create_post_actions(config.get("post", {})),
            libraries=config.get("libraries", [])
        )
        
        self.pipelines[pipeline.name] = pipeline
        return pipeline
    
    def generate_jenkinsfile(self, pipeline: JenkinsPipeline, 
                           output_path: str = "Jenkinsfile") -> Dict[str, Any]:
        """Generate Jenkinsfile"""
        jenkinsfile_content = self._pipeline_to_jenkinsfile(pipeline)
        
        # Save Jenkinsfile
        with open(output_path, 'w') as f:
            f.write(jenkinsfile_content)
        
        return {
            "pipeline_name": pipeline.name,
            "filename": output_path,
            "stages_count": len(pipeline.stages),
            "generated_at": time.time()
        }
    
    def generate_declarative_pipeline(self, pipeline: JenkinsPipeline, 
                                   output_path: str = "Jenkinsfile") -> Dict[str, Any]:
        """Generate declarative Jenkinsfile"""
        jenkinsfile_content = self._pipeline_to_declarative(pipeline)
        
        # Save declarative Jenkinsfile
        with open(output_path, 'w') as f:
            f.write(jenkinsfile_content)
        
        return {
            "pipeline_name": pipeline.name,
            "filename": output_path,
            "stages_count": len(pipeline.stages),
            "generated_at": time.time()
        }
    
    def validate_pipeline(self, pipeline: JenkinsPipeline) -> Dict[str, Any]:
        """Validate Jenkins pipeline"""
        try:
            # Check required fields
            if not pipeline.name:
                return {"error": "Pipeline name is required"}
            
            if not pipeline.agent:
                return {"error": "Pipeline agent is required"}
            
            if not pipeline.stages:
                return {"error": "Pipeline stages are required"}
            
            # Validate stages
            for stage in pipeline.stages:
                if not stage.name:
                    return {"error": "Stage name is required"}
                if not stage.steps:
                    return {"error": f"Stage {stage.name} must have steps"}
            
            return {
                "valid": True,
                "pipeline_name": pipeline.name,
                "stages_count": len(pipeline.stages),
                "validated_at": time.time()
            }
        
        except Exception as e:
            return {
                "valid": False,
                "error": str(e),
                "validated_at": time.time()
            }
    
    def run_pipeline_locally(self, pipeline_name: str) -> Dict[str, Any]:
        """Run pipeline locally using Jenkins"""
        try:
            if pipeline_name not in self.pipelines:
                return {
                    "error": f"Pipeline {pipeline_name} not found",
                    "pipeline_name": pipeline_name
                }
            
            # Generate Jenkinsfile
            self.generate_jenkinsfile(self.pipelines[pipeline_name])
            
            # Run with Jenkins CLI
            cmd = ["jenkins-cli", "build"]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600
            )
            
            return {
                "pipeline_name": pipeline_name,
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "run_at": time.time()
            }
        
        except Exception as e:
            return {
                "pipeline_name": pipeline_name,
                "error": str(e),
                "run_at": time.time()
            }
    
    def _create_agent(self, agent_config: Dict[str, Any]) -> JenkinsAgent:
        """Create Jenkins agent"""
        return JenkinsAgent(
            name=agent_config.get("name", "default"),
            agent_type=AgentType(agent_config.get("type", "any")),
            label=agent_config.get("label", ""),
            docker_image=agent_config.get("docker_image", "python:3.11"),
            working_dir=agent_config.get("working_dir", ""),
            environment=agent_config.get("environment", {}),
            custom_workspace=agent_config.get("custom_workspace", "")
        )
    
    def _create_tools(self, tools_config: Dict[str, Any]) -> List[JenkinsTool]:
        """Create Jenkins tools"""
        tools = []
        
        # Git tool
        if tools_config.get("git", True):
            tools.append(JenkinsTool(
                name="git",
                tool_type=ToolType.GIT,
                installation="git",
                configuration={},
                version="latest"
            ))
        
        # Docker tool
        if tools_config.get("docker", True):
            tools.append(JenkinsTool(
                name="docker",
                tool_type=ToolType.DOCKER,
                installation="docker",
                configuration={},
                version="latest"
            ))
        
        # Kubernetes tool
        if tools_config.get("kubernetes", True):
            tools.append(JenkinsTool(
                name="kubectl",
                tool_type=ToolType.KUBERNETES,
                installation="kubectl",
                configuration={},
                version="latest"
            ))
        
        # SonarQube tool
        if tools_config.get("sonarqube", True):
            tools.append(JenkinsTool(
                name="sonarqube",
                tool_type=ToolType.SONARQUBE,
                installation="sonar-scanner",
                configuration={},
                version="latest"
            ))
        
        return tools
    
    def _create_triggers(self, triggers_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create Jenkins triggers"""
        triggers = []
        
        # SCM trigger
        if triggers_config.get("scm", True):
            triggers.append({
                "scm": {
                    "branches": ["main", "develop"],
                    "tags": ["v*"]
                }
            })
        
        # Timer trigger
        if triggers_config.get("timer", True):
            triggers.append({
                "cron": "H 2 * * 1-5"  # Weekdays at 2 AM
            })
        
        # Upstream trigger
        if triggers_config.get("upstream", True):
            triggers.append({
                "upstream": {
                    "upstreamProjects": "dependency-project",
                    "threshold": "SUCCESS"
                }
            })
        
        return triggers
    
    def _create_parameters(self, params_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create Jenkins parameters"""
        parameters = []
        
        # Environment parameter
        if params_config.get("environment", True):
            parameters.append({
                "name": "ENVIRONMENT",
                "type": "CHOICE",
                "choices": ["development", "staging", "production"],
                "description": "Target environment for deployment"
            })
        
        # Branch parameter
        if params_config.get("branch", True):
            parameters.append({
                "name": "BRANCH",
                "type": "STRING",
                "defaultValue": "main",
                "description": "Git branch to build"
            })
        
        # Manual deployment parameter
        if params_config.get("manual_deploy", True):
            parameters.append({
                "name": "DEPLOY_MANUAL",
                "type": "BOOLEAN",
                "defaultValue": false,
                "description": "Trigger manual deployment"
            })
        
        return parameters
    
    def _create_ci_stages(self, stages_config: Dict[str, Any]) -> List[JenkinsStage]:
        """Create CI stages"""
        stages = []
        
        # Lint stage
        stages.append(JenkinsStage(
            name="Lint",
            steps=[
                {
                    "name": "Checkout",
                    "type": "checkout",
                    "scm": {
                        "branch": "${params.BRANCH ?: 'main'}"
                    }
                },
                {
                    "name": "Setup Python",
                    "type": "sh",
                    "command": "python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
                },
                {
                    "name": "Run Linting",
                    "type": "sh",
                    "command": "flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics"
                },
                {
                    "name": "Code Formatting Check",
                    "type": "sh",
                    "command": "black --check --diff ."
                }
            ],
            when="",
            post=[],
            fail_fast=True,
            parallel=False
        )
        
        # Test stage
        stages.append(JenkinsStage(
            name="Test",
            steps=[
                {
                    "name": "Setup Test Environment",
                    "type": "sh",
                    "command": "source venv/bin/activate && pip install -r requirements.txt"
                },
                {
                    "name": "Run Tests",
                    "type": "sh",
                    "command": "pytest --cov=lang_ide --cov-report=xml --junitxml=test-results.xml"
                },
                {
                    "name": "Upload Coverage",
                    "type": "publishHTML",
                    "reportDir": "htmlcov",
                    "reportFiles": "index.html",
                    "keepAll": True,
                    "alwaysLinkToLastBuild": True
                },
                {
                    "name": "Publish Test Results",
                    "type": "junit",
                    "testResults": "test-results.xml"
                }
            ],
            when="",
            post=[],
            fail_fast=False,
            parallel=False
        )
        
        # Build stage
        stages.append(JenkinsStage(
            name="Build",
            steps=[
                {
                    "name": "Build Docker Image",
                    "type": "sh",
                    "command": """
                        docker build -t lang-ide:${BUILD_NUMBER} .
                        docker tag lang-ide:${BUILD_NUMBER} lang-ide:latest
                        docker push lang-ide:${BUILD_NUMBER}
                        docker push lang-ide:latest
                    """
                }
            ],
            when="",
            post=[],
            fail_fast=False,
            parallel=False
        ))
        
        return stages
    
    def _create_cd_stages(self, stages_config: Dict[str, Any]) -> List[JenkinsStage]:
        """Create CD stages"""
        stages = []
        
        # Deploy to staging
        stages.append(JenkinsStage(
            name="Deploy to Staging",
            steps=[
                {
                    "name": "Setup kubectl",
                    "type": "sh",
                    "command": "curl -LO https://storage.googleapis.com/kubernetes-release/release/v1.24.2/bin/linux/amd64/kubectl && chmod +x kubectl && sudo mv kubectl /usr/local/bin/"
                },
                {
                    "name": "Deploy to Staging",
                    "type": "sh",
                    "command": """
                        kubectl config use-context staging
                        kubectl set image deployment/lang-ide-app lang-ide:${BUILD_NUMBER} -n lang-ide-staging
                        kubectl rollout status deployment/lang-ide-app -n lang-ide-staging
                        kubectl rollout status deployment/lang-ide-app -n lang-ide-staging -w
                    """
                }
            ],
            when="params.ENVIRONMENT == 'staging'",
            post=[],
            fail_fast=False,
            parallel=False
        ))
        
        # Deploy to production
        stages.append(JenkinsStage(
            name="Deploy to Production",
            steps=[
                {
                    "name": "Setup kubectl",
                    "type": "sh",
                    "command": "curl -LO https://storage.googleapis.com/kubernetes-release/release/v1.24.2/bin/linux/amd64/kubectl && chmod +x kubectl && sudo mv kubectl /usr/local/bin/"
                },
                {
                    "name": "Deploy to Production",
                    "type": "sh",
                    "command": """
                        kubectl config use-context production
                        kubectl set image deployment/lang-ide-app lang-ide:${BUILD_NUMBER} -n lang-ide-production
                        kubectl rollout status deployment/lang-ide-app -n lang-ide-production
                        kubectl rollout status deployment/lang-ide-app -n lang-ide-production -w
                    """
                }
            ],
            when="params.ENVIRONMENT == 'production'",
            post=[],
            fail_fast=False,
            parallel=False
        ))
        
        return stages
    
    def _create_security_stages(self, stages_config: Dict[str, Any]) -> List[JenkinsStage]:
        """Create security scanning stages"""
        stages = []
        
        # Security scan stage
        stages.append(JenkinsStage(
            name="Security Scan",
            steps=[
                {
                    "name": "Run Trivy Security Scan",
                    "type": "sh",
                    "command": """
                        docker run --rm -v /var/run/docker.sock:/var/run/docker.sock -v $(pwd):/app aquasec/trivy:latest image --format json --output trivy-report.json lang-ide:latest
                        docker run --rm -v $(pwd):/app aquasec/trivy:latest fs --format json --output trivy-fs-report.json .
                    """
                },
                {
                    "name": "Publish Security Report",
                    "type": "archiveArtifacts",
                    "artifacts": "trivy-*.json",
                    "fingerprint": True
                }
            ],
            when="",
            post=[],
            fail_fast=False,
            parallel=False
        ))
        
        # Dependency check stage
        stages.append(JenkinsStage(
            name="Dependency Check",
            steps=[
                {
                    "name": "Run Safety Check",
                    "type": "sh",
                    "command": "pip install safety && safety check --json --output safety-report.json requirements.txt"
                },
                {
                    "name": "Publish Dependency Report",
                    "type": "archiveArtifacts",
                    "artifacts": "safety-report.json",
                    "fingerprint": True
                }
            ],
            when="",
            post=[],
            fail_fast=False,
            parallel=False
        ))
        
        return stages
    
    def _create_post_actions(self, post_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create post-build actions"""
        post_actions = []
        
        # Always cleanup
        if post_config.get("cleanup", True):
            post_actions.append({
                "always": {
                    "name": "Cleanup",
                    "type": "sh",
                    "command": "rm -rf venv || true"
                }
            })
        
        # Success notification
        if post_config.get("notification", True):
            post_actions.append({
                "success": {
                    "name": "Notify Success",
                    "type": "sh",
                    "command": "curl -X POST -H 'Content-Type: application/json' -d '{\"text\":\"Build successful\"}' https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK"
                }
            })
        
        # Failure notification
        if post_config.get("notification", True):
            post_actions.append({
                "failure": {
                    "name": "Notify Failure",
                    "type": "sh",
                    "command": "curl -X POST -H 'Content-Type: application/json' -d '{\"text\":\"Build failed\"}' https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK"
                }
            })
        
        return post_actions
    
    def _pipeline_to_jenkinsfile(self, pipeline: JenkinsPipeline) -> str:
        """Convert pipeline to Jenkinsfile (scripted)"""
        jenkinsfile = f"""pipeline {{
    agent {{ label '{pipeline.agent.label}' }}
    tools {{
        {self._tools_to_string(pipeline.tools)}
    }}
    environment {{
        {self._dict_to_string(pipeline.environment)}
    }}
    triggers {{
        {self._triggers_to_string(pipeline.triggers)}
    }}
    options {{
        {self._dict_to_string(pipeline.options)}
    }}
    parameters {{
        {self._parameters_to_string(pipeline.parameters)}
    }}
    stages {{
        {self._stages_to_string(pipeline.stages)}
    }}
    post {{
        {self._post_actions_to_string(pipeline.post)}
    }}
}}"""
        
        return jenkinsfile
    
    def _pipeline_to_declarative(self, pipeline: JenkinsPipeline) -> str:
        """Convert pipeline to declarative Jenkinsfile"""
        declarative = f"""pipeline {{
    agent {{ label '{pipeline.agent.label}' }}
    tools {{
        {self._tools_to_string(pipeline.tools)}
    }}
    environment {{
        {self._dict_to_string(pipeline.environment)}
    }}
    triggers {{
        {self._triggers_to_string(pipeline.triggers)}
    }}
    options {{
        {self._dict_to_string(pipeline.options)}
    }}
    parameters {{
        {self._parameters_to_string(pipeline.parameters)}
    }}
    stages {{
        stage('Lint') {{
            steps {{
                checkout scm
                sh 'python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt'
                sh 'flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics'
                sh 'black --check --diff .'
            }}
        }}
        stage('Test') {{
            steps {{
                sh 'source venv/bin/activate && pip install -r requirements.txt'
                sh 'pytest --cov=lang_ide --cov-report=xml --junitxml=test-results.xml'
                publishHTML([
                    reportDir: 'htmlcov',
                    reportFiles: 'index.html',
                    keepAll: true,
                    alwaysLinkToLastBuild: true
                ])
                junit 'test-results.xml'
            }}
        }}
        stage('Build') {{
            steps {{
                sh '''
                    docker build -t lang-ide:${{BUILD_NUMBER}} .
                    docker tag lang-ide:${{BUILD_NUMBER}} lang-ide:latest
                    docker push lang-ide:${{BUILD_NUMBER}}
                    docker push lang-ide:latest
                '''
            }}
        }}
    }}
}}"""
        
        return declarative
    
    def _tools_to_string(self, tools: List[JenkinsTool]) -> str:
        """Convert tools to string"""
        return "\n        ".join([f"tool '{tool.name}'" for tool in tools])
    
    def _triggers_to_string(self, triggers: List[Dict[str, Any]]) -> str:
        """Convert triggers to string"""
        return "\n        ".join([f"{k}: {json.dumps(v, indent=4)}" for trigger in triggers for k, v in trigger.items()])
    
    def _dict_to_string(self, dict_obj: Dict[str, Any]) -> str:
        """Convert dictionary to string"""
        return "\n        ".join([f"{k}: '{v}'" for k, v in dict_obj.items()])
    
    def _parameters_to_string(self, parameters: List[Dict[str, Any]]) -> str:
        """Convert parameters to string"""
        return "\n        ".join([f"parameter({json.dumps(param, indent=4)})" for param in parameters])
    
    def _stages_to_string(self, stages: List[JenkinsStage]) -> str:
        """Convert stages to string"""
        return "\n        ".join([f"stage('{stage.name}')" for stage in stages])
    
    def _post_actions_to_string(self, post_actions: List[Dict[str, Any]]) -> str:
        """Convert post actions to string"""
        return "\n        ".join([f"{k}: {json.dumps(v, indent=4)}" for action in post_actions for k, v in action.items()])
    
    def _initialize_default_pipelines(self):
        """Initialize default pipelines"""
        # CI Pipeline
        self.pipelines["CI"] = JenkinsPipeline(
            name="CI Pipeline",
            agent=self._create_agent({}),
            environment={},
            tools=[],
            triggers=[],
            options={},
            parameters=[],
            stages=[],
            post=[],
            libraries=[]
        )
        
        # CD Pipeline
        self.pipelines["CD"] = JenkinsPipeline(
            name="CD Pipeline",
            agent=self._create_agent({}),
            environment={},
            tools=[],
            triggers=[],
            options={},
            parameters=[],
            stages=[],
            post=[],
            libraries=[]
        )
        
        # Security Pipeline
        self.pipelines["Security"] = JenkinsPipeline(
            name="Security Pipeline",
            agent=self._create_agent({}),
            environment={},
            tools=[],
            triggers=[],
            options={},
            parameters=[],
            stages=[],
            post=[],
            libraries=[]
        )
    
    def _initialize_default_stages(self):
        """Initialize default stages"""
        # Lint stage
        self.stages["lint"] = JenkinsStage(
            name="lint",
            steps=[],
            when="",
            post=[],
            fail_fast=True,
            parallel=False
        )
        
        # Test stage
        self.stages["test"] = JenkinsStage(
            name="test",
            steps=[],
            when="",
            post=[],
            fail_fast=False,
            parallel=False
        )
    
    def _initialize_default_tools(self):
        """Initialize default tools"""
        self.tools["git"] = JenkinsTool(
            name="git",
            tool_type=ToolType.GIT,
            installation="git",
            configuration={},
            version="latest"
        )
        
        self.tools["docker"] = JenkinsTool(
            name="docker",
            tool_type=ToolType.DOCKER,
            installation="docker",
            configuration={},
            version="latest"
        )
    
    def _initialize_default_agents(self):
        """Initialize default agents"""
        self.agents["default"] = JenkinsAgent(
            name="default",
            agent_type=AgentType.ANY,
            label="",
            docker_image="python:3.11",
            working_dir="",
            environment={},
            custom_workspace=""
        )
        
        self.agents["docker"] = JenkinsAgent(
            name="docker",
            agent_type=AgentType.DOCKER,
            label="docker",
            docker_image="python:3.11",
            working_dir="",
            environment={},
            custom_workspace=""
        )
    
    def _initialize_default_environments(self):
        """Initialize default environments"""
        self.environments["development"] = {
            "name": "development",
            "url": "https://dev.lang-ide.jenkins.io",
            "variables": {
                "ENVIRONMENT": "development",
                "DEBUG": "true"
            }
        }
        
        self.environments["staging"] = {
            "name": "staging",
            "url": "https://staging.lang-ide.jenkins.io",
            "variables": {
                "ENVIRONMENT": "staging",
                "DEBUG": "false"
            }
        }
        
        self.environments["production"] = {
            "name": "production",
            "url": "https://lang-ide.jenkins.io",
            "variables": {
                "ENVIRONMENT": "production",
                "DEBUG": "false"
            }
        }
    
    def save_configuration(self, filepath: str):
        """Save Jenkins configuration"""
        config_data = {
            "pipelines": {name: self._pipeline_to_dict(pipeline) for name, pipeline in self.pipelines.items()},
            "stages": {name: self._stage_to_dict(stage) for name, stage in self.stages.items()},
            "tools": {name: self._tool_to_dict(tool) for name, tool in self.tools.items()},
            "agents": {name: self._agent_to_dict(agent) for name, agent in self.agents.items()},
            "environments": self.environments,
            "credentials": self.credentials,
            "plugins": self.plugins,
            "saved_at": time.time()
        }
        
        with open(filepath, 'w') as f:
            json.dump(config_data, f, indent=2, default=str)
    
    def _pipeline_to_dict(self, pipeline: JenkinsPipeline) -> Dict[str, Any]:
        """Convert pipeline to dictionary"""
        return {
            "name": pipeline.name,
            "agent": self._agent_to_dict(pipeline.agent),
            "environment": pipeline.environment,
            "tools": [self._tool_to_dict(tool) for tool in pipeline.tools],
            "triggers": pipeline.triggers,
            "options": pipeline.options,
            "parameters": pipeline.parameters,
            "stages": [self._stage_to_dict(stage) for stage in pipeline.stages],
            "post": pipeline.post,
            "libraries": pipeline.libraries
        }
    
    def _stage_to_dict(self, stage: JenkinsStage) -> Dict[str, Any]:
        """Convert stage to dictionary"""
        return {
            "name": stage.name,
            "steps": stage.steps,
            "when": stage.when,
            "post": stage.post,
            "fail_fast": stage.fail_fast,
            "parallel": stage.parallel
        }
    
    def _tool_to_dict(self, tool: JenkinsTool) -> Dict[str, Any]:
        """Convert tool to dictionary"""
        return {
            "name": tool.name,
            "tool_type": tool.tool_type.value,
            "installation": tool.installation,
            "configuration": tool.configuration,
            "version": tool.version
        }
    
    def _agent_to_dict(self, agent: JenkinsAgent) -> Dict[str, Any]:
        """Convert agent to dictionary"""
        return {
            "name": agent.name,
            "agent_type": agent.agent_type.value,
            "label": agent.label,
            "docker_image": agent.docker_image,
            "working_dir": agent.working_dir,
            "environment": agent.environment,
            "custom_workspace": agent.custom_workspace
        }

# Export main class
__all__ = ['JenkinsPipelineManager', 'JenkinsPipeline', 'JenkinsStage', 'JenkinsTool', 'JenkinsAgent', 'TriggerType', 'BuildType', 'ToolType', 'AgentType']
