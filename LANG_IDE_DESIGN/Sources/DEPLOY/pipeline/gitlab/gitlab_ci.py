"""
DEPLOY/pipeline/gitlab/gitlab_ci.py
GitLab CI/CD pipeline for LANG_DESIGN_IDE
Primary source: COOKIE_DOG_Technical_Specifications.txt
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
    """GitLab CI/CD trigger types"""
    PUSH = "push"
    MERGE_REQUEST = "merge_request"
    SCHEDULE = "schedule"
    WEBHOOK = "webhook"
    MANUAL = "manual"
    PIPELINE = "pipeline"

class RunnerType(Enum):
    """GitLab Runner types"""
    DOCKER = "docker"
    KUBERNETES = "kubernetes"
    SHELL = "shell"
    SSH = "ssh"
    VIRTUAL_MACHINE = "virtualbox"
    PARALLEL = "parallel"

class JobStage(Enum):
    """GitLab CI/CD job stages"""
    BUILD = "build"
    TEST = "test"
    DEPLOY = "deploy"
    SECURITY = "security"
    ANALYZE = "analyze"
    CLEANUP = "cleanup"

class CacheType(Enum):
    """GitLab CI/CD cache types"""
    NODE_MODULES = "node_modules"
    PYTHON_PACKAGES = "python_packages"
    DOCKER_LAYERS = "docker_layers"
    BUILD_CACHE = "build_cache"
    DEPENDENCIES = "dependencies"

@dataclass
class GitLabJob:
    """GitLab CI/CD job definition"""
    name: str
    stage: JobStage
    script: List[str]
    image: str
    services: List[str]
    variables: Dict[str, str]
    cache: List[Dict[str, Any]]
    artifacts: Dict[str, Any]
    dependencies: List[str]
    tags: List[str]
    rules: List[Dict[str, Any]]
    timeout: str
    retry: int
    allow_failure: bool
    when: str
    environment: str
    resource_group: str

@dataclass
class GitLabPipeline:
    """GitLab CI/CD pipeline definition"""
    name: str
    stages: List[JobStage]
    variables: Dict[str, str]
    cache: List[Dict[str, Any]]
    services: List[str]
    include: List[Dict[str, Any]]
    only: List[str]
    except: List[str]
    workflow: Dict[str, Any]

class GitLabCIManager:
    """GitLab CI/CD pipeline management"""
    
    def __init__(self):
        self.pipelines: Dict[str, GitLabPipeline] = {}
        self.jobs: Dict[str, GitLabJob] = {}
        self.environments: Dict[str, Any] = {}
        self.caches: Dict[str, Any] = {}
        self.artifacts: Dict[str, Any] = {}
        self.variables: Dict[str, str] = {}
        self.runners: Dict[str, Any] = {}
        
        # Initialize default configurations
        self._initialize_default_pipelines()
        self._initialize_default_jobs()
        self._initialize_default_environments()
        self._initialize_default_caches()
    
    def create_ci_pipeline(self, config: Dict[str, Any]) -> GitLabPipeline:
        """Create CI pipeline"""
        pipeline = GitLabPipeline(
            name=config.get("name", "CI Pipeline"),
            stages=[JobStage.BUILD, JobStage.TEST, JobStage.ANALYZE],
            variables=config.get("variables", {}),
            cache=self._create_cache_configs(config.get("cache", {})),
            services=config.get("services", ["docker:dind", "postgres:13", "redis:7"]),
            include=[],
            only=["branches"],
            except=[],
            workflow={
                "rules": [
                    {"if": "$CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH"},
                    {"if": "$CI_PIPELINE_SOURCE == 'merge_request_event'"}
                ]
            }
        )
        
        self.pipelines[pipeline.name] = pipeline
        return pipeline
    
    def create_cd_pipeline(self, config: Dict[str, Any]) -> GitLabPipeline:
        """Create CD pipeline"""
        pipeline = GitLabPipeline(
            name=config.get("name", "CD Pipeline"),
            stages=[JobStage.DEPLOY],
            variables=config.get("variables", {}),
            cache=self._create_cache_configs(config.get("cache", {})),
            services=config.get("services", ["docker:dind"]),
            include=[],
            only=["tags"],
            except=[],
            workflow={
                "rules": [
                    {"if": "$CI_COMMIT_TAG =~ /^v\\d+\\.\\d+\\.\\d+$/"}
                ]
            }
        )
        
        self.pipelines[pipeline.name] = pipeline
        return pipeline
    
    def create_security_pipeline(self, config: Dict[str, Any]) -> GitLabPipeline:
        """Create security scanning pipeline"""
        pipeline = GitLabPipeline(
            name=config.get("name", "Security Pipeline"),
            stages=[JobStage.SECURITY, JobStage.ANALYZE],
            variables=config.get("variables", {}),
            cache=self._create_cache_configs(config.get("cache", {})),
            services=config.get("services", ["docker:dind"]),
            include=[],
            only=["branches"],
            except=[],
            workflow={
                "rules": [
                    {"if": "$CI_PIPELINE_SOURCE == 'schedule'"}
                ]
            }
        )
        
        self.pipelines[pipeline.name] = pipeline
        return pipeline
    
    def generate_gitlab_ci_file(self, pipeline: GitLabPipeline, 
                              output_path: str = ".gitlab-ci.yml") -> Dict[str, Any]:
        """Generate GitLab CI/CD configuration file"""
        pipeline_dict = self._pipeline_to_dict(pipeline)
        
        # Save GitLab CI file
        with open(output_path, 'w') as f:
            yaml.dump(pipeline_dict, f, default_flow_style=False, indent=2)
        
        return {
            "pipeline_name": pipeline.name,
            "filename": output_path,
            "stages_count": len(pipeline.stages),
            "variables_count": len(pipeline.variables),
            "jobs_count": len(self._get_pipeline_jobs(pipeline)),
            "generated_at": time.time()
        }
    
    def validate_pipeline(self, pipeline: GitLabPipeline) -> Dict[str, Any]:
        """Validate GitLab CI/CD pipeline"""
        try:
            pipeline_dict = self._pipeline_to_dict(pipeline)
            
            # Validate YAML syntax
            yaml.safe_load(yaml.dump(pipeline_dict))
            
            # Validate required fields
            if not pipeline.name:
                return {"error": "Pipeline name is required"}
            
            if not pipeline.stages:
                return {"error": "Pipeline stages are required"}
            
            # Validate stages
            stage_values = [stage.value for stage in pipeline.stages]
            if len(stage_values) != len(set(stage_values)):
                return {"error": "Duplicate stages found"}
            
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
        """Run pipeline locally using GitLab Runner"""
        try:
            if pipeline_name not in self.pipelines:
                return {
                    "error": f"Pipeline {pipeline_name} not found",
                    "pipeline_name": pipeline_name
                }
            
            # Create local GitLab Runner config
            runner_config = {
                "concurrent": 1,
                "check_interval": 0,
                "max_builds": 0,
                "session_server": {
                    "listen_address": "127.0.0.1:8093",
                    "advertise_address": "127.0.0.1:8093",
                    "session_timeout": 1800
                },
                "runners": [
                    {
                        "name": "local-docker",
                        "url": "https://gitlab.com/",
                        "token": "glpat-xxxxxxxxxxxxxxxxxxxx",
                        "executor": "docker",
                        "docker": {
                            "image": "python:3.11",
                            "volumes": ["/var/run/docker.sock:/var/run/docker.sock"],
                            "privileged": True
                        }
                    }
                ]
            }
            
            # Save runner config
            with open("gitlab-runner-config.toml", "w") as f:
                import toml
                toml.dump(runner_config, f)
            
            # Start GitLab Runner
            cmd = ["gitlab-runner", "run", "--config", "gitlab-runner-config.toml"]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300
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
    
    def create_job(self, job_config: Dict[str, Any]) -> GitLabJob:
        """Create GitLab CI/CD job"""
        return GitLabJob(
            name=job_config["name"],
            stage=JobStage(job_config.get("stage", "build")),
            script=job_config.get("script", []),
            image=job_config.get("image", "python:3.11"),
            services=job_config.get("services", []),
            variables=job_config.get("variables", {}),
            cache=job_config.get("cache", []),
            artifacts=job_config.get("artifacts", {}),
            dependencies=job_config.get("dependencies", []),
            tags=job_config.get("tags", []),
            rules=job_config.get("rules", []),
            timeout=job_config.get("timeout", "1h"),
            retry=job_config.get("retry", 0),
            allow_failure=job_config.get("allow_failure", False),
            when=job_config.get("when", "on_success"),
            environment=job_config.get("environment", ""),
            resource_group=job_config.get("resource_group", "")
        )
    
    def _create_cache_configs(self, cache_config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create cache configurations"""
        caches = []
        
        # Python packages cache
        if cache_config.get("python_packages", True):
            caches.append({
                "key": {
                    "files": ["requirements.txt"]
                },
                "paths": [".cache/pip"],
                "policy": "pull-push"
            })
        
        # Node modules cache
        if cache_config.get("node_modules", False):
            caches.append({
                "key": {
                    "files": ["package-lock.json"]
                },
                "paths": [".npm"],
                "policy": "pull-push"
            })
        
        # Docker layers cache
        if cache_config.get("docker_layers", True):
            caches.append({
                "key": {
                    "files": ["Dockerfile"]
                },
                "paths": [".cache/docker"],
                "policy": "pull-push"
            })
        
        # Build cache
        if cache_config.get("build_cache", True):
            caches.append({
                "key": "$CI_COMMIT_REF_SLUG",
                "paths": [".cache/build"],
                "policy": "pull-push"
            })
        
        return caches
    
    def _get_pipeline_jobs(self, pipeline: GitLabPipeline) -> Dict[str, GitLabJob]:
        """Get jobs for pipeline"""
        jobs = {}
        
        # Add CI jobs
        if pipeline.name == "CI Pipeline":
            jobs.update(self._create_ci_jobs())
        
        # Add CD jobs
        elif pipeline.name == "CD Pipeline":
            jobs.update(self._create_cd_jobs())
        
        # Add Security jobs
        elif pipeline.name == "Security Pipeline":
            jobs.update(self._create_security_jobs())
        
        return jobs
    
    def _create_ci_jobs(self) -> Dict[str, GitLabJob]:
        """Create CI jobs"""
        jobs = {}
        
        # Lint job
        jobs["lint"] = GitLabJob(
            name="lint",
            stage=JobStage.TEST,
            script=[
                "pip install -r requirements.txt",
                "flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics",
                "black --check --diff .",
                "isort --check-only ."
            ],
            image="python:3.11",
            services=[],
            variables={},
            cache=[{
                "key": {"files": ["requirements.txt"]},
                "paths": [".cache/pip"],
                "policy": "pull-push"
            }],
            artifacts={
                "reports": {
                    "junit": "lint-report.xml"
                },
                "paths": ["lint-report.xml"]
            },
            dependencies=[],
            tags=["docker"],
            rules=[],
            timeout="10m",
            retry=1,
            allow_failure=False,
            when="on_success",
            environment="",
            resource_group=""
        )
        
        # Test job
        jobs["test"] = GitLabJob(
            name="test",
            stage=JobStage.TEST,
            script=[
                "pip install -r requirements.txt",
                "pytest --cov=lang_ide --cov-report=xml --cov-report=html --junitxml=test-results.xml"
            ],
            image="python:3.11",
            services=["postgres:13", "redis:7"],
            variables={
                "POSTGRES_DB": "lang_ide_test",
                "POSTGRES_USER": "postgres",
                "POSTGRES_PASSWORD": "test_password",
                "REDIS_URL": "redis://redis:6379/0"
            },
            cache=[{
                "key": {"files": ["requirements.txt"]},
                "paths": [".cache/pip"],
                "policy": "pull-push"
            }],
            artifacts={
                "reports": {
                    "junit": "test-results.xml",
                    "coverage": {
                        "coverage_report": {
                            "coverage_format": "cobertura",
                            "path": "coverage.xml"
                        }
                    }
                },
                "paths": ["htmlcov/", "coverage.xml"]
            },
            dependencies=["lint"],
            tags=["docker"],
            rules=[],
            timeout="15m",
            retry=2,
            allow_failure=False,
            when="on_success",
            environment="",
            resource_group=""
        )
        
        # Build job
        jobs["build"] = GitLabJob(
            name="build",
            stage=JobStage.BUILD,
            script=[
                "docker build -t $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA .",
                "docker push $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA",
                "docker tag $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA $CI_REGISTRY_IMAGE:latest",
                "docker push $CI_REGISTRY_IMAGE:latest"
            ],
            image="docker:20.10.16",
            services=["docker:dind"],
            variables={},
            cache=[{
                "key": {"files": ["Dockerfile"]},
                "paths": [".cache/docker"],
                "policy": "pull-push"
            }],
            artifacts={
                "paths": ["build/"]
            },
            dependencies=["test"],
            tags=["docker"],
            rules=[],
            timeout="20m",
            retry=1,
            allow_failure=False,
            when="on_success",
            environment="",
            resource_group=""
        )
        
        return jobs
    
    def _create_cd_jobs(self) -> Dict[str, GitLabJob]:
        """Create CD jobs"""
        jobs = {}
        
        # Deploy to staging
        jobs["deploy-staging"] = GitLabJob(
            name="deploy-staging",
            stage=JobStage.DEPLOY,
            script=[
                "apk add --no-cache curl",
                "curl -LO https://storage.googleapis.com/kubernetes-release/release/v1.24.2/bin/linux/amd64/kubectl",
                "chmod +x ./kubectl",
                "mv ./kubectl /usr/local/bin/kubectl",
                "kubectl config use-context $KUBE_CONTEXT_STAGING",
                "kubectl set image deployment/lang-ide-app $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA -n lang-ide-staging",
                "kubectl rollout status deployment/lang-ide-app -n lang-ide-staging"
            ],
            image="alpine:3.17",
            services=[],
            variables={},
            cache=[],
            artifacts={},
            dependencies=["build"],
            tags=["kubernetes"],
            rules=[
                {"if": "$CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH"}
            ],
            timeout="10m",
            retry=1,
            allow_failure=False,
            when="manual",
            environment="staging",
            resource_group="deploy-group"
        )
        
        # Deploy to production
        jobs["deploy-production"] = GitLabJob(
            name="deploy-production",
            stage=JobStage.DEPLOY,
            script=[
                "apk add --no-cache curl",
                "curl -LO https://storage.googleapis.com/kubernetes-release/release/v1.24.2/bin/linux/amd64/kubectl",
                "chmod +x ./kubectl",
                "mv ./kubectl /usr/local/bin/kubectl",
                "kubectl config use-context $KUBE_CONTEXT_PRODUCTION",
                "kubectl set image deployment/lang-ide-app $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA -n lang-ide-production",
                "kubectl rollout status deployment/lang-ide-app -n lang-ide-production"
            ],
            image="alpine:3.17",
            services=[],
            variables={},
            cache=[],
            artifacts={},
            dependencies=["build"],
            tags=["kubernetes"],
            rules=[
                {"if": "$CI_COMMIT_TAG =~ /^v\\d+\\.\\d+\\.\\d+$/"}
            ],
            timeout="10m",
            retry=1,
            allow_failure=False,
            when="manual",
            environment="production",
            resource_group="deploy-group"
        )
        
        return jobs
    
    def _create_security_jobs(self) -> Dict[str, GitLabJob]:
        """Create security jobs"""
        jobs = {}
        
        # Security scan job
        jobs["security-scan"] = GitLabJob(
            name="security-scan",
            stage=JobStage.SECURITY,
            script=[
                "apk add --no-cache curl",
                "curl -sSL https://github.com/aquasecurity/trivy/releases/download/v0.35.0/trivy_linux_amd64.tar.gz | tar -xzvC /usr/local/bin/",
                "mv /usr/local/bin/trivy /usr/local/bin/",
                "chmod +x /usr/local/bin/trivy",
                "trivy image --format json --output trivy-report.json $CI_REGISTRY_IMAGE:latest",
                "trivy fs --format json --output trivy-fs-report.json ."
            ],
            image="alpine:3.17",
            services=["docker:dind"],
            variables={},
            cache=[],
            artifacts={
                "reports": {
                    "container_scanning": "trivy-report.json",
                    "sast": "trivy-fs-report.json"
                }
            },
            dependencies=[],
            tags=["security"],
            rules=[],
            timeout="15m",
            retry=1,
            allow_failure=False,
            when="on_success",
            environment="",
            resource_group=""
        )
        
        # Dependency check job
        jobs["dependency-check"] = GitLabJob(
            name="dependency-check",
            stage=JobStage.ANALYZE,
            script=[
                "pip install safety",
                "safety check --json --output safety-report.json requirements.txt"
            ],
            image="python:3.11",
            services=[],
            variables={},
            cache=[{
                "key": {"files": ["requirements.txt"]},
                "paths": [".cache/pip"],
                "policy": "pull-push"
            }],
            artifacts={
                "reports": {
                    "dependency_scanning": "safety-report.json"
                }
            },
            dependencies=[],
            tags=["security"],
            rules=[],
            timeout="10m",
            retry=1,
            allow_failure=False,
            when="on_success",
            environment="",
            resource_group=""
        )
        
        return jobs
    
    def _pipeline_to_dict(self, pipeline: GitLabPipeline) -> Dict[str, Any]:
        """Convert pipeline to dictionary"""
        pipeline_dict = {
            "stages": [stage.value for stage in pipeline.stages],
            "variables": pipeline.variables,
            "cache": pipeline.cache,
            "services": pipeline.services
        }
        
        if pipeline.workflow:
            pipeline_dict["workflow"] = pipeline.workflow
        
        if pipeline.only:
            pipeline_dict["only"] = pipeline.only
        
        if pipeline.except:
            pipeline_dict["except"] = pipeline.except
        
        # Add jobs
        jobs = self._get_pipeline_jobs(pipeline)
        for job_name, job in jobs.items():
            job_dict = {
                "stage": job.stage.value,
                "script": job.script,
                "image": job.image,
                "services": job.services,
                "variables": job.variables,
                "cache": job.cache,
                "artifacts": job.artifacts,
                "dependencies": job.dependencies,
                "tags": job.tags,
                "rules": job.rules,
                "timeout": job.timeout,
                "retry": job.retry,
                "allow_failure": job.allow_failure,
                "when": job.when
            }
            
            if job.environment:
                job_dict["environment"] = job.environment
            
            if job.resource_group:
                job_dict["resource_group"] = job.resource_group
            
            pipeline_dict[job_name] = job_dict
        
        return pipeline_dict
    
    def _initialize_default_pipelines(self):
        """Initialize default pipelines"""
        # CI Pipeline
        self.pipelines["CI"] = GitLabPipeline(
            name="CI Pipeline",
            stages=[JobStage.BUILD, JobStage.TEST, JobStage.ANALYZE],
            variables={},
            cache=[],
            services=["docker:dind"],
            include=[],
            only=["branches"],
            except=[],
            workflow={}
        )
        
        # CD Pipeline
        self.pipelines["CD"] = GitLabPipeline(
            name="CD Pipeline",
            stages=[JobStage.DEPLOY],
            variables={},
            cache=[],
            services=["docker:dind"],
            include=[],
            only=["tags"],
            except=[],
            workflow={}
        )
        
        # Security Pipeline
        self.pipelines["Security"] = GitLabPipeline(
            name="Security Pipeline",
            stages=[JobStage.SECURITY, JobStage.ANALYZE],
            variables={},
            cache=[],
            services=["docker:dind"],
            include=[],
            only=["branches"],
            except=[],
            workflow={}
        )
    
    def _initialize_default_jobs(self):
        """Initialize default jobs"""
        # Lint job
        self.jobs["lint"] = GitLabJob(
            name="lint",
            stage=JobStage.TEST,
            script=["flake8 .", "black --check ."],
            image="python:3.11",
            services=[],
            variables={},
            cache=[],
            artifacts={},
            dependencies=[],
            tags=[],
            rules=[],
            timeout="10m",
            retry=1,
            allow_failure=False,
            when="on_success",
            environment="",
            resource_group=""
        )
        
        # Test job
        self.jobs["test"] = GitLabJob(
            name="test",
            stage=JobStage.TEST,
            script=["pytest"],
            image="python:3.11",
            services=[],
            variables={},
            cache=[],
            artifacts={},
            dependencies=[],
            tags=[],
            rules=[],
            timeout="15m",
            retry=2,
            allow_failure=False,
            when="on_success",
            environment="",
            resource_group=""
        )
    
    def _initialize_default_environments(self):
        """Initialize default environments"""
        self.environments["development"] = {
            "name": "development",
            "url": "https://dev.lang-ide.gitlab.io",
            "variables": {
                "ENVIRONMENT": "development",
                "DEBUG": "true"
            }
        }
        
        self.environments["staging"] = {
            "name": "staging",
            "url": "https://staging.lang-ide.gitlab.io",
            "variables": {
                "ENVIRONMENT": "staging",
                "DEBUG": "false"
            }
        }
        
        self.environments["production"] = {
            "name": "production",
            "url": "https://lang-ide.gitlab.io",
            "variables": {
                "ENVIRONMENT": "production",
                "DEBUG": "false"
            }
        }
    
    def _initialize_default_caches(self):
        """Initialize default caches"""
        self.caches["python_packages"] = {
            "key": {"files": ["requirements.txt"]},
            "paths": [".cache/pip"],
            "policy": "pull-push"
        }
        
        self.caches["docker_layers"] = {
            "key": {"files": ["Dockerfile"]},
            "paths": [".cache/docker"],
            "policy": "pull-push"
        }
    
    def save_configuration(self, filepath: str):
        """Save GitLab CI/CD configuration"""
        config_data = {
            "pipelines": {name: self._pipeline_to_dict(pipeline) for name, pipeline in self.pipelines.items()},
            "jobs": {name: self._job_to_dict(job) for name, job in self.jobs.items()},
            "environments": self.environments,
            "caches": self.caches,
            "variables": self.variables,
            "artifacts": self.artifacts,
            "saved_at": time.time()
        }
        
        with open(filepath, 'w') as f:
            json.dump(config_data, f, indent=2, default=str)
    
    def _job_to_dict(self, job: GitLabJob) -> Dict[str, Any]:
        """Convert job to dictionary"""
        return {
            "name": job.name,
            "stage": job.stage.value,
            "script": job.script,
            "image": job.image,
            "services": job.services,
            "variables": job.variables,
            "cache": job.cache,
            "artifacts": job.artifacts,
            "dependencies": job.dependencies,
            "tags": job.tags,
            "rules": job.rules,
            "timeout": job.timeout,
            "retry": job.retry,
            "allow_failure": job.allow_failure,
            "when": job.when,
            "environment": job.environment,
            "resource_group": job.resource_group
        }

# Export main class
__all__ = ['GitLabCIManager', 'GitLabPipeline', 'GitLabJob', 'TriggerType', 'RunnerType', 'JobStage', 'CacheType']
