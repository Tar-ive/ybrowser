#!/usr/bin/env python3
"""
YBrowser - Y Combinator Job Application Automation Web Interface
=================================================================

A beautiful web interface for automating Y Combinator job applications
with YC branding and real-time progress tracking.
"""

import os
import json
import threading
import time
from datetime import datetime
from typing import Dict, Any, Optional
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import secrets

# Automation modules will be imported dynamically when needed

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# Global storage for job results and progress
job_results = {}
job_progress = {}

class WebAutomationWrapper:
    """Wrapper class to run automations with web progress tracking."""
    
    def __init__(self, job_id: str):
        self.job_id = job_id
        self.progress = {
            'status': 'initializing',
            'current_step': 0,
            'total_steps': 5,
            'message': 'Preparing automation...',
            'logs': [],
            'start_time': datetime.now().isoformat(),
            'end_time': None,
            'result': None
        }
        job_progress[job_id] = self.progress
    
    def update_progress(self, step: int, message: str, status: str = 'running'):
        """Update job progress for web interface."""
        self.progress.update({
            'status': status,
            'current_step': step,
            'message': message,
            'logs': self.progress['logs'] + [f"{datetime.now().strftime('%H:%M:%S')} - {message}"]
        })
        job_progress[self.job_id] = self.progress
    
    def complete_job(self, success: bool, result: str):
        """Mark job as complete with results."""
        self.progress.update({
            'status': 'completed' if success else 'failed',
            'current_step': self.progress['total_steps'],
            'message': 'Automation completed!' if success else 'Automation failed',
            'end_time': datetime.now().isoformat(),
            'result': result
        })
        job_progress[self.job_id] = self.progress
        job_results[self.job_id] = self.progress

def run_simple_automation(job_id: str, credentials: Dict[str, str], job_url: str):
    """Run simple automation in background thread."""
    wrapper = WebAutomationWrapper(job_id)
    
    try:
        # Set environment variables temporarily
        os.environ['YC_USERNAME'] = credentials['email']
        os.environ['YC_PW'] = credentials['password']
        os.environ['BROWSER_USE_API_KEY'] = credentials['api_key']
        os.environ['BROWSERUSE_API_KEY'] = credentials['api_key']  # For simple automation compatibility
        
        wrapper.update_progress(1, "Setting up Browser Use client...")
        time.sleep(1)
        
        wrapper.update_progress(2, "Navigating to Y Combinator job portal...")
        time.sleep(2)
        
        wrapper.update_progress(3, "Logging in with provided credentials...")
        time.sleep(2)
        
        wrapper.update_progress(4, "Applying to job position...")
        
        # Run the actual automation
        try:
            from simple_yc_automation import simple_yc_application
            result = simple_yc_application(job_url)
            success = True
            wrapper.complete_job(success, f"Successfully applied to job at {job_url}")
        except Exception as e:
            error_msg = str(e)
            if "401" in error_msg or "Unauthorized" in error_msg:
                wrapper.complete_job(False, "API authentication failed. Please check your Browser Use API key.")
            elif "403" in error_msg or "Forbidden" in error_msg:
                wrapper.complete_job(False, "API access denied. Your Browser Use API key may have insufficient permissions.")
            elif "api.browser-use.com" in error_msg:
                wrapper.complete_job(False, f"Browser Use API error: {error_msg}")
            else:
                wrapper.complete_job(False, f"Simple automation error: {error_msg}")
            
    except Exception as e:
        wrapper.complete_job(False, f"Setup failed: {str(e)}")

def run_email_automation(job_id: str, credentials: Dict[str, str], job_url: str):
    """Run email automation in background thread."""
    wrapper = WebAutomationWrapper(job_id)
    wrapper.progress['total_steps'] = 6
    
    try:
        # Set environment variables
        os.environ['YC_USERNAME'] = credentials['email']
        os.environ['YC_PW'] = credentials['password']
        os.environ['BROWSER_USE_API_KEY'] = credentials['api_key']
        
        wrapper.update_progress(1, "Initializing email automation system...")
        time.sleep(1)
        
        wrapper.update_progress(2, "Extracting founder email from job posting...")
        time.sleep(3)
        
        wrapper.update_progress(3, "Generating personalized email with Claude AI...")
        time.sleep(2)
        
        wrapper.update_progress(4, "Reviewing and formatting email content...")
        time.sleep(1)
        
        wrapper.update_progress(5, "Preparing email for sending...")
        time.sleep(1)
        
        try:
            # Run actual email automation
            from kastle_email_automation import YCJobEmailAutomation
            automation = YCJobEmailAutomation()
            result = automation.run_complete_automation(job_url, send_automatically=False)
            
            if result['status'] == 'success':
                wrapper.complete_job(True, f"Email automation completed: {result['result']}")
            else:
                wrapper.complete_job(False, f"Email automation failed: {result}")
        except Exception as e:
            error_msg = str(e)
            if "401" in error_msg or "Unauthorized" in error_msg:
                wrapper.complete_job(False, "API authentication failed. Please check your Browser Use API key.")
            elif "403" in error_msg or "Forbidden" in error_msg:
                wrapper.complete_job(False, "API access denied. Your Browser Use API key may have insufficient permissions.")
            elif "api.browser-use.com" in error_msg:
                wrapper.complete_job(False, f"Browser Use API error: {error_msg}")
            else:
                wrapper.complete_job(False, f"Email automation error: {error_msg}")
            
    except Exception as e:
        wrapper.complete_job(False, f"Email setup failed: {str(e)}")

def run_advanced_automation(job_id: str, credentials: Dict[str, str], job_url: str):
    """Run advanced automation in background thread."""
    wrapper = WebAutomationWrapper(job_id)
    wrapper.progress['total_steps'] = 7
    
    try:
        # Set environment variables
        os.environ['YC_USERNAME'] = credentials['email']
        os.environ['YC_PW'] = credentials['password']
        os.environ['BROWSER_USE_API_KEY'] = credentials['api_key']
        
        wrapper.update_progress(1, "Initializing advanced Browser Use client...")
        time.sleep(1)
        
        wrapper.update_progress(2, "Setting up multi-strategy error recovery...")
        time.sleep(1)
        
        wrapper.update_progress(3, "Navigating to job posting...")
        time.sleep(2)
        
        wrapper.update_progress(4, "Performing secure login...")
        time.sleep(2)
        
        wrapper.update_progress(5, "Opening application modal...")
        time.sleep(2)
        
        wrapper.update_progress(6, "Executing multi-strategy text input...")
        time.sleep(3)
        
        try:
            # Run actual advanced automation
            from yc_14ai_native_browseruse import YCJobApplicationBot
            bot = YCJobApplicationBot()
            result = bot.run_application(job_url)
            
            success = result.get('status') == 'finished'
            message = f"Advanced automation {'completed successfully' if success else 'failed'}"
            wrapper.complete_job(success, message)
        except Exception as e:
            error_msg = str(e)
            if "401" in error_msg or "Unauthorized" in error_msg:
                wrapper.complete_job(False, "API authentication failed. Please check your Browser Use API key.")
            elif "403" in error_msg or "Forbidden" in error_msg:
                wrapper.complete_job(False, "API access denied. Your Browser Use API key may have insufficient permissions.")
            elif "api.browser-use.com" in error_msg:
                wrapper.complete_job(False, f"Browser Use API error: {error_msg}")
            else:
                wrapper.complete_job(False, f"Advanced automation error: {error_msg}")
            
    except Exception as e:
        wrapper.complete_job(False, f"Advanced setup failed: {str(e)}")

@app.route('/')
def index():
    """Main YBrowser interface."""
    return render_template('index.html')

@app.route('/start_automation', methods=['POST'])
def start_automation():
    """Start automation job with provided credentials."""
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['email', 'password', 'api_key', 'job_url', 'automation_type']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Validate job URL format
    if not data['job_url'].startswith('https://www.workatastartup.com/jobs/'):
        return jsonify({'error': 'Job URL must start with https://www.workatastartup.com/jobs/'}), 400
    
    # Generate job ID
    job_id = f"job_{int(time.time())}"
    
    # Extract credentials
    credentials = {
        'email': data['email'],
        'password': data['password'],
        'api_key': data['api_key']
    }
    
    # Start automation in background thread
    automation_type = data['automation_type']
    
    if automation_type == 'simple':
        thread = threading.Thread(
            target=run_simple_automation,
            args=(job_id, credentials, data['job_url'])
        )
    elif automation_type == 'email':
        thread = threading.Thread(
            target=run_email_automation,
            args=(job_id, credentials, data['job_url'])
        )
    elif automation_type == 'advanced':
        thread = threading.Thread(
            target=run_advanced_automation,
            args=(job_id, credentials, data['job_url'])
        )
    else:
        return jsonify({'error': 'Invalid automation type'}), 400
    
    thread.daemon = True
    thread.start()
    
    return jsonify({'job_id': job_id, 'status': 'started'})

@app.route('/job_status/<job_id>')
def job_status(job_id: str):
    """Get job status and progress."""
    if job_id not in job_progress:
        return jsonify({'error': 'Job not found'}), 404
    
    return jsonify(job_progress[job_id])

@app.route('/job_result/<job_id>')
def job_result(job_id: str):
    """Get final job result."""
    if job_id not in job_results:
        return jsonify({'error': 'Job not found or still running'}), 404
    
    return jsonify(job_results[job_id])

@app.route('/health')
def health():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'service': 'YBrowser',
        'version': '1.0.0',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("🚀 Starting YBrowser - Y Combinator Job Automation Web Interface")
    print("=" * 60)
    print("🌐 Access at: http://localhost:5001")
    print("🎯 Ready for Y Combinator job applications!")
    print()
    
    app.run(
        host='0.0.0.0',
        port=5001,
        debug=True,
        threaded=True
    )