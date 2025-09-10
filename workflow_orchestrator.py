#!/usr/bin/env python3
"""
YC Application Workflow Orchestrator
===================================

Orchestrates the intelligent YC job application workflow:
1. Job URL → Scraper Agent → Extract job details & requirements  
2. Job Data + User Resume → AI Tailor Agent → Customized application
3. Human Review → Approval required for final application
4. Approved Application → Application Agent → Submit to YC

Uses Claude Code as the central orchestrating agent.
"""

import os
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, asdict
from enum import Enum
from dotenv import load_dotenv

load_dotenv()

class WorkflowStage(Enum):
    """Workflow stages for tracking progress"""
    INITIALIZED = "initialized"
    SCRAPING_JOB = "scraping_job"  
    JOB_SCRAPED = "job_scraped"
    TAILORING_APPLICATION = "tailoring_application"
    APPLICATION_TAILORED = "application_tailored"
    AWAITING_REVIEW = "awaiting_review"
    APPROVED = "approved"
    APPLYING = "applying"
    COMPLETED = "completed"
    FAILED = "failed"

@dataclass
class JobDetails:
    """Structured job information extracted by scraper agent"""
    company: str
    position: str
    location: str
    compensation: str
    job_type: str  # full-time, internship, etc.
    requirements: List[str]
    preferred_skills: List[str]
    company_description: str
    role_description: str
    application_instructions: str
    founder_email: Optional[str] = None
    contact_method: str = "web_form"  # web_form, email, both

@dataclass  
class TailoredApplication:
    """AI-generated tailored application materials"""
    cover_letter: str
    application_message: str
    key_achievements: List[str]
    relevant_experience: List[str]
    why_this_company: str
    why_this_role: str
    ai_confidence_score: float
    reasoning: str

@dataclass
class WorkflowState:
    """Complete workflow state tracking"""
    workflow_id: str
    job_url: str
    stage: WorkflowStage
    created_at: datetime
    updated_at: datetime
    job_details: Optional[JobDetails] = None
    tailored_application: Optional[TailoredApplication] = None
    user_feedback: Optional[str] = None
    approval_status: Optional[bool] = None
    final_result: Optional[str] = None
    error_message: Optional[str] = None

class YCApplicationOrchestrator:
    """Central orchestrator for the YC application workflow"""
    
    def __init__(self):
        self.browser_use_api_key = os.getenv('BROWSER_USE_API_KEY')
        self.claude_api_key = os.getenv('ANTHROPIC_API_KEY')
        self.workflows: Dict[str, WorkflowState] = {}
        
        if not self.browser_use_api_key:
            raise ValueError("BROWSER_USE_API_KEY required for job scraping")
        if not self.claude_api_key:
            raise ValueError("ANTHROPIC_API_KEY required for AI tailoring")
    
    def start_workflow(self, job_url: str, user_resume: str) -> str:
        """Start a new orchestrated workflow"""
        workflow_id = f"workflow_{int(time.time())}"
        
        workflow = WorkflowState(
            workflow_id=workflow_id,
            job_url=job_url,
            stage=WorkflowStage.INITIALIZED,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        self.workflows[workflow_id] = workflow
        return workflow_id
    
    def get_workflow_status(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        """Get current workflow status"""
        workflow = self.workflows.get(workflow_id)
        if not workflow:
            return None
            
        return {
            'workflow_id': workflow_id,
            'stage': workflow.stage.value,
            'created_at': workflow.created_at.isoformat(),
            'updated_at': workflow.updated_at.isoformat(),
            'job_details': asdict(workflow.job_details) if workflow.job_details else None,
            'tailored_application': asdict(workflow.tailored_application) if workflow.tailored_application else None,
            'approval_status': workflow.approval_status,
            'error_message': workflow.error_message
        }
    
    def update_workflow_stage(self, workflow_id: str, stage: WorkflowStage, **kwargs):
        """Update workflow stage and additional data"""
        if workflow_id not in self.workflows:
            raise ValueError(f"Workflow {workflow_id} not found")
            
        workflow = self.workflows[workflow_id]
        workflow.stage = stage
        workflow.updated_at = datetime.now()
        
        # Update additional fields
        for key, value in kwargs.items():
            if hasattr(workflow, key):
                setattr(workflow, key, value)
    
    async def execute_job_scraping(self, workflow_id: str) -> JobDetails:
        """Execute job scraping using Browser Use agent"""
        self.update_workflow_stage(workflow_id, WorkflowStage.SCRAPING_JOB)
        
        workflow = self.workflows[workflow_id]
        
        try:
            # Use the improved job scraper agent
            from job_scraper_agent import JobScraperAgent
            scraper = JobScraperAgent(self.browser_use_api_key)
            
            job_details = await scraper.scrape_job_details(workflow.job_url)
            
            self.update_workflow_stage(
                workflow_id, 
                WorkflowStage.JOB_SCRAPED,
                job_details=job_details
            )
            
            return job_details
            
        except Exception as e:
            self.update_workflow_stage(
                workflow_id,
                WorkflowStage.FAILED,
                error_message=f"Job scraping failed: {str(e)}"
            )
            raise
    
    async def execute_application_tailoring(self, workflow_id: str, user_resume: str) -> TailoredApplication:
        """Execute application tailoring using Claude AI"""
        self.update_workflow_stage(workflow_id, WorkflowStage.TAILORING_APPLICATION)
        
        workflow = self.workflows[workflow_id]
        if not workflow.job_details:
            raise ValueError("Job details required for tailoring")
        
        try:
            from application_tailor_agent import ApplicationTailorAgent
            tailor = ApplicationTailorAgent(self.claude_api_key)
            
            tailored_app = await tailor.tailor_application(
                job_details=workflow.job_details,
                user_resume=user_resume
            )
            
            self.update_workflow_stage(
                workflow_id,
                WorkflowStage.APPLICATION_TAILORED,
                tailored_application=tailored_app
            )
            
            return tailored_app
            
        except Exception as e:
            self.update_workflow_stage(
                workflow_id,
                WorkflowStage.FAILED,
                error_message=f"Application tailoring failed: {str(e)}"
            )
            raise
    
    def submit_for_review(self, workflow_id: str) -> Dict[str, Any]:
        """Submit tailored application for human review"""
        workflow = self.workflows[workflow_id]
        if not workflow.tailored_application:
            raise ValueError("Tailored application required for review")
        
        self.update_workflow_stage(workflow_id, WorkflowStage.AWAITING_REVIEW)
        
        return {
            'workflow_id': workflow_id,
            'job_details': asdict(workflow.job_details),
            'tailored_application': asdict(workflow.tailored_application),
            'review_required': True
        }
    
    def update_application_content(self, workflow_id: str, cover_letter: str, application_message: str) -> bool:
        """Update the tailored application content with user edits"""
        workflow = self.workflows[workflow_id]
        
        if not workflow.tailored_application:
            raise ValueError("No tailored application exists to update")
        
        # Update the content while preserving other fields
        workflow.tailored_application.cover_letter = cover_letter
        workflow.tailored_application.application_message = application_message
        
        print(f"✅ Updated application content for workflow {workflow_id}")
        print(f"📝 Cover letter length: {len(cover_letter)} chars")
        print(f"💬 Application message length: {len(application_message)} chars")
        
        return True
    
    def process_user_approval(self, workflow_id: str, approved: bool, feedback: str = "") -> bool:
        """Process user approval/rejection of tailored application"""
        workflow = self.workflows[workflow_id]
        
        if approved:
            self.update_workflow_stage(
                workflow_id,
                WorkflowStage.APPROVED,
                approval_status=True,
                user_feedback=feedback
            )
        else:
            self.update_workflow_stage(
                workflow_id,
                WorkflowStage.APPLICATION_TAILORED,  # Back to tailoring for revisions
                approval_status=False,
                user_feedback=feedback
            )
        
        return approved
    
    async def execute_final_application(self, workflow_id: str) -> Dict[str, Any]:
        """Execute final application submission to YC"""
        self.update_workflow_stage(workflow_id, WorkflowStage.APPLYING)
        
        workflow = self.workflows[workflow_id]
        if not workflow.approval_status:
            raise ValueError("Application must be approved before submission")
        
        try:
            from application_submission_agent import ApplicationSubmissionAgent
            submitter = ApplicationSubmissionAgent(self.browser_use_api_key)
            
            result = await submitter.submit_application(
                job_url=workflow.job_url,
                job_details=workflow.job_details,
                tailored_application=workflow.tailored_application
            )
            
            self.update_workflow_stage(
                workflow_id,
                WorkflowStage.COMPLETED,
                final_result=result
            )
            
            return result
            
        except Exception as e:
            self.update_workflow_stage(
                workflow_id,
                WorkflowStage.FAILED,
                error_message=f"Application submission failed: {str(e)}"
            )
            raise

# Global orchestrator instance
orchestrator = YCApplicationOrchestrator()

if __name__ == "__main__":
    print("🎭 YC Application Workflow Orchestrator")
    print("=" * 50)
    print("This orchestrator manages the complete workflow:")
    print("1. Job URL → Scraper Agent → Job Details")
    print("2. Job Details + Resume → AI Tailor Agent → Tailored Application")  
    print("3. Human Review → Approval Required")
    print("4. Approved Application → Submission Agent → Applied to YC")
    print()
    print("Use this through the web interface or import as a module.")