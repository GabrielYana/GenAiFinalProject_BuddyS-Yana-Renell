"""Register WorkWise PH tools with input validation."""

from dataclasses import dataclass
from typing import Callable
from pydantic import BaseModel

from tools.project_tools import (
    KnowledgeInput, PayEstimateInput, ChecklistInput, ResourceInput,
    search_knowledge, estimate_gross_pay, create_job_checklist,
    find_employment_resources,
)


@dataclass(frozen=True)
class Tool:
    description: str
    inputs: type[BaseModel]
    run: Callable

    def declaration(self, name):
        return {
            "name": name,
            "description": self.description,
            "parameters": self.inputs.model_json_schema(),
        }


TOOLS: dict[str, Tool] = {
    "search_knowledge": Tool(
        "Retrieve relevant sourced passages from the WorkWise PH knowledge base about SDG 8, decent work, job searching, PESO, PhilJobNet, TESDA, or basic worker information.",
        KnowledgeInput, search_knowledge,
    ),
    "estimate_gross_pay": Tool(
        "Estimate gross earnings using a user-provided hourly rate in PHP, paid hours per week, and number of weeks. This is arithmetic only, not official payroll or take-home pay.",
        PayEstimateInput, estimate_gross_pay,
    ),
    "create_job_checklist": Tool(
        "Create a practical job application, interview, or onboarding checklist for a role and experience level.",
        ChecklistInput, create_job_checklist,
    ),
    "find_employment_resources": Tool(
        "Find curated official Philippine public employment, career support, skills training, worker information, or youth employment resources.",
        ResourceInput, find_employment_resources,
    ),
}
