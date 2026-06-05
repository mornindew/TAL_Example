#!/usr/bin/env python3
"""
Test Docker configuration and deployment files.
"""

import os
import re


def test_dockerfile_syntax():
    """Test that Dockerfile has proper syntax and structure."""
    print("🔍 Testing Dockerfile configuration...")
    
    dockerfile_path = "Dockerfile"
    assert os.path.exists(dockerfile_path), "Dockerfile not found"
    
    with open(dockerfile_path, 'r') as f:
        content = f.read()
    
    # Check for required Dockerfile instructions
    required_instructions = [
        "FROM python:3.11-slim",
        "WORKDIR /app",
        "COPY requirements.txt",
        "RUN pip install",
        "COPY src/",
        "EXPOSE 8080",
        "HEALTHCHECK",
        "CMD"
    ]
    
    for instruction in required_instructions:
        assert instruction in content, f"Missing instruction: {instruction}"
    
    # Check for security best practices
    assert "USER appuser" in content, "Should run as non-root user"
    assert "groupadd -r appuser" in content, "Should create non-root user"
    
    print("  ✓ Dockerfile syntax and structure validated")
    return True


def test_kubernetes_deployment_config():
    """Test Kubernetes deployment configuration."""
    print("🔍 Testing Kubernetes deployment configuration...")
    
    deployment_path = "k8s/deployment.yaml"
    assert os.path.exists(deployment_path), "Kubernetes deployment.yaml not found"
    
    with open(deployment_path, 'r') as f:
        content = f.read()
    
    # Check for required Kubernetes resources
    required_resources = [
        "kind: Deployment",
        "kind: Service", 
        "kind: ServiceAccount",
        "kind: NetworkPolicy"
    ]
    
    for resource in required_resources:
        assert resource in content, f"Missing Kubernetes resource: {resource}"
    
    # Check for security configurations
    assert "runAsNonRoot: true" in content, "Should run as non-root"
    assert "allowPrivilegeEscalation: false" in content, "Should not allow privilege escalation"
    assert "livenessProbe" in content, "Should have liveness probe"
    assert "readinessProbe" in content, "Should have readiness probe"
    
    print("  ✓ Kubernetes deployment configuration validated")
    return True


def test_logging_configuration():
    """Test logging configuration files."""
    print("🔍 Testing logging configuration...")
    
    logging_config_path = "k8s/logging-config.yaml"
    assert os.path.exists(logging_config_path), "Logging configuration not found"
    
    with open(logging_config_path, 'r') as f:
        content = f.read()
    
    # Check for retention policies
    assert "retention_days" in content, "Should have retention policies"
    assert "2555" in content, "Should have 7-year retention (2555 days)"
    assert "365" in content, "Should have 1-year retention (365 days)"
    
    # Check for log sinks
    assert "transaction_sink" in content, "Should have transaction log sink"
    assert "security_sink" in content, "Should have security log sink"
    assert "session_sink" in content, "Should have session log sink"
    
    print("  ✓ Logging configuration validated")
    return True


def main():
    """Run all Docker and deployment configuration tests."""
    print("🚀 Testing Docker and Deployment Configuration")
    print("=" * 50)
    
    tests = [
        test_dockerfile_syntax,
        test_kubernetes_deployment_config,
        test_logging_configuration
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"  ❌ {test.__name__} failed: {e}")
            failed += 1
    
    print("=" * 50)
    print(f"Configuration tests: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("🎉 All configuration tests passed!")
        return 0
    else:
        print("❌ Some configuration tests failed")
        return 1


if __name__ == "__main__":
    exit(main())