"""
Input Validation Service

Validates and normalizes user inputs (skills, roles, industries).
Provides suggestions for typos using fuzzy matching.

Benefits:
- Cleaner data from day 1
- Better job matching accuracy
- Helpful user experience with suggestions
- Consistent data format across system
"""
from difflib import get_close_matches
from typing import Dict, List, Optional, Tuple

from ..data.valid_options import (
    VALID_TECH_SKILLS,
    VALID_ROLES,
    VALID_INDUSTRIES,
    VALID_WORK_ARRANGEMENTS,
    VALID_EXPERIENCE_LEVELS,
    VALID_CURRENCIES,
    COMMON_LOCATIONS,
    SKILL_SYNONYMS,
)


class ValidationService:
    """
    Service for validating and normalizing user inputs.
    
    Features:
    - Skill validation with fuzzy matching
    - Role validation with suggestions
    - Industry validation
    - Synonym normalization
    """
    
    # Fuzzy matching cutoff (80% similarity)
    FUZZY_CUTOFF = 0.8
    MAX_SUGGESTIONS = 3
    
    @staticmethod
    def normalize_skill(skill: str) -> str:
        """
        Normalize skill using synonym dictionary.
        
        Args:
            skill: Raw skill input
        
        Returns:
            Normalized skill name
        
        Example:
            >>> ValidationService.normalize_skill("reactjs")
            "React"
            >>> ValidationService.normalize_skill("nodejs")
            "Node.js"
        """
        skill_lower = skill.lower().strip()
        
        # Check synonyms first
        if skill_lower in SKILL_SYNONYMS:
            return SKILL_SYNONYMS[skill_lower]
        
        # Return title-cased if not in synonyms
        return skill.strip().title()
    
    @staticmethod
    def validate_skill(skill: str) -> Tuple[bool, Optional[List[str]]]:
        """
        Validate a single skill.
        
        Args:
            skill: Skill to validate
        
        Returns:
            Tuple of (is_valid, suggestions)
            - is_valid: True if exact match or close synonym
            - suggestions: List of similar valid skills if invalid
        
        Example:
            >>> valid, suggestions = ValidationService.validate_skill("reac")
            >>> valid
            False
            >>> suggestions
            ['React', 'Redux', 'React Native']
        """
        normalized = ValidationService.normalize_skill(skill)
        
        # Check if normalized skill is in valid list
        if normalized in VALID_TECH_SKILLS:
            return True, None
        
        # Fuzzy match for suggestions
        suggestions = get_close_matches(
            normalized,
            VALID_TECH_SKILLS,
            n=ValidationService.MAX_SUGGESTIONS,
            cutoff=ValidationService.FUZZY_CUTOFF
        )
        
        return False, suggestions if suggestions else None
    
    @staticmethod
    def validate_skills(skills_input: str) -> Dict[str, any]:
        """
        Validate comma-separated skills string.
        
        Args:
            skills_input: Comma-separated skills (e.g., "Python, reactjs, java")
        
        Returns:
            Dict with:
            - valid: List of valid normalized skills
            - invalid: List of dicts with {skill, suggestions}
            - all_valid: Boolean indicating if all skills are valid
        
        Example:
            >>> result = ValidationService.validate_skills("Python, reac, nodejs")
            >>> result
            {
                "valid": ["Python", "Node.js"],
                "invalid": [
                    {"skill": "reac", "suggestions": ["React", "Redux"]}
                ],
                "all_valid": False
            }
        """
        if not skills_input or not skills_input.strip():
            return {
                "valid": [],
                "invalid": [],
                "all_valid": True
            }
        
        # Split and clean
        skills = [s.strip() for s in skills_input.split(",") if s.strip()]
        
        valid_skills = []
        invalid_skills = []
        
        for skill in skills:
            is_valid, suggestions = ValidationService.validate_skill(skill)
            
            if is_valid:
                normalized = ValidationService.normalize_skill(skill)
                # Avoid duplicates
                if normalized not in valid_skills:
                    valid_skills.append(normalized)
            else:
                invalid_skills.append({
                    "skill": skill,
                    "suggestions": suggestions or []
                })
        
        return {
            "valid": valid_skills,
            "invalid": invalid_skills,
            "all_valid": len(invalid_skills) == 0
        }
    
    @staticmethod
    def validate_role(role: str) -> Tuple[bool, Optional[List[str]]]:
        """
        Validate job role/title.
        
        Args:
            role: Job role to validate
        
        Returns:
            Tuple of (is_valid, suggestions)
        
        Example:
            >>> valid, suggestions = ValidationService.validate_role("Softwre Engineer")
            >>> valid
            False
            >>> suggestions
            ['Software Engineer', 'Senior Software Engineer']
        """
        role_clean = role.strip().title()
        
        # Exact match
        if role_clean in VALID_ROLES:
            return True, None
        
        # Fuzzy match
        suggestions = get_close_matches(
            role_clean,
            VALID_ROLES,
            n=ValidationService.MAX_SUGGESTIONS,
            cutoff=ValidationService.FUZZY_CUTOFF
        )
        
        return False, suggestions if suggestions else None
    
    @staticmethod
    def validate_industry(industry: str) -> Tuple[bool, Optional[List[str]]]:
        """
        Validate industry.
        
        Args:
            industry: Industry to validate
        
        Returns:
            Tuple of (is_valid, suggestions)
        """
        industry_clean = industry.strip().title()
        
        if industry_clean in VALID_INDUSTRIES:
            return True, None
        
        suggestions = get_close_matches(
            industry_clean,
            VALID_INDUSTRIES,
            n=ValidationService.MAX_SUGGESTIONS,
            cutoff=ValidationService.FUZZY_CUTOFF
        )
        
        return False, suggestions if suggestions else None
    
    @staticmethod
    def validate_work_arrangement(arrangement: str) -> Tuple[bool, Optional[List[str]]]:
        """Validate work arrangement preference"""
        arrangement_clean = arrangement.strip().title()
        
        if arrangement_clean in VALID_WORK_ARRANGEMENTS:
            return True, None
        
        suggestions = get_close_matches(
            arrangement_clean,
            VALID_WORK_ARRANGEMENTS,
            n=ValidationService.MAX_SUGGESTIONS,
            cutoff=ValidationService.FUZZY_CUTOFF
        )
        
        return False, suggestions if suggestions else None
    
    @staticmethod
    def validate_experience_level(level: str) -> Tuple[bool, Optional[List[str]]]:
        """Validate experience level"""
        level_clean = level.strip().title()
        
        if level_clean in VALID_EXPERIENCE_LEVELS:
            return True, None
        
        suggestions = get_close_matches(
            level_clean,
            VALID_EXPERIENCE_LEVELS,
            n=ValidationService.MAX_SUGGESTIONS,
            cutoff=ValidationService.FUZZY_CUTOFF
        )
        
        return False, suggestions if suggestions else None
    
    @staticmethod
    def validate_currency(currency: str) -> bool:
        """Validate currency code (ISO 4217)"""
        return currency.upper() in VALID_CURRENCIES
    
    @staticmethod
    def validate_location(location: str) -> Tuple[bool, Optional[List[str]]]:
        """Validate location (city/country)"""
        location_clean = location.strip().title()
        
        # Exact match
        if location_clean in COMMON_LOCATIONS:
            return True, None
        
        # Fuzzy match
        suggestions = get_close_matches(
            location_clean,
            COMMON_LOCATIONS,
            n=ValidationService.MAX_SUGGESTIONS,
            cutoff=0.7  # Lower cutoff for locations (more variations)
        )
        
        # If no suggestions, allow it (locations vary widely)
        # Just return valid but with no suggestions
        return True, suggestions if suggestions else None
    
    @staticmethod
    def validate_onboarding_stage(stage_name: str, data: Dict[str, any]) -> Dict[str, any]:
        """
        Validate data for a specific onboarding stage.
        
        Args:
            stage_name: Name of the stage (foundations, story_strengths, etc.)
            data: Stage data to validate
        
        Returns:
            Dict with:
            - valid: Boolean
            - errors: List of error messages
            - warnings: List of warning messages
            - suggestions: Dict of field suggestions
        
        Example:
            >>> result = ValidationService.validate_onboarding_stage(
            ...     "experience_builder",
            ...     {"technicalSkills": "Python, reac, java"}
            ... )
            >>> result
            {
                "valid": False,
                "errors": [],
                "warnings": ["Skill 'reac' not recognized"],
                "suggestions": {
                    "technicalSkills": {
                        "reac": ["React", "Redux", "React Native"]
                    }
                }
            }
        """
        errors = []
        warnings = []
        suggestions = {}
        
        if stage_name == "foundations":
            # Validate target role
            target_role = data.get("targetRole") or data.get("target_role")
            if target_role:
                valid, role_suggestions = ValidationService.validate_role(target_role)
                if not valid and role_suggestions:
                    warnings.append(f"Role '{target_role}' not recognized. Did you mean one of these?")
                    suggestions["targetRole"] = role_suggestions
        
        elif stage_name == "experience_builder":
            # Validate technical skills
            skills_raw = data.get("technicalSkills") or data.get("technical_skills")
            if skills_raw:
                if isinstance(skills_raw, str):
                    validation_result = ValidationService.validate_skills(skills_raw)
                    if not validation_result["all_valid"]:
                        for invalid in validation_result["invalid"]:
                            warnings.append(f"Skill '{invalid['skill']}' not recognized")
                            suggestions[invalid['skill']] = invalid['suggestions']
        
        elif stage_name == "market_targeting":
            # Validate work arrangement
            work_arr = data.get("workArrangement") or data.get("work_arrangement")
            if work_arr:
                valid, arr_suggestions = ValidationService.validate_work_arrangement(work_arr)
                if not valid and arr_suggestions:
                    warnings.append(f"Work arrangement '{work_arr}' not recognized")
                    suggestions["workArrangement"] = arr_suggestions
            
            # Validate industries
            industries = data.get("targetIndustries") or data.get("target_industries")
            if industries and isinstance(industries, list):
                industry_suggestions = {}
                for industry in industries:
                    valid, ind_suggestions = ValidationService.validate_industry(industry)
                    if not valid and ind_suggestions:
                        warnings.append(f"Industry '{industry}' not recognized")
                        industry_suggestions[industry] = ind_suggestions
                if industry_suggestions:
                    suggestions["targetIndustries"] = industry_suggestions
            
            # Validate currency
            currency = data.get("currency")
            if currency and not ValidationService.validate_currency(currency):
                errors.append(f"Invalid currency code '{currency}'")
                suggestions["currency"] = ["USD", "EUR", "GBP", "CAD", "AUD"]
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "suggestions": suggestions
        }
