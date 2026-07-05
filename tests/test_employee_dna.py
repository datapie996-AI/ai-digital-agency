from nexus.employees.models.employee import Employee
from nexus.employees.models.manifest import EmployeeManifest
from nexus.employees.models.profile import EmployeeProfile
from nexus.employees.models.runtime import EmployeeRuntime


def test_employee_base_contract_exists() -> None:
    manifest = EmployeeManifest(
        employee_id="base-employee",
        name="Base Employee",
        department="operations",
        role="foundation",
        version="0.1.0",
        manager="company-brain",
        description="Foundation employee definition for Nexus.",
    )

    class ConcreteEmployee(Employee):
        def initialize(self) -> None:
            return None

        def activate(self) -> None:
            return None

        def deactivate(self) -> None:
            return None

        def execute(self, payload=None) -> dict[str, object]:
            return {"status": "ok"}

        def shutdown(self) -> None:
            return None

    employee = ConcreteEmployee(manifest)

    assert isinstance(employee.profile, EmployeeProfile)
    assert isinstance(employee.runtime, EmployeeRuntime)
    assert employee.profile.employee_id == "base-employee"
    assert employee.profile.department == "operations"
    assert employee.profile.role == "foundation"
