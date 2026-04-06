"""
DEPLOY/pipeline/github/github_actions_fixed.py
GitHub Actions CI/CD pipeline for LANG_DESIGN_IDE - Fixed version
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
from enum import Enum
import os
import json
import time
import subprocess
import yaml
from pathlib import Path
from datetime import datetime

class TriggerType(Enum):
    """GitHub Actions trigger types"""
    PUSH = "push"
    PULL_REQUEST = "pull_request"
    SCHEDULE = "schedule"
    WORKFLOW_DISPATCH = "workflow_dispatch"
    WEBHOOK = "webhook"

class RunnerType(Enum):
    """GitHub Actions runner types"""
    UBUNTU_LATEST = "ubuntu-latest"
    UBUNTU_20_04 = "ubuntu-20.04"
    UBUNTU_22_04 = "ubuntu-22.04"
    WINDOWS_LATEST = "windows-latest"
    MACOS_LATEST = "macos-latest"
    SELF_HOSTED = "self-hosted"

class JobStrategy(Enum):
    """GitHub Actions job strategies"""
    MATRIX = "matrix"
    PARALLEL = "parallel"
    SEQUENTIAL = "sequential"
    CONDITIONAL = "conditional"

class CacheType(Enum):
    """GitHub Actions cache types"""
    NODE_MODULES = "node_modules"
    PYTHON_PACKAGES = "python_packages"
    DOCKER_LAYERS = "docker_layers"
    BUILD_CACHE = "build_cache"
    DEPENDENCIES = "dependencies"

@dataclass
class GitHubAction:
    """GitHub Action definition"""
    name: str
    uses: str
    action_with: Dict[str, Any]
    run: str
    env: Dict[str, str]
    condition: str
    timeout_minutes: int
    continue_on_error: bool

@dataclass
class GitHubJob:
    """GitHub Actions job definition"""
    name: str
    runs_on: RunnerType
    needs: List[str]
    strategy: Dict[str, Any]
    steps: List[Dict[str, Any]]
    environment: str
    outputs: Dict[str, str]
    permissions: Dict[str, str]
    timeout_minutes: int
    if_condition: str

@dataclass
class GitHubWorkflow:
    """GitHub Actions workflow definition"""
    name: str
    on: Dict[str, Any]
    env: Dict[str, str]
    jobs: Dict[str, GitHubJob]
    permissions: Dict[str, str]
    concurrency: Dict[str, Any]
    defaults: Dict[str, Any]

class GitHubActionsManager:
    """GitHub Actions CI/CD pipeline management"""
    
    def __init__(self):
        self.workflows: Dict[str, GitHubWorkflow] = {}
        self.jobs: Dict[str, GitHubJob] = {}
        self.actions: Dict[str, GitHubAction] = {}
        self.environments: Dict[str, Any] = {}
        self.caches: Dict[str, Any] = {}
        self.artifacts: Dict[str, Any] = {}
        self.reports: Dict[str, Any] = {}
        
        # Initialize default configurations
        self._initialize_default_workflows()
        self._initialize_default_jobs()
        self._initialize_default_actions()
        self._initialize_default_environments()
    
    def create_ci_workflow(self, config: Dict[str, Any]) -> GitHubWorkflow:
        """Create CI workflow"""
        workflow = GitHubWorkflow(
            name=config.get("name", "CI Pipeline"),
            on={
                "push": {
                    "branches": ["main", "develop"],
                    "tags": ["v*"]
                },
                "pull_request": {
                    "branches": ["main", "develop"]
                }
            },
            env=config.get("env", {}),
            jobs=self._create_ci_jobs(config),
            permissions={
                "contents": "read",
                "actions": "read",
                "checks": "write",
                "pull-requests": "write"
            },
            concurrency={
                "group": "ci",
                "cancel-in-progress": True
            },
            defaults={
                "run": {
                    "shell": "bash"
                }
            }
        )
        
        self.workflows[workflow.name] = workflow
        return workflow
    
    def create_cd_workflow(self, config: Dict[str, Any]) -> GitHubWorkflow:
        """Create CD workflow"""
        workflow = GitHubWorkflow(
            name=config.get("name", "CD Pipeline"),
            on={
                "push": {
                    "tags": ["v*"]
                },
                "workflow_dispatch": {}
            },
            env=config.get("env", {}),
            jobs=self._create_cd_jobs(config),
            permissions={
                "contents": "write",
                "actions": "read",
                "packages": "write",
                "deployments": "write"
            },
            concurrency={
                "group": "cd",
                "cancel-in-progress": True
            },
            defaults={
                "run": {
                    "shell": "bash"
                }
            }
        )
        
        self.workflows[workflow.name] = workflow
        return workflow
    
    def create_security_workflow(self, config: Dict[str, Any]) -> GitHubWorkflow:
        """Create security scanning workflow"""
        workflow = GitHubWorkflow(
            name=config.get("name", "Security Pipeline"),
            on={
                "push": {
                    "branches": ["main", "develop"]
                },
                "schedule": [
                    {"cron": "0 2 * * 1"}  # Weekly on Monday at 2 AM
                ],
                "workflow_dispatch": {}
            },
            env=config.get("env", {}),
            jobs=self._create_security_jobs(config),
            permissions={
                "contents": "read",
                "actions": "read",
                "security-events": "write",
                "pull-requests": "write"
            },
            concurrency={
                "group": "security",
                "cancel-in-progress": True
            },
            defaults={
                "run": {
                    "shell": "bash"
                }
            }
        )
        
        self.workflows[workflow.name] = workflow
        return workflow
    
    def generate_workflow_file(self, workflow: GitHubWorkflow, 
                           output_path: str = ".github/workflows") -> Dict[str, Any]:
        """Generate GitHub Actions workflow file"""
        workflow_dict = self._workflow_to_dict(workflow)
        
        # Create output directory
        os.makedirs(output_path, exist_ok=True)
        
        # Save workflow file
        filename = f"{output_path}/{workflow.name.lower().replace(' ', '_')}.yml"
        with open(filename, 'w') as f:
            yaml.dump(workflow_dict, f, default_flow_style=False, indent=2)
        
        return {
            "workflow_name": workflow.name,
            "filename": filename,
            "jobs_count": len(workflow.jobs),
            "generated_at": time.time()
        }
    
    def validate_workflow(self, workflow: GitHubWorkflow) -> Dict[str, Any]:
        """Validate GitHub Actions workflow"""
        try:
            workflow_dict = self._workflow_to_dict(workflow)
            
            # Validate YAML syntax
            yaml.safe_load(yaml.dump(workflow_dict))
            
            # Validate required fields
            if not workflow.name:
                return {"error": "Workflow name is required"}
            
            if not workflow.on:
                return {"error": "Workflow triggers are required"}
            
            if not workflow.jobs:
                return {"error": "Workflow jobs are required"}
            
            # Validate jobs
            for job_name, job in workflow.jobs.items():
                if not job.runs_on:
                    return {"error": f"Job {job_name} must specify runs_on"}
                
                if not job.steps:
                    return {"error": f"Job {job_name} must have steps"}
            
            return {
                "valid": True,
                "workflow_name": workflow.name,
                "jobs_count": len(workflow.jobs),
                "validated_at": time.time()
            }
        
        except Exception as e:
            return {
                "valid": False,
                "error": str(e),
                "validated_at": time.time()
            }
    
    def run_workflow_locally(self, workflow_name: str) -> Dict[str, Any]:
        """Run workflow locally using act"""
        try:
            if workflow_name not in self.workflows:
                return {
                    "error": f"Workflow {workflow_name} not found",
                    "workflow_name": workflow_name
                }
            
            # Run workflow with act
            cmd = ["act", "-j", workflow_name, "-v"]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600
            )
            
            return {
                "workflow_name": workflow_name,
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "run_at": time.time()
            }
        
        except Exception as e:
            return {
                "workflow_name": workflow_name,
                "error": str(e),
                "run_at": time.time()
            }
    
    def _create_ci_jobs(self, config: Dict[str, Any]) -> Dict[str, GitHubJob]:
        """Create CI jobs"""
        jobs = {}
        
        # Lint job
        jobs["lint"] = GitHubJob(
            name="Lint",
            runs_on=RunnerType.UBUNTU_LATEST,
            needs=[],
            strategy={},
            steps=[
                {
                    "name": "Checkout",
                    "uses": "actions/checkout@v4",
                    "action_with": {},
                    "run": "",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 5,
                    "continue_on_error": False
                },
                {
                    "name": "Setup Python",
                    "uses": "actions/setup-python@v4",
                    "action_with": {"python-version": "3.11"},
                    "run": "",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 5,
                    "continue_on_error": False
                },
                {
                    "name": "Install dependencies",
                    "uses": "",
                    "action_with": {},
                    "run": "pip install -r requirements.txt",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 10,
                    "continue_on_error": False
                },
                {
                    "name": "Run linting",
                    "uses": "",
                    "action_with": {},
                    "run": "flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 10,
                    "continue_on_error": False
                }
            ],
            environment="",
            outputs={},
            permissions={
                "contents": "read"
            },
            timeout_minutes=15,
            if_condition=""
        )
        
        # Test job
        jobs["test"] = GitHubJob(
            name="Test",
            runs_on=RunnerType.UBUNTU_LATEST,
            needs=["lint"],
            strategy={
                "matrix": {
                    "python-version": ["3.9", "3.10", "3.11"],
                    "os": [RunnerType.UBUNTU_LATEST.value, RunnerType.UBUNTU_22_04.value]
                }
            },
            steps=[
                {
                    "name": "Checkout",
                    "uses": "actions/checkout@v4",
                    "action_with": {},
                    "run": "",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 5,
                    "continue_on_error": False
                },
                {
                    "name": "Setup Python",
                    "uses": "actions/setup-python@v4",
                    "action_with": {"python-version": "${{ matrix.python-version }}"},
                    "run": "",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 5,
                    "continue_on_error": False
                },
                {
                    "name": "Install dependencies",
                    "uses": "",
                    "action_with": {},
                    "run": "pip install -r requirements.txt",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 10,
                    "continue_on_error": False
                },
                {
                    "name": "Run tests",
                    "uses": "",
                    "action_with": {},
                    "run": "pytest --cov=lang_ide --cov-report=xml --junitxml=test-results.xml",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 15,
                    "continue_on_error": False
                },
                {
                    "name": "Upload coverage",
                    "uses": "codecov/codecov-action@v3",
                    "action_with": {"file": "./coverage.xml"},
                    "run": "",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 5,
                    "continue_on_error": False
                }
            ],
            environment="",
            outputs={},
            permissions={
                "contents": "read"
            },
            timeout_minutes=30,
            if_condition=""
        )
        
        # Build job
        jobs["build"] = GitHubJob(
            name="Build",
            runs_on=RunnerType.UBUNTU_LATEST,
            needs=["test"],
            strategy={},
            steps=[
                {
                    "name": "Checkout",
                    "uses": "actions/checkout@v4",
                    "action_with": {},
                    "run": "",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 5,
                    "continue_on_error": False
                },
                {
                    "name": "Setup Docker Buildx",
                    "uses": "docker/setup-buildx-action@v2",
                    "action_with": {},
                    "run": "",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 5,
                    "continue_on_error": False
                },
                {
                    "name": "Login to Container Registry",
                    "uses": "docker/login-action@v2",
                    "action_with": {
                        "registry": "ghcr.io",
                        "username": "${{ github.actor }}",
                        "password": "${{ secrets.GITHUB_TOKEN }}"
                    },
                    "run": "",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 5,
                    "continue_on_error": False
                },
                {
                    "name": "Build and push",
                    "uses": "",
                    "action_with": {},
                    "run": """
                        docker buildx build --platform linux/amd64,linux/arm64 -t ghcr.io/${{ github.repository }}:${{ github.sha }} .
                        docker push ghcr.io/${{ github.repository }}:${{ github.sha }}
                        docker tag ghcr.io/${{ github.repository }}:${{ github.sha }} ghcr.io/${{ github.repository }}:latest
                        docker push ghcr.io/${{ github.repository }}:latest
                    """,
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 20,
                    "continue_on_error": False
                }
            ],
            environment="",
            outputs={},
            permissions={
                "contents": "read",
                "packages": "write"
            },
            timeout_minutes=30,
            if_condition=""
        )
        
        return jobs
    
    def _create_cd_jobs(self, config: Dict[str, Any]) -> Dict[str, GitHubJob]:
        """Create CD jobs"""
        jobs = {}
        
        # Deploy to staging
        jobs["deploy-staging"] = GitHubJob(
            name="Deploy to Staging",
            runs_on=RunnerType.UBUNTU_LATEST,
            needs=["build"],
            strategy={},
            steps=[
                {
                    "name": "Checkout",
                    "uses": "actions/checkout@v4",
                    "action_with": {},
                    "run": "",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 5,
                    "continue_on_error": False
                },
                {
                    "name": "Setup kubectl",
                    "uses": "azure/setup-kubectl@v3",
                    "action_with": {"version": "v1.24.0"},
                    "run": "",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 5,
                    "continue_on_error": False
                },
                {
                    "name": "Deploy to staging",
                    "uses": "",
                    "action_with": {},
                    "run": """
                        kubectl config use-context $KUBE_CONTEXT_STAGING
                        kubectl set image deployment/lang-ide-app ghcr.io/${{ github.repository }}:${{ github.sha }} -n lang-ide-staging
                        kubectl rollout status deployment/lang-ide-app -n lang-ide-staging
                    """,
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 15,
                    "continue_on_error": False
                }
            ],
            environment="staging",
            outputs={},
            permissions={
                "contents": "read"
            },
            timeout_minutes=20,
            if_condition="github.ref == 'refs/heads/develop'"
        )
        
        # Deploy to production
        jobs["deploy-production"] = GitHubJob(
            name="Deploy to Production",
            runs_on=RunnerType.UBUNTU_LATEST,
            needs=["build"],
            strategy={},
            steps=[
                {
                    "name": "Checkout",
                    "uses": "actions/checkout@v4",
                    "action_with": {},
                    "run": "",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 5,
                    "continue_on_error": False
                },
                {
                    "name": "Setup kubectl",
                    "uses": "azure/setup-kubectl@v3",
                    "action_with": {"version": "v1.24.0"},
                    "run": "",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 5,
                    "continue_on_error": False
                },
                {
                    "name": "Deploy to production",
                    "uses": "",
                    "action_with": {},
                    "run": """
                        kubectl config use-context $KUBE_CONTEXT_PRODUCTION
                        kubectl set image deployment/lang-ide-app ghcr.io/${{ github.repository }}:${{ github.sha }} -n lang-ide-production
                        kubectl rollout status deployment/lang-ide-app -n lang-ide-production
                        kubectl rollout status deployment/lang-ide-app -n lang-ide-production -w
                    """,
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 15,
                    "continue_on_error": False
                }
            ],
            environment="production",
            outputs={},
            permissions={
                "contents": "read"
            },
            timeout_minutes=20,
            if_condition="startsWith(github.ref, 'refs/tags/')"
        )
        
        return jobs
    
    def _create_security_jobs(self, config: Dict[str, Any]) -> Dict[str, GitHubJob]:
        """Create security jobs"""
        jobs = {}
        
        # Security scan job
        jobs["security-scan"] = GitHubJob(
            name="Security Scan",
            runs_on=RunnerType.UBUNTU_LATEST,
            needs=[],
            strategy={},
            steps=[
                {
                    "name": "Checkout",
                    "uses": "actions/checkout@v4",
                    "action_with": {},
                    "run": "",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 5,
                    "continue_on_error": False
                },
                {
                    "name": "Run Trivy vulnerability scanner",
                    "uses": "aquasecurity/trivy-action@master",
                    "action_with": {
                        "scan-type": "fs",
                        "scan-ref": ".",
                        "format": "sarif",
                        "output": "trivy-results.sarif"
                    },
                    "run": "",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 15,
                    "continue_on_error": False
                },
                {
                    "name": "Upload Trivy scan results",
                    "uses": "github/codeql-action/upload-sarif@v2",
                    "action_with": {"sarif_file": "trivy-results.sarif"},
                    "run": "",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 5,
                    "continue_on_error": False
                }
            ],
            environment="",
            outputs={},
            permissions={
                "contents": "read",
                "security-events": "write"
            },
            timeout_minutes=20,
            if_condition=""
        )
        
        # Dependency check job
        jobs["dependency-check"] = GitHubJob(
            name="Dependency Check",
            runs_on=RunnerType.UBUNTU_LATEST,
            needs=[],
            strategy={},
            steps=[
                {
                    "name": "Checkout",
                    "uses": "actions/checkout@v4",
                    "action_with": {},
                    "run": "",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 5,
                    "continue_on_error": False
                },
                {
                    "name": "Run Dependabot",
                    "uses": "",
                    "action_with": {},
                    "run": "pip-audit --format=json --output=dependabot-report.json requirements.txt",
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 10,
                    "continue_on_error": False
                },
                {
                    "name": "Upload dependency report",
                    "uses": "",
                    "action_with": {},
                    "run": """
                        echo 'dependency-check-results<<EOF'
                        cat dependabot-report.json
                        EOF
                        echo 'dependency-check-results<<EOF'
                        echo 'EOF'
                    """,
                    "env": {},
                    "condition": "",
                    "timeout_minutes": 5,
                    "continue_on_error": False
                }
            ],
            environment="",
            outputs={},
            permissions={
                "contents": "read"
            },
            timeout_minutes=15,
            if_condition=""
        )
        
        return jobs
    
    def _workflow_to_dict(self, workflow: GitHubWorkflow) -> Dict[str, Any]:
        """Convert workflow to dictionary"""
        workflow_dict = {
            "name": workflow.name,
            "on": workflow.on,
            "env": workflow.env,
            "jobs": {}
        }
        
        if workflow.permissions:
            workflow_dict["permissions"] = workflow.permissions
        
        if workflow.concurrency:
            workflow_dict["concurrency"] = workflow.concurrency
        
        if workflow.defaults:
            workflow_dict["defaults"] = workflow.defaults
        
        # Convert jobs
        for job_name, job in workflow.jobs.items():
            job_dict = {
                "runs-on": job.runs_on.value if isinstance(job.runs_on, RunnerType) else job.runs_on,
                "steps": []
            }
            
            if job.needs:
                job_dict["needs"] = job.needs
            
            if job.strategy:
                job_dict["strategy"] = job.strategy
            
            if job.environment:
                job_dict["environment"] = job.environment
            
            if job.outputs:
                job_dict["outputs"] = job.outputs
            
            if job.permissions:
                job_dict["permissions"] = job.permissions
            
            if job.timeout_minutes:
                job_dict["timeout-minutes"] = job.timeout_minutes
            
            if job.if_condition:
                job_dict["if"] = job.if_condition
            
            # Convert steps
            for step in job.steps:
                step_dict = {}
                
                if step.name:
                    step_dict["name"] = step.name
                
                if step.uses:
                    step_dict["uses"] = step.uses
                
                if step.action_with:
                    step_dict["with"] = step.action_with
                
                if step.run:
                    step_dict["run"] = step.run
                
                if step.env:
                    step_dict["env"] = step.env
                
                if step.condition:
                    step_dict["if"] = step.condition
                
                if step.timeout_minutes:
                    step_dict["timeout-minutes"] = step.timeout_minutes
                
                if step.continue_on_error:
                    step_dict["continue-on-error"] = step.continue_on_error
                
                job_dict["steps"].append(step_dict)
            
            workflow_dict["jobs"][job_name] = job_dict
        
        return workflow_dict
    
    def _initialize_default_workflows(self):
        """Initialize default workflows"""
        # CI Workflow
        self.workflows["CI"] = GitHubWorkflow(
            name="CI Pipeline",
            on={},
            env={},
            jobs={},
            permissions={},
            concurrency={},
            defaults={}
        )
        
        # CD Workflow
        self.workflows["CD"] = GitHubWorkflow(
            name="CD Pipeline",
            on={},
            env={},
            jobs={},
            permissions={},
            concurrency={},
            defaults={}
        )
        
        # Security Workflow
        self.workflows["Security"] = GitHubWorkflow(
            name="Security Pipeline",
            on={},
            env={},
            jobs={},
            permissions={},
            concurrency={},
            defaults={}
        )
    
    def _initialize_default_jobs(self):
        """Initialize default jobs"""
        # Lint job
        self.jobs["lint"] = GitHubJob(
            name="lint",
            runs_on=RunnerType.UBUNTU_LATEST,
            needs=[],
            strategy={},
            steps=[],
            environment="",
            outputs={},
            permissions={},
            timeout_minutes=15,
            if_condition=""
        )
        
        # Test job
        self.jobs["test"] = GitHubJob(
            name="test",
            runs_on=RunnerType.UBUNTU_LATEST,
            needs=["lint"],
            strategy={},
            steps=[],
            environment="",
            outputs={},
            permissions={},
            timeout_minutes=30,
            if_condition=""
        )
    
    def _initialize_default_actions(self):
        """Initialize default actions"""
        # Checkout action
        self.actions["checkout"] = GitHubAction(
            name="Checkout",
            uses="actions/checkout@v4",
            action_with={},
            run="",
            env={},
            condition="",
            timeout_minutes=5,
            continue_on_error=False
        )
        
        # Setup Python action
        self.actions["setup-python"] = GitHubAction(
            name="Setup Python",
            uses="actions/setup-python@v4",
            action_with={"python-version": "3.11"},
            run="",
            env={},
            condition="",
            timeout_minutes=5,
            continue_on_error=False
        )
    
    def _initialize_default_environments(self):
        """Initialize default environments"""
        self.environments["development"] = {
            "name": "development",
            "url": "https://dev.lang-ide.github.io",
            "variables": {
                "ENVIRONMENT": "development",
                "DEBUG": "true"
            }
        }
        
        self.environments["staging"] = {
            "name": "staging",
            "url": "https://staging.lang-ide.github.io",
            "variables": {
                "ENVIRONMENT": "staging",
                "DEBUG": "false"
            }
        }
        
        self.environments["production"] = {
            "name": "production",
            "url": "https://lang-ide.github.io",
            "variables": {
                "ENVIRONMENT": "production",
                "DEBUG": "false"
            }
        }
    
    def save_configuration(self, filepath: str):
        """Save GitHub Actions configuration"""
        config_data = {
            "workflows": {name: self._workflow_to_dict(workflow) for name, workflow in self.workflows.items()},
            "jobs": {name: self._job_to_dict(job) for name, job in self.jobs.items()},
            "actions": {name: self._action_to_dict(action) for name, action in self.actions.items()},
            "environments": self.environments,
            "caches": self.caches,
            "artifacts": self.artifacts,
            "reports": self.reports,
            "saved_at": time.time()
        }
        
        with open(filepath, 'w') as f:
            json.dump(config_data, f, indent=2, default=str)
    
    def _job_to_dict(self, job: GitHubJob) -> Dict[str, Any]:
        """Convert job to dictionary"""
        return {
            "name": job.name,
            "runs-on": job.runs_on.value if isinstance(job.runs_on, RunnerType) else job.runs_on,
            "needs": job.needs,
            "strategy": job.strategy,
            "steps": [self._action_to_dict(step) for step in job.steps],
            "environment": job.environment,
            "outputs": job.outputs,
            "permissions": job.permissions,
            "timeout-minutes": job.timeout_minutes,
            "if": job.if_condition
        }
    
    def _action_to_dict(self, action: GitHubAction) -> Dict[str, Any]:
        """Convert action to dictionary"""
        return {
            "name": action.name,
            "uses": action.uses,
            "with": action.action_with,
            "run": action.run,
            "env": action.env,
            "condition": action.condition,
            "timeout-minutes": action.timeout_minutes,
            "continue-on-error": action.continue_on_error
        }

# Export main class
__all__ = ['GitHubActionsManager', 'GitHubWorkflow', 'GitHubJob', 'GitHubAction', 'TriggerType', 'RunnerType', 'JobStrategy', 'CacheType']
