#!/usr/bin/env python3
"""
Y Combinator Job Information Extractor
=====================================

Extracts job information from YC job URLs to make automation scripts dynamic
instead of hardcoded for specific companies.
"""

import re
import requests
from typing import Dict, Optional
from urllib.parse import urlparse


class YCJobExtractor:
    """Extract job information from Y Combinator job URLs."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
    
    def extract_job_id_from_url(self, job_url: str) -> Optional[str]:
        """Extract job ID from YC job URL."""
        # Extract job ID from URL like https://www.workatastartup.com/jobs/78885
        match = re.search(r'/jobs/(\d+)', job_url)
        return match.group(1) if match else None
    
    def get_generic_job_info(self, job_url: str) -> Dict[str, str]:
        """Get generic job information for any YC job URL."""
        job_id = self.extract_job_id_from_url(job_url)
        
        # Return generic information that works for any job
        return {
            'job_id': job_id or 'unknown',
            'job_url': job_url,
            'company': '[COMPANY_NAME]',  # Will be filled by automation
            'position': '[POSITION_TITLE]',  # Will be filled by automation
            'location': 'San Francisco, CA',  # Most YC companies
            'compensation': '[COMPENSATION_RANGE]',  # Will be extracted
            'application_message': self._generate_generic_application_message(),
            'email_prompt': self._generate_generic_email_prompt(),
            'automation_prompt': self._generate_generic_automation_prompt(job_url)
        }
    
    def _generate_generic_application_message(self) -> str:
        """Generate a generic application message that works for any company."""
        return """Hi there,

I'm Saksham, a CS student at Texas State University, and I'm genuinely excited about this opportunity. I'm relentlessly resourceful with strong technical skills in Python, AI/ML, and automation systems. I learn fast and move faster - perfect for your autonomous, fast-paced environment.

I've built automation systems and AI tools, and I thrive on challenging tasks. I'm excited to contribute to your mission and ship real products while working directly with the founding team!

Best regards,
Saksham"""
    
    def _generate_generic_email_prompt(self) -> str:
        """Generate a generic email prompt for Claude."""
        return """Write a compelling, professional email application for this position. 

Key requirements:
- Professional but enthusiastic tone
- Highlight relevant technical skills (Python, AI/ML, automation)
- Show genuine interest in the company's mission
- Mention being relentlessly resourceful and fast learner
- Keep it concise (under 200 words)
- End with clear call to action

The applicant is Saksham, a CS student at Texas State University with experience in automation systems and AI tools."""
    
    def _generate_generic_automation_prompt(self, job_url: str) -> str:
        """Generate a generic automation prompt for Browser Use."""
        job_id = self.extract_job_id_from_url(job_url)
        
        return f"""🎯 MISSION: Apply to Y Combinator job position using professional application process

NAVIGATION FLOW:
1. Start at https://www.workatastartup.com/jobs (Y Combinator job portal)
2. Look for and navigate to job ID {job_id} or use direct URL: {job_url}
3. Review job details carefully (company name, position title, requirements)
4. Log in with provided Y Combinator credentials if required
5. Look for "Apply" or "Apply to this job" button
6. Fill out application form completely and professionally
7. Submit application successfully

APPLICATION MESSAGE:
"Hi there,

I'm Saksham, a CS student at Texas State University, and I'm genuinely excited about this opportunity. I'm relentlessly resourceful with strong technical skills in Python, AI/ML, and automation systems. I learn fast and move faster - perfect for your autonomous, fast-paced environment.

I've built automation systems and AI tools, and I thrive on challenging tasks. I'm excited to contribute to your mission and ship real products while working directly with the founding team!

Best regards,
Saksham"

IMPORTANT GUIDELINES:
- Read the actual job posting to understand the company and role
- Adapt the message if the form asks for specific information
- Ensure professional submission
- Handle any modals or multi-step forms properly
- Confirm successful submission before completing
"""


# Singleton instance for easy importing
job_extractor = YCJobExtractor()


def get_job_info(job_url: str) -> Dict[str, str]:
    """Convenience function to get job information."""
    return job_extractor.get_generic_job_info(job_url)


if __name__ == "__main__":
    # Test the extractor
    test_url = "https://www.workatastartup.com/jobs/78885"
    info = get_job_info(test_url)
    print("Job Information:")
    for key, value in info.items():
        print(f"  {key}: {value}")