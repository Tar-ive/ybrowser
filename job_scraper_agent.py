#!/usr/bin/env python3
"""
Job Scraper Agent
================

Specialized agent for extracting detailed job information from YC job postings.
Uses Browser Use to scrape and structure all relevant job details.
"""

import os
import json
import asyncio
from typing import Dict, List, Optional
from dataclasses import dataclass
from pydantic import BaseModel, Field

# Firecrawl for fast job data extraction
try:
    from firecrawl import Firecrawl
    FIRECRAWL_AVAILABLE = True
except ImportError:
    print("⚠️ Firecrawl Python SDK not installed. Install with: pip install firecrawl-py")
    import requests
    FIRECRAWL_AVAILABLE = False
    
from workflow_orchestrator import JobDetails

# Pydantic model for structured job data extraction
class YCJobPosting(BaseModel):
    """Structured job posting data from Y Combinator job board"""
    company_name: str = Field(description="The exact name of the hiring company or startup")
    job_title: str = Field(description="Job title or position name (e.g., 'Software Engineer', 'Data Scientist')")
    location: str = Field(description="Job location (city, state, country, or 'Remote')")
    job_type: str = Field(description="Employment type (e.g., 'Full-time', 'Internship', 'Contract')")
    compensation: Optional[str] = Field(description="Salary range, equity, or compensation details", default=None)
    required_skills: List[str] = Field(description="Key required skills and technologies", default_factory=list)
    experience_level: Optional[str] = Field(description="Experience level required (e.g., 'Entry level', '3+ years')", default=None)
    company_description: Optional[str] = Field(description="Brief description of what the company does", default=None)
    role_description: Optional[str] = Field(description="Description of the role and responsibilities", default=None)
    application_deadline: Optional[str] = Field(description="Application deadline if mentioned", default=None)
    contact_email: Optional[str] = Field(description="Contact email for applications", default=None)

class JobScraperAgent:
    """Specialized agent for scraping YC job postings"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.firecrawl_api_key = os.getenv('FIRECRAWL_API_KEY')
        if not self.firecrawl_api_key:
            raise ValueError("FIRECRAWL_API_KEY required for job scraping")
    
    async def scrape_job_details(self, job_url: str) -> JobDetails:
        """Scrape comprehensive job details from YC job posting"""
        
        try:
            print(f"🔥 Using Firecrawl to scrape job details from: {job_url}")
            
            if FIRECRAWL_AVAILABLE:
                # Use the new Firecrawl Python SDK with structured JSON extraction
                print("⚡ Using Firecrawl Python SDK with JSON extraction...")
                firecrawl = Firecrawl(api_key=self.firecrawl_api_key)
                
                # First, try structured JSON extraction
                try:
                    print("📋 Attempting structured JSON extraction...")
                    result = firecrawl.scrape(
                        url=job_url,
                        formats=[{
                            "type": "json",
                            "schema": YCJobPosting
                        }],
                        only_main_content=True,
                        wait_for=2000  # Wait for dynamic content to load
                    )
                    
                    # Extract structured data from JSON format
                    structured_data = getattr(result, 'json', None)
                    if structured_data:
                        print(f"✅ Structured JSON extraction successful!")
                        return self._convert_json_to_job_details(structured_data, job_url)
                    else:
                        print("⚠️ No JSON data found, falling back to markdown extraction...")
                        
                except Exception as json_error:
                    print(f"⚠️ JSON extraction failed: {json_error}")
                    print("🔄 Falling back to markdown extraction...")
                
                # Fallback to markdown extraction if JSON fails
                try:
                    result = firecrawl.scrape(
                        url=job_url,
                        formats=['markdown'],
                        only_main_content=True,
                        include_tags=['main', 'article', '.job-details', '.job-description', '.role-details'],
                        exclude_tags=['nav', 'footer', 'header', '.navigation', '.sidebar'],
                        wait_for=2000  # Wait for dynamic content to load
                    )
                    
                    # Extract content from the Document object
                    content = getattr(result, 'markdown', '') or getattr(result, 'content', '')
                    print(f"✅ Firecrawl markdown extraction successful! Content length: {len(content)} chars")
                    
                    if not content:
                        raise Exception("No content extracted from Firecrawl SDK")
                        
                    return self._parse_scraped_data(content, job_url)
                    
                except Exception as markdown_error:
                    print(f"❌ Markdown extraction also failed: {markdown_error}")
                    raise Exception(f"Both JSON and markdown extraction failed: {markdown_error}")
                
            else:
                # Fallback to REST API with improved configuration
                print("⚡ Using Firecrawl REST API...")
                firecrawl_url = "https://api.firecrawl.dev/v1/scrape"
                
                headers = {
                    "Authorization": f"Bearer {self.firecrawl_api_key}",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "url": job_url,
                    "formats": ["markdown"],
                    "onlyMainContent": True,
                    "waitFor": 2000,
                    "includeTags": ["main", "article", "div[class*='job']", "div[class*='role']", "div[class*='position']"],
                    "excludeTags": ["nav", "footer", "header", "script", "style"]
                }
                
                print("⏳ Sending request to Firecrawl API...")
                response = requests.post(firecrawl_url, json=payload, headers=headers, timeout=30)
                
                if response.status_code == 200:
                    data = response.json()
                    content = data.get("data", {}).get("markdown", "") or data.get("data", {}).get("content", "")
                    print(f"✅ Firecrawl REST extraction successful! Content length: {len(content)} chars")
                    
                    if not content:
                        raise Exception("No content extracted from Firecrawl REST API")
                        
                    return self._parse_scraped_data(content, job_url)
                else:
                    error_msg = f"Firecrawl API error: {response.status_code} - {response.text}"
                    print(f"❌ {error_msg}")
                    raise Exception(error_msg)
                
        except Exception as e:
            print(f"❌ Job scraping failed: {e}")
            # Do NOT return fallback data - let the workflow fail properly
            raise Exception(f"Firecrawl job scraping failed: {e}")
    
    def _convert_json_to_job_details(self, json_data: dict, job_url: str) -> JobDetails:
        """Convert structured JSON data from Firecrawl to JobDetails"""
        try:
            print(f"🔄 Converting structured JSON data to JobDetails...")
            print(f"📊 JSON data keys: {list(json_data.keys()) if isinstance(json_data, dict) else 'Not a dict'}")
            
            # Handle both direct dict and wrapped responses
            if isinstance(json_data, dict):
                data = json_data
            else:
                # If it's a Pydantic model instance, convert to dict
                data = json_data.dict() if hasattr(json_data, 'dict') else json_data
            
            # Extract fields with safe defaults
            company = data.get('company_name', 'Unknown Company')
            position = data.get('job_title', 'Position Not Specified')
            location = data.get('location', 'Location Not Specified')
            compensation = data.get('compensation', 'Compensation details not provided')
            job_type = data.get('job_type', 'Full-time')
            
            # Extract lists safely
            requirements = data.get('required_skills', [])
            if isinstance(requirements, str):
                requirements = [requirements]
            elif not isinstance(requirements, list):
                requirements = []
                
            # Create comprehensive job details from structured data
            job_details = JobDetails(
                company=company,
                position=position,
                location=location,
                compensation=compensation,
                job_type=job_type,
                requirements=requirements,
                preferred_skills=requirements[:3] if requirements else ["Technical skills", "Problem solving"],
                company_description=data.get('company_description', f"{company} is an innovative startup working on cutting-edge technology solutions."),
                role_description=data.get('role_description', f"Exciting opportunity to work as a {position} and make a significant impact."),
                application_instructions="Apply through the YC job portal or contact the team directly.",
                founder_email=data.get('contact_email'),
                contact_method="web_form" if not data.get('contact_email') else "email"
            )
            
            print(f"✅ Successfully converted JSON to JobDetails:")
            print(f"   🏢 Company: {job_details.company}")
            print(f"   💼 Position: {job_details.position}")
            print(f"   📍 Location: {job_details.location}")
            print(f"   💰 Compensation: {job_details.compensation}")
            
            return job_details
            
        except Exception as e:
            print(f"❌ Failed to convert JSON data: {e}")
            print(f"📊 Raw JSON data: {json_data}")
            raise Exception(f"Failed to convert structured JSON to JobDetails: {e}")
    
    def _parse_scraped_data(self, scraped_output: str, job_url: str) -> JobDetails:
        """Parse scraped output into structured JobDetails"""
        
        try:
            print(f"🔍 Parsing scraped content ({len(scraped_output)} chars)...")
            
            # Print first 500 chars for debugging
            print(f"📝 First 500 chars of scraped content:\n{scraped_output[:500]}...")
            
            # Try to extract company and position using multiple strategies
            company = self._extract_company_smart(scraped_output)
            position = self._extract_position_smart(scraped_output)
            location = self._extract_location_smart(scraped_output)
            compensation = self._extract_compensation_smart(scraped_output)
            
            # Extract more detailed information
            requirements = self._extract_requirements(scraped_output)
            skills = self._extract_skills(scraped_output)
            company_desc = self._extract_company_description(scraped_output)
            role_desc = self._extract_role_description(scraped_output)
            
            print(f"🏢 Extracted company: {company}")
            print(f"💼 Extracted position: {position}")
            print(f"📍 Extracted location: {location}")
            
            return JobDetails(
                company=company,
                position=position, 
                location=location,
                compensation=compensation,
                job_type="Full-time",
                requirements=requirements,
                preferred_skills=skills,
                company_description=company_desc,
                role_description=role_desc,
                application_instructions=self._extract_application_instructions(scraped_output),
                founder_email=self._extract_email(scraped_output),
                contact_method="web_form"
            )
            
        except Exception as e:
            print(f"⚠️ Failed to parse scraped data: {e}")
            # Do NOT return fallback data - let the workflow fail properly  
            raise Exception(f"Failed to parse Firecrawl scraping results: {e}")
    
    def _extract_company_smart(self, text: str) -> str:
        """Smart company name extraction"""
        # Look for company patterns in headers
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            # Look for company name in headers or title
            if line.startswith('#') and len(line) > 2:
                clean_line = line.lstrip('#').strip()
                if clean_line and not any(word in clean_line.lower() for word in ['about', 'role', 'job', 'position', 'requirements']):
                    return clean_line
        
        # Fallback to basic extraction
        company = self._extract_field(text, ['company', 'startup', 'team'])
        return company or "Company Name"
    
    def _extract_position_smart(self, text: str) -> str:
        """Smart position extraction"""
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            # Look for position in headers
            if line.startswith('#') and any(word in line.lower() for word in ['engineer', 'developer', 'intern', 'manager', 'role', 'position']):
                return line.lstrip('#').strip()
        
        # Look for job title patterns
        for line in lines:
            line_lower = line.lower()
            if any(title in line_lower for title in ['software engineer', 'developer', 'intern', 'full stack', 'backend', 'frontend', 'data scientist']):
                return line.strip()
        
        # Fallback
        position = self._extract_field(text, ['position', 'role', 'title', 'job'])
        return position or "Software Engineer"
    
    def _extract_location_smart(self, text: str) -> str:
        """Smart location extraction"""
        # Look for common location patterns
        import re
        
        # Pattern for cities with states/countries
        location_patterns = [
            r'\b(San Francisco|SF|New York|NYC|Los Angeles|LA|Seattle|Austin|Boston|Chicago|Denver|Portland|Remote|Hybrid)\b,?\s*\b(CA|NY|TX|WA|MA|IL|CO|OR|California|New York|Texas|Washington|Massachusetts|Illinois|Colorado|Oregon)?\b',
            r'\b(Remote|Hybrid|On-site|In-person)\b',
            r'\b\w+,\s*(CA|NY|TX|WA|MA|IL|CO|OR)\b'
        ]
        
        for pattern in location_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                if isinstance(matches[0], tuple):
                    return ' '.join(filter(None, matches[0]))
                return matches[0]
        
        # Fallback
        location = self._extract_field(text, ['location', 'based', 'office', 'city'])
        return location or "San Francisco, CA"
    
    def _extract_compensation_smart(self, text: str) -> str:
        """Smart compensation extraction"""
        import re
        
        # Look for salary patterns
        salary_patterns = [
            r'\$[\d,]+\s*-?\s*\$?[\d,]*\s*(?:per year|annually|/year)?',
            r'[\d,]+k?\s*-\s*[\d,]+k?\s*(?:USD|dollars)?',
            r'Competitive\s+(?:salary|compensation|pay)',
            r'Equity\s*[+]\s*salary'
        ]
        
        for pattern in salary_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0]
        
        # Look for compensation mentions
        comp = self._extract_field(text, ['salary', 'compensation', 'pay', 'equity'])
        return comp or "Competitive (see posting for details)"
    
    def _extract_field(self, text: str, keywords: List[str]) -> Optional[str]:
        """Extract field using keyword matching"""
        text_lower = text.lower()
        for keyword in keywords:
            if keyword in text_lower:
                # Simple extraction logic - find the line containing the keyword
                lines = text.split('\n')
                for line in lines:
                    if keyword in line.lower():
                        return line.strip()
        return None
    
    def _extract_requirements(self, text: str) -> List[str]:
        """Extract job requirements from scraped text"""
        requirements = []
        
        # Look for common requirement patterns
        patterns = [
            "required", "must have", "minimum", "essential",
            "years of experience", "degree", "bachelor", "master"
        ]
        
        lines = text.split('\n')
        for line in lines:
            line_lower = line.lower()
            if any(pattern in line_lower for pattern in patterns):
                requirements.append(line.strip())
        
        return requirements[:5] if requirements else [
            "Technical skills relevant to the role",
            "Strong problem-solving abilities", 
            "Good communication skills"
        ]
    
    def _extract_skills(self, text: str) -> List[str]:
        """Extract preferred skills from scraped text"""
        skills = []
        
        # Look for technical skills
        tech_patterns = [
            "python", "javascript", "react", "node", "sql", "aws",
            "machine learning", "ai", "apis", "databases"
        ]
        
        text_lower = text.lower()
        for pattern in tech_patterns:
            if pattern in text_lower:
                skills.append(pattern.title())
        
        return skills[:5] if skills else [
            "Programming languages",
            "Web development",
            "Problem solving"
        ]
    
    def _extract_company_description(self, text: str) -> str:
        """Extract company description from scraped text"""
        # Look for company description patterns
        lines = text.split('\n')
        for i, line in enumerate(lines):
            if any(word in line.lower() for word in ['company', 'we are', 'about us', 'mission']):
                # Return this line and potentially the next few lines
                description_lines = lines[i:i+3]
                return ' '.join(description_lines).strip()
        
        return "Innovative Y Combinator startup working on cutting-edge technology solutions."
    
    def _extract_role_description(self, text: str) -> str:
        """Extract role description from scraped text"""
        # Look for role description patterns
        lines = text.split('\n')
        for i, line in enumerate(lines):
            if any(word in line.lower() for word in ['responsibilities', 'you will', 'role', 'duties']):
                description_lines = lines[i:i+3]
                return ' '.join(description_lines).strip()
        
        return "Exciting opportunity to work on challenging problems and make a significant impact."
    
    def _extract_application_instructions(self, text: str) -> str:
        """Extract application instructions from scraped text"""
        lines = text.split('\n')
        for line in lines:
            if any(word in line.lower() for word in ['apply', 'application', 'submit', 'send']):
                return line.strip()
        
        return "Apply through the YC job portal or email the founders directly."
    
    def _extract_email(self, text: str) -> Optional[str]:
        """Extract founder/contact email from scraped text"""
        import re
        
        # Look for email patterns
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        
        if emails:
            # Prefer founder emails or company emails
            for email in emails:
                if any(word in email.lower() for word in ['founder', 'team', 'hello', 'contact']):
                    return email
            return emails[0]  # Return first email found
        
        return None
    
    def _get_fallback_job_details(self, job_url: str) -> JobDetails:
        """Return fallback job details if scraping fails"""
        job_id = job_url.split('/')[-1] if '/' in job_url else 'unknown'
        
        return JobDetails(
            company=f"YC Company (Job {job_id})",
            position="Software Engineer / Technical Role",
            location="San Francisco, CA",
            compensation="Competitive salary + equity",
            job_type="Full-time",
            requirements=[
                "Strong technical background",
                "Problem-solving skills",
                "Ability to work in fast-paced environment",
                "Team collaboration"
            ],
            preferred_skills=[
                "Python, JavaScript, or similar",
                "Web development experience",
                "Database knowledge",
                "Cloud platforms"
            ],
            company_description="Y Combinator startup working on innovative technology solutions.",
            role_description="Join our team to build cutting-edge products and make a significant impact.",
            application_instructions="Apply through YC job portal with resume and cover letter.",
            founder_email=None,
            contact_method="web_form"
        )

# Test the scraper
async def test_scraper():
    """Test the job scraper with a sample URL"""
    scraper = JobScraperAgent(os.getenv('BROWSER_USE_API_KEY'))
    job_details = await scraper.scrape_job_details("https://www.workatastartup.com/jobs/78885")
    
    print("\n📋 Scraped Job Details:")
    print(f"Company: {job_details.company}")
    print(f"Position: {job_details.position}")
    print(f"Location: {job_details.location}")
    print(f"Requirements: {job_details.requirements}")
    print(f"Contact Method: {job_details.contact_method}")

if __name__ == "__main__":
    print("🕷️ Job Scraper Agent")
    print("=" * 30)
    print("This agent scrapes YC job postings for detailed information.")
    print()
    
    # Uncomment to test
    # asyncio.run(test_scraper())