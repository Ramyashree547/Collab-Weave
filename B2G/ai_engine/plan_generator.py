"""
AI Collaboration Plan Generator.

Generates structured collaboration plans using LLM or template-based approach.
Provides fallback to template-based generation when LLM is unavailable.

Requirements: 3.1, 3.2, 3.3, 3.6
"""

import json
from typing import Dict, Any, Optional


class PlanGenerator:
    """
    Generates structured collaboration plans for community problems.
    
    Can operate in two modes:
    1. LLM mode: Uses OpenAI-compatible API for intelligent plan generation
    2. Mock mode: Uses template-based keyword matching for fallback
    """
    
    def __init__(self, use_mock: bool = False):
        """
        Initialize the plan generator.
        
        Args:
            use_mock: If True, use template-based generation instead of LLM
        """
        self.use_mock = use_mock
    
    def generate_plan(self, problem_text: str) -> Dict[str, Any]:
        """
        Generate a structured collaboration plan for a problem.
        
        Args:
            problem_text: The problem description (translated to English)
            
        Returns:
            Dictionary containing structured plan with all required fields:
            - problem_type: str
            - urgency: str
            - affected_stakeholders: list
            - required_actions: list
            - dependencies: list
            - action_phases: list of dicts with phase, description, suggested_actors
            - suggested_roles: dict with volunteers, ngo, csr lists
            - coordination_sequence: list
            - checkpoints: list
            
        Requirements: 3.1, 3.2, 3.3
        """
        if self.use_mock or not problem_text or not problem_text.strip():
            return self._generate_mock_plan(problem_text or "")
        
        try:
            # In production, this would call an LLM API
            # For now, fall back to template-based generation
            return self._generate_mock_plan(problem_text)
        except Exception:
            # If LLM fails, fall back to template
            return self._generate_mock_plan(problem_text)
    
    def _generate_mock_plan(self, problem_text: str) -> Dict[str, Any]:
        """
        Generate a template-based collaboration plan using keyword matching.
        
        Args:
            problem_text: The problem description
            
        Returns:
            Dictionary containing structured plan with all required fields
            
        Requirements: 3.6
        """
        # Normalize text for keyword matching
        text_lower = problem_text.lower() if problem_text else ""
        
        # Determine problem type based on keywords
        problem_type = "General"
        if any(word in text_lower for word in ["water", "drainage", "road", "bridge", "infrastructure", "building"]):
            problem_type = "Infrastructure"
        elif any(word in text_lower for word in ["health", "medical", "hospital", "clinic", "disease", "sanitation"]):
            problem_type = "Health"
        elif any(word in text_lower for word in ["school", "education", "teacher", "student", "learning"]):
            problem_type = "Education"
        elif any(word in text_lower for word in ["food", "hunger", "nutrition", "meal"]):
            problem_type = "Food Security"
        elif any(word in text_lower for word in ["environment", "pollution", "waste", "clean", "green"]):
            problem_type = "Environment"
        
        # Determine urgency based on keywords
        urgency = "Medium"
        if any(word in text_lower for word in ["urgent", "emergency", "critical", "immediate", "crisis"]):
            urgency = "Critical"
        elif any(word in text_lower for word in ["soon", "quickly", "important", "serious"]):
            urgency = "High"
        elif any(word in text_lower for word in ["minor", "small", "eventually"]):
            urgency = "Low"
        
        # Generate plan structure
        plan = {
            "problem_type": problem_type,
            "urgency": urgency,
            "affected_stakeholders": [
                "Local community members",
                "Local government",
                "NGOs and volunteers"
            ],
            "required_actions": [
                "Assess the current situation",
                "Identify available resources",
                "Coordinate with stakeholders",
                "Implement solution",
                "Monitor progress"
            ],
            "dependencies": [
                "Community cooperation",
                "Resource availability",
                "Stakeholder coordination"
            ],
            "action_phases": [
                {
                    "phase": "Assessment",
                    "description": "Evaluate the problem scope and impact",
                    "suggested_actors": ["Volunteers", "Local experts"]
                },
                {
                    "phase": "Planning",
                    "description": "Develop detailed action plan and resource requirements",
                    "suggested_actors": ["NGOs", "Community leaders"]
                },
                {
                    "phase": "Resource Mobilization",
                    "description": "Secure funding and materials needed",
                    "suggested_actors": ["NGOs", "CSR partners"]
                },
                {
                    "phase": "Implementation",
                    "description": "Execute the planned solution",
                    "suggested_actors": ["Volunteers", "NGOs", "Local contractors"]
                },
                {
                    "phase": "Monitoring",
                    "description": "Track progress and ensure quality",
                    "suggested_actors": ["Community members", "NGOs"]
                }
            ],
            "suggested_roles": {
                "volunteers": [
                    "On-ground assessment",
                    "Community engagement",
                    "Progress monitoring"
                ],
                "ngo": [
                    "Project coordination",
                    "Resource management",
                    "Stakeholder liaison",
                    "Funding proposal preparation"
                ],
                "csr": [
                    "Financial support",
                    "Technical expertise",
                    "Long-term sustainability planning"
                ]
            },
            "coordination_sequence": [
                "Primary user submits problem",
                "Volunteers assess situation on ground",
                "NGO develops detailed action plan",
                "NGO submits funding proposal",
                "CSR reviews and approves funding",
                "Implementation begins with coordinated effort",
                "Regular progress updates shared with all stakeholders"
            ],
            "checkpoints": [
                "Initial assessment completed",
                "Action plan approved",
                "Funding secured",
                "Implementation 25% complete",
                "Implementation 50% complete",
                "Implementation 75% complete",
                "Project completed and verified"
            ]
        }
        
        return plan
