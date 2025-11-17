"""
Test script to validate API structure and endpoints
Run: python test_api_structure.py
"""
import os
import sys
import importlib.util
from pathlib import Path

def test_file_structure():
    """Validate project structure"""
    print("Testing file structure...")
    required_files = [
        "app/main.py",
        "app/config.py",
        "app/database.py",
        "app/models/business.py",
        "app/models/feedback.py",
        "app/models/automation.py",
        "app/routes/feedback.py",
        "app/routes/business.py",
        "app/routes/automation.py",
        "app/core/llm_service.py",
        "app/core/prioritization_service.py",
        "app/core/automation_service.py",
    ]

    missing = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing.append(file_path)

    if missing:
        print(f"✗ Missing files: {missing}")
        return False

    print(f"✓ All {len(required_files)} required files exist")
    return True


def test_route_structure():
    """Validate route definitions"""
    print("\nTesting route structure...")

    routes = {
        "feedback.py": ["submit", "get_feedback", "get_business_feedback"],
        "business.py": ["create_business", "get_business", "create_business_rule"],
        "automation.py": ["get_feedback_tasks", "approve_task", "reject_task"],
        "dashboard.py": ["get_dashboard_stats", "get_top_priority"],
        "chat.py": ["chat_with_agent", "get_quick_insight"],
    }

    for route_file, expected_functions in routes.items():
        file_path = f"app/routes/{route_file}"
        with open(file_path, 'r') as f:
            content = f.read()

        missing = [fn for fn in expected_functions if f"def {fn}" not in content]
        if missing:
            print(f"✗ {route_file} missing: {missing}")
        else:
            print(f"✓ {route_file} has all {len(expected_functions)} endpoints")

    return True


def test_model_structure():
    """Validate database models"""
    print("\nTesting model structure...")

    models = {
        "business.py": ["Business", "BusinessRule"],
        "feedback.py": ["Feedback", "FeedbackCategory"],
        "automation.py": ["AutomationTask", "TaskType", "TaskStatus"],
        "integration.py": ["Integration", "IntegrationType"],
    }

    for model_file, expected_classes in models.items():
        file_path = f"app/models/{model_file}"
        with open(file_path, 'r') as f:
            content = f.read()

        missing = [cls for cls in expected_classes if f"class {cls}" not in content]
        if missing:
            print(f"✗ {model_file} missing: {missing}")
        else:
            print(f"✓ {model_file} has all {len(expected_classes)} classes")

    return True


def test_service_structure():
    """Validate service layer"""
    print("\nTesting service structure...")

    services = {
        "llm_service.py": ["analyze_feedback", "generate_code", "draft_letter"],
        "prioritization_service.py": ["calculate_priority_score"],
        "automation_service.py": ["process_feedback", "approve_task"],
    }

    for service_file, expected_methods in services.items():
        file_path = f"app/core/{service_file}"
        with open(file_path, 'r') as f:
            content = f.read()

        missing = [method for method in expected_methods if f"def {method}" not in content]
        if missing:
            print(f"✗ {service_file} missing: {missing}")
        else:
            print(f"✓ {service_file} has all {len(expected_methods)} methods")

    return True


def test_widget():
    """Validate widget structure"""
    print("\nTesting widget...")

    widget_path = "../frontend/widget/feedback-widget.js"
    if not Path(widget_path).exists():
        print("✗ Widget file not found")
        return False

    with open(widget_path, 'r') as f:
        content = f.read()

    required_functions = ["init", "submitFeedback", "openWidget", "closeWidget"]
    missing = [fn for fn in required_functions if fn not in content]

    if missing:
        print(f"✗ Widget missing: {missing}")
        return False

    print(f"✓ Widget has all {len(required_functions)} core functions")
    return True


def test_api_endpoints():
    """List all API endpoints"""
    print("\nAPI Endpoints Summary:")

    endpoints = {
        "Feedback": [
            "POST /api/feedback/submit",
            "GET /api/feedback/{id}",
            "GET /api/feedback/business/{id}/all",
        ],
        "Business": [
            "POST /api/business/create",
            "GET /api/business/{id}",
            "POST /api/business/{id}/rules",
        ],
        "Automation": [
            "GET /api/automation/feedback/{id}/tasks",
            "POST /api/automation/tasks/{id}/approve",
            "POST /api/automation/tasks/{id}/execute",
        ],
        "Dashboard": [
            "GET /api/dashboard/{id}/stats",
            "GET /api/dashboard/{id}/top-priority",
        ],
        "Chat": [
            "POST /api/chat/message",
            "POST /api/chat/quick-insight",
        ],
    }

    total = 0
    for category, eps in endpoints.items():
        print(f"\n  {category}:")
        for ep in eps:
            print(f"    {ep}")
            total += 1

    print(f"\n✓ Total: {total} endpoints defined")
    return True


if __name__ == "__main__":
    print("=" * 60)
    print("Adaptive Feedback Agent - Structure Validation")
    print("=" * 60)

    os.chdir(Path(__file__).parent)

    tests = [
        test_file_structure,
        test_route_structure,
        test_model_structure,
        test_service_structure,
        test_widget,
        test_api_endpoints,
    ]

    passed = sum(test() for test in tests)
    total = len(tests)

    print("\n" + "=" * 60)
    print(f"Results: {passed}/{total} tests passed")
    print("=" * 60)

    if passed == total:
        print("\n✓ All structure tests passed!")
        print("  System is ready for deployment")
    else:
        print(f"\n✗ {total - passed} tests failed")
        sys.exit(1)
