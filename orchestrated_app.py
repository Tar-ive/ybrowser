#!/usr/bin/env python3
"""
YBrowser - Orchestrated YC Application Workflow Web Interface
=============================================================

Complete workflow web interface for the orchestrated YC job application system:
1. Job URL → Scraper Agent → Extract job details  
2. Job Data + User Resume → AI Tailor Agent → Customized application
3. Human Review → Approval required for final application
4. Approved Application → Application Agent → Submit to YC
"""

import os
import json
import threading
import time
import asyncio
from datetime import datetime
from typing import Dict, Any, Optional
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import secrets

# Import our orchestrated workflow system
from workflow_orchestrator import orchestrator, WorkflowStage

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# Global storage for active workflows
active_workflows = {}

def run_orchestrated_workflow(workflow_id: str, job_url: str, user_resume: str):
    """Run the complete orchestrated workflow in background thread"""
    
    try:
        async def workflow_executor():
            try:
                # Step 1: Scrape job details
                print(f"🔍 Starting job scraping for workflow {workflow_id}")
                job_details = await orchestrator.execute_job_scraping(workflow_id)
                
                # Step 2: Tailor application
                print(f"🎨 Starting application tailoring for workflow {workflow_id}")
                tailored_app = await orchestrator.execute_application_tailoring(workflow_id, user_resume)
                
                # Step 3: Submit for human review
                print(f"👁️ Submitting for human review: workflow {workflow_id}")
                review_data = orchestrator.submit_for_review(workflow_id)
                
                print(f"✅ Workflow {workflow_id} ready for human review")
                return review_data
                
            except Exception as e:
                print(f"❌ Workflow {workflow_id} failed: {e}")
                orchestrator.update_workflow_stage(workflow_id, WorkflowStage.FAILED, error_message=str(e))
                raise
        
        # Run the async workflow
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(workflow_executor())
        loop.close()
        
    except Exception as e:
        print(f"❌ Workflow executor failed: {e}")

def run_final_submission(workflow_id: str):
    """Run final application submission in background thread"""
    
    try:
        async def submission_executor():
            try:
                print(f"🚀 Starting final submission for workflow {workflow_id}")
                result = await orchestrator.execute_final_application(workflow_id)
                print(f"✅ Final submission completed for workflow {workflow_id}")
                return result
                
            except Exception as e:
                print(f"❌ Final submission failed for workflow {workflow_id}: {e}")
                orchestrator.update_workflow_stage(workflow_id, WorkflowStage.FAILED, error_message=str(e))
                raise
        
        # Run the async submission
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(submission_executor())
        loop.close()
        
    except Exception as e:
        print(f"❌ Submission executor failed: {e}")

@app.route('/')
def index():
    """Main orchestrated workflow interface"""
    return render_template('orchestrated_index.html')

@app.route('/start_orchestrated_workflow', methods=['POST'])
def start_orchestrated_workflow():
    """Start the complete orchestrated workflow"""
    data = request.get_json()
    
    # Validate required fields (only job_url and user_resume now, credentials come from .env)
    required_fields = ['job_url', 'user_resume']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Get credentials from environment variables (should be pre-loaded from .env)
    yc_username = os.getenv('YC_USERNAME')
    yc_password = os.getenv('YC_PW') or os.getenv('YC_PASSWORD')  # Support both YC_PW and YC_PASSWORD
    browser_use_api_key = os.getenv('BROWSER_USE_API_KEY') or os.getenv('BROWSERUSE_API_KEY')  # Support both variants
    anthropic_api_key = os.getenv('ANTHROPIC_API_KEY')
    
    # Validate that environment variables are set
    if not yc_username:
        return jsonify({'error': 'YC_USERNAME not found in environment variables'}), 400
    if not yc_password:
        return jsonify({'error': 'YC_PW/YC_PASSWORD not found in environment variables'}), 400
    if not browser_use_api_key:
        return jsonify({'error': 'BROWSER_USE_API_KEY not found in environment variables'}), 400
    if not anthropic_api_key:
        return jsonify({'error': 'ANTHROPIC_API_KEY not found in environment variables'}), 400
    
    # Validate API key formats
    if not anthropic_api_key.startswith('sk-ant-'):
        return jsonify({'error': 'Invalid Claude API key format in environment. Must start with sk-ant-'}), 400
    
    # Validate Browser Use API key format (without creating test tasks)
    try:
        from browser_use_sdk import BrowserUse
        test_client = BrowserUse(api_key=browser_use_api_key)
        print("✅ Browser Use API key format validated")
    except Exception as e:
        return jsonify({'error': f'Browser Use client initialization failed: {str(e)}'}), 400
    
    # Validate job URL format
    if not data['job_url'].startswith('https://www.workatastartup.com/jobs/'):
        return jsonify({'error': 'Job URL must start with https://www.workatastartup.com/jobs/'}), 400
    
    # Environment variables are already set from .env file, but ensure they're current
    os.environ['YC_USERNAME'] = yc_username
    os.environ['YC_PW'] = yc_password
    os.environ['BROWSER_USE_API_KEY'] = browser_use_api_key
    os.environ['ANTHROPIC_API_KEY'] = anthropic_api_key
    
    # Start the orchestrated workflow
    try:
        workflow_id = orchestrator.start_workflow(data['job_url'], data['user_resume'])
        
        # Start workflow in background thread
        thread = threading.Thread(
            target=run_orchestrated_workflow,
            args=(workflow_id, data['job_url'], data['user_resume'])
        )
        thread.daemon = True
        thread.start()
        
        active_workflows[workflow_id] = {
            'started_at': datetime.now().isoformat(),
            'job_url': data['job_url']
        }
        
        return jsonify({
            'workflow_id': workflow_id,
            'status': 'started',
            'message': 'Orchestrated workflow started successfully'
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to start workflow: {str(e)}'}), 500

@app.route('/workflow_status/<workflow_id>')
def workflow_status(workflow_id: str):
    """Get current workflow status"""
    status = orchestrator.get_workflow_status(workflow_id)
    
    if not status:
        return jsonify({'error': 'Workflow not found'}), 404
    
    return jsonify(status)

@app.route('/review_application/<workflow_id>')
def review_application(workflow_id: str):
    """Get application details for human review"""
    workflow = orchestrator.workflows.get(workflow_id)
    
    if not workflow:
        return jsonify({'error': 'Workflow not found'}), 404
    
    if workflow.stage != WorkflowStage.AWAITING_REVIEW:
        return jsonify({'error': 'Workflow not ready for review'}), 400
    
    return jsonify({
        'workflow_id': workflow_id,
        'job_details': {
            'company': workflow.job_details.company,
            'position': workflow.job_details.position,
            'location': workflow.job_details.location,
            'compensation': workflow.job_details.compensation,
            'requirements': workflow.job_details.requirements,
            'company_description': workflow.job_details.company_description
        },
        'tailored_application': {
            'cover_letter': workflow.tailored_application.cover_letter,
            'application_message': workflow.tailored_application.application_message,
            'key_achievements': workflow.tailored_application.key_achievements,
            'relevant_experience': workflow.tailored_application.relevant_experience,
            'why_this_company': workflow.tailored_application.why_this_company,
            'why_this_role': workflow.tailored_application.why_this_role,
            'ai_confidence_score': workflow.tailored_application.ai_confidence_score,
            'reasoning': workflow.tailored_application.reasoning
        }
    })

@app.route('/update_application_content', methods=['POST'])
def update_application_content():
    """Update the cover letter and application message with user edits"""
    data = request.get_json()
    
    workflow_id = data.get('workflow_id')
    cover_letter = data.get('cover_letter')
    application_message = data.get('application_message')
    
    if not workflow_id:
        return jsonify({'error': 'Missing workflow_id'}), 400
    
    if not cover_letter or not application_message:
        return jsonify({'error': 'Missing cover_letter or application_message'}), 400
    
    try:
        # Update the tailored application content with user edits
        result = orchestrator.update_application_content(
            workflow_id, 
            cover_letter, 
            application_message
        )
        
        return jsonify({
            'status': 'success',
            'message': 'Application content updated successfully',
            'workflow_id': workflow_id
        })
        
    except Exception as e:
        return jsonify({'error': f'Failed to update content: {str(e)}'}), 500

@app.route('/approve_application', methods=['POST'])
def approve_application():
    """Process user approval of tailored application"""
    data = request.get_json()
    
    workflow_id = data.get('workflow_id')
    approved = data.get('approved', False)
    feedback = data.get('feedback', '')
    
    if not workflow_id:
        return jsonify({'error': 'Missing workflow_id'}), 400
    
    try:
        result = orchestrator.process_user_approval(workflow_id, approved, feedback)
        
        if approved:
            # Start final submission in background
            thread = threading.Thread(
                target=run_final_submission,
                args=(workflow_id,)
            )
            thread.daemon = True
            thread.start()
            
            return jsonify({
                'status': 'approved',
                'message': 'Application approved and submission started',
                'workflow_id': workflow_id
            })
        else:
            return jsonify({
                'status': 'rejected',
                'message': 'Application rejected, awaiting revisions',
                'feedback': feedback
            })
            
    except Exception as e:
        return jsonify({'error': f'Failed to process approval: {str(e)}'}), 500

@app.route('/final_result/<workflow_id>')
def final_result(workflow_id: str):
    """Get final workflow result"""
    workflow = orchestrator.workflows.get(workflow_id)
    
    if not workflow:
        return jsonify({'error': 'Workflow not found'}), 404
    
    if workflow.stage not in [WorkflowStage.COMPLETED, WorkflowStage.FAILED]:
        return jsonify({'error': 'Workflow not yet completed'}), 400
    
    return jsonify({
        'workflow_id': workflow_id,
        'stage': workflow.stage.value,
        'job_details': {
            'company': workflow.job_details.company if workflow.job_details else None,
            'position': workflow.job_details.position if workflow.job_details else None
        },
        'final_result': workflow.final_result,
        'error_message': workflow.error_message,
        'completed_at': workflow.updated_at.isoformat()
    })

@app.route('/active_workflows')
def list_active_workflows():
    """List all active workflows"""
    workflows = []
    
    for workflow_id, workflow_state in orchestrator.workflows.items():
        workflows.append({
            'workflow_id': workflow_id,
            'stage': workflow_state.stage.value,
            'job_url': workflow_state.job_url,
            'created_at': workflow_state.created_at.isoformat(),
            'updated_at': workflow_state.updated_at.isoformat(),
            'company': workflow_state.job_details.company if workflow_state.job_details else None,
            'position': workflow_state.job_details.position if workflow_state.job_details else None
        })
    
    return jsonify({'workflows': workflows})

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'YBrowser Orchestrated',
        'version': '2.0.0',
        'active_workflows': len(orchestrator.workflows),
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("🎭 Starting YBrowser - Orchestrated YC Application Workflow")
    print("=" * 65)
    print("🌐 Access at: http://localhost:5002")
    print("🎯 Complete workflow: Scrape → Tailor → Review → Apply")
    print()
    
    app.run(
        host='0.0.0.0',
        port=5002,
        debug=True,
        threaded=True
    )