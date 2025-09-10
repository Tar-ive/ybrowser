#!/usr/bin/env python3
"""
Application Tailor Agent
=======================

AI agent that tailors resumes and applications based on scraped job details.
Uses Claude AI to create highly personalized application materials.
"""

import os
import json
from typing import Dict, List, Optional
import anthropic
from workflow_orchestrator import JobDetails, TailoredApplication

class ApplicationTailorAgent:
    """AI agent for tailoring applications to specific job requirements"""
    
    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-3-5-sonnet-20241022"
    
    async def tailor_application(self, job_details: JobDetails, user_resume: str) -> TailoredApplication:
        """Create tailored application materials based on job details and user resume"""
        
        print(f"🎯 Tailoring application for {job_details.position} at {job_details.company}")
        
        try:
            # Generate tailored application content
            tailoring_prompt = self._create_tailoring_prompt(job_details, user_resume)
            
            response = self.client.messages.create(
                model=self.model,
                max_tokens=3000,
                temperature=0.7,
                messages=[{
                    "role": "user", 
                    "content": tailoring_prompt
                }]
            )
            
            # Parse the response into structured application materials
            application_content = response.content[0].text
            return self._parse_tailored_content(application_content, job_details)
            
        except Exception as e:
            print(f"❌ Application tailoring failed: {e}")
            return self._get_fallback_application(job_details, user_resume)
    
    def _create_tailoring_prompt(self, job_details: JobDetails, user_resume: str) -> str:
        """Create comprehensive prompt for application tailoring"""
        
        requirements_text = "\n".join([f"• {req}" for req in job_details.requirements])
        skills_text = "\n".join([f"• {skill}" for skill in job_details.preferred_skills])
        
        return f"""
You are an expert application tailoring AI. Your task is to create highly personalized, compelling application materials that perfectly match a specific job posting.

## JOB DETAILS:
**Company:** {job_details.company}
**Position:** {job_details.position}
**Location:** {job_details.location}
**Type:** {job_details.job_type}
**Compensation:** {job_details.compensation}

**Company Description:**
{job_details.company_description}

**Role Description:**
{job_details.role_description}

**Requirements:**
{requirements_text}

**Preferred Skills:**
{skills_text}

**Application Instructions:**
{job_details.application_instructions}

## USER RESUME:
{user_resume}

## YOUR TASK:
Create a comprehensive, tailored application package that includes:

### 1. COVER LETTER (300-400 words)
- Professional but enthusiastic tone
- Specific mention of why this company/role excites you
- Connect user's experience directly to job requirements
- Show knowledge of the company's mission/products
- Clear call to action

### 2. APPLICATION MESSAGE (150-200 words)
- Concise version for job portal applications
- Highlight 2-3 most relevant achievements
- Show passion for the role
- Professional closing

### 3. KEY ACHIEVEMENTS (3-5 bullet points)
- Most relevant accomplishments from resume
- Quantified results where possible
- Directly related to job requirements

### 4. RELEVANT EXPERIENCE (3-4 bullet points)
- Specific experiences that match job needs
- Technical skills that align with requirements
- Project examples that demonstrate capabilities

### 5. WHY THIS COMPANY (2-3 sentences)
- Specific reasons for interest in this company
- Connection to company mission/values
- Knowledge of their products/market

### 6. WHY THIS ROLE (2-3 sentences)
- Why this specific position is perfect fit
- How it aligns with career goals
- What unique value you'll bring

### 7. CONFIDENCE ASSESSMENT
- Rate confidence (0.0-1.0) in application fit
- Brief reasoning for the score

## CRITICAL REQUIREMENTS:
- Use specific examples from the user's resume
- Match language/tone to company culture
- Address ALL major job requirements
- Show genuine enthusiasm and knowledge
- Be authentic and compelling
- Include specific metrics/achievements where available

## OUTPUT FORMAT:
Return a structured response with clearly labeled sections for each component above.

Begin your response now:
        """
    
    def _parse_tailored_content(self, content: str, job_details: JobDetails) -> TailoredApplication:
        """Parse AI-generated content into structured TailoredApplication"""
        
        try:
            # Simple parsing - in production, use more sophisticated parsing
            sections = content.split('##')
            
            cover_letter = self._extract_section(content, ['COVER LETTER', '1. COVER LETTER'])
            application_message = self._extract_section(content, ['APPLICATION MESSAGE', '2. APPLICATION MESSAGE'])
            achievements = self._extract_list_section(content, ['KEY ACHIEVEMENTS', '3. KEY ACHIEVEMENTS'])
            experience = self._extract_list_section(content, ['RELEVANT EXPERIENCE', '4. RELEVANT EXPERIENCE'])
            why_company = self._extract_section(content, ['WHY THIS COMPANY', '5. WHY THIS COMPANY'])
            why_role = self._extract_section(content, ['WHY THIS ROLE', '6. WHY THIS ROLE'])
            confidence_text = self._extract_section(content, ['CONFIDENCE', 'CONFIDENCE ASSESSMENT'])
            
            # Extract confidence score
            confidence_score = self._extract_confidence_score(confidence_text)
            
            return TailoredApplication(
                cover_letter=cover_letter or self._generate_fallback_cover_letter(job_details),
                application_message=application_message or self._generate_fallback_message(job_details),
                key_achievements=achievements or self._generate_fallback_achievements(),
                relevant_experience=experience or self._generate_fallback_experience(),
                why_this_company=why_company or f"Excited about {job_details.company}'s innovative approach and mission.",
                why_this_role=why_role or f"This {job_details.position} role aligns perfectly with my technical background and career goals.",
                ai_confidence_score=confidence_score,
                reasoning=confidence_text or "Application tailored based on job requirements and user background."
            )
            
        except Exception as e:
            print(f"⚠️ Failed to parse tailored content: {e}")
            return self._get_fallback_application(job_details, "Resume content unavailable")
    
    def _extract_section(self, content: str, section_names: List[str]) -> Optional[str]:
        """Extract a specific section from the AI response"""
        content_lower = content.lower()
        
        for section_name in section_names:
            section_lower = section_name.lower()
            start_pos = content_lower.find(section_lower)
            
            if start_pos != -1:
                # Find the end of this section (next section or end of content)
                remaining_content = content[start_pos + len(section_name):]
                
                # Look for next section marker
                next_section_pos = remaining_content.lower().find('\n##')
                if next_section_pos == -1:
                    next_section_pos = remaining_content.lower().find('\n### ')
                
                if next_section_pos != -1:
                    section_content = remaining_content[:next_section_pos]
                else:
                    section_content = remaining_content
                
                # Clean up the content
                cleaned = section_content.strip()
                # Remove leading numbers and formatting
                cleaned = cleaned.lstrip('123456789. -:')
                return cleaned.strip()
        
        return None
    
    def _extract_list_section(self, content: str, section_names: List[str]) -> List[str]:
        """Extract a list section from the AI response"""
        section_content = self._extract_section(content, section_names)
        
        if not section_content:
            return []
        
        # Split by bullet points or newlines
        lines = section_content.split('\n')
        items = []
        
        for line in lines:
            line = line.strip()
            if line and (line.startswith('•') or line.startswith('-') or line.startswith('*')):
                # Remove bullet point and clean up
                item = line.lstrip('•-* ').strip()
                if item:
                    items.append(item)
        
        return items[:5]  # Limit to 5 items
    
    def _extract_confidence_score(self, confidence_text: str) -> float:
        """Extract confidence score from text"""
        if not confidence_text:
            return 0.8
        
        # Look for decimal numbers between 0 and 1
        import re
        matches = re.findall(r'([0-1]\.?\d*)', confidence_text)
        
        for match in matches:
            try:
                score = float(match)
                if 0.0 <= score <= 1.0:
                    return score
            except ValueError:
                continue
        
        # Fallback based on keywords
        confidence_text_lower = confidence_text.lower()
        if any(word in confidence_text_lower for word in ['high', 'strong', 'excellent', 'perfect']):
            return 0.9
        elif any(word in confidence_text_lower for word in ['good', 'solid', 'confident']):
            return 0.8
        elif any(word in confidence_text_lower for word in ['moderate', 'fair', 'reasonable']):
            return 0.7
        else:
            return 0.6
    
    def _generate_fallback_cover_letter(self, job_details: JobDetails) -> str:
        """Generate fallback cover letter if parsing fails"""
        return f"""Dear {job_details.company} Team,

I am writing to express my strong interest in the {job_details.position} position at {job_details.company}. Your innovative approach and mission deeply resonate with my technical background and career aspirations.

As a software engineer with experience in modern web technologies and problem-solving, I am excited about the opportunity to contribute to your team's success. My background in building scalable applications and working in fast-paced environments aligns well with the requirements for this role.

I am particularly drawn to {job_details.company} because of your commitment to innovation and the impact you're making in your industry. I would welcome the opportunity to discuss how my skills and enthusiasm can contribute to your continued growth.

Thank you for considering my application. I look forward to hearing from you.

Best regards,
[Your name]"""
    
    def _generate_fallback_message(self, job_details: JobDetails) -> str:
        """Generate fallback application message if parsing fails"""
        return f"""Hi {job_details.company} team,

I'm excited to apply for the {job_details.position} role. With my technical background in software development and passion for building innovative solutions, I believe I'd be a great fit for your team.

I'm particularly drawn to {job_details.company}'s mission and would love to contribute to your continued success. I'm ready to bring my problem-solving skills and enthusiasm to help drive your projects forward.

Looking forward to the opportunity to discuss further!

Best regards,
[Your name]"""
    
    def _generate_fallback_achievements(self) -> List[str]:
        """Generate fallback achievements if parsing fails"""
        return [
            "Built and deployed web applications using modern frameworks",
            "Collaborated effectively in cross-functional teams",
            "Solved complex technical problems with innovative solutions",
            "Contributed to code quality through testing and reviews"
        ]
    
    def _generate_fallback_experience(self) -> List[str]:
        """Generate fallback experience if parsing fails"""
        return [
            "Software development with modern programming languages",
            "Full-stack web application development",
            "Database design and API development",
            "Agile development methodologies"
        ]
    
    def _get_fallback_application(self, job_details: JobDetails, user_resume: str) -> TailoredApplication:
        """Return fallback application if AI processing fails"""
        return TailoredApplication(
            cover_letter=self._generate_fallback_cover_letter(job_details),
            application_message=self._generate_fallback_message(job_details),
            key_achievements=self._generate_fallback_achievements(),
            relevant_experience=self._generate_fallback_experience(),
            why_this_company=f"Excited about {job_details.company}'s innovative approach and growth potential.",
            why_this_role=f"This {job_details.position} role aligns perfectly with my technical skills and career goals.",
            ai_confidence_score=0.7,
            reasoning="Fallback application generated due to processing limitations. Manual review recommended."
        )

# Test the tailor agent
async def test_tailor():
    """Test the application tailor with sample data"""
    tailor = ApplicationTailorAgent(os.getenv('ANTHROPIC_API_KEY'))
    
    # Sample job details
    job_details = JobDetails(
        company="TestCorp",
        position="Software Engineer",
        location="San Francisco, CA",
        compensation="$120k + equity",
        job_type="Full-time",
        requirements=["Python", "React", "3+ years experience"],
        preferred_skills=["AWS", "Docker", "PostgreSQL"],
        company_description="Innovative tech startup building the future.",
        role_description="Build scalable web applications and APIs.",
        application_instructions="Apply with resume and cover letter."
    )
    
    sample_resume = """
    John Doe
    Software Engineer
    
    Experience:
    - 4 years building web applications with Python and React
    - Led team of 3 developers on e-commerce platform
    - Deployed applications on AWS with Docker containers
    """
    
    tailored = await tailor.tailor_application(job_details, sample_resume)
    
    print("\n📝 Tailored Application:")
    print(f"Confidence Score: {tailored.ai_confidence_score}")
    print(f"Application Message: {tailored.application_message[:200]}...")

if __name__ == "__main__":
    print("🎨 Application Tailor Agent")
    print("=" * 35)
    print("This agent creates personalized application materials.")
    print()
    
    # Uncomment to test
    # import asyncio
    # asyncio.run(test_tailor())