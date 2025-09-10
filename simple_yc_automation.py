#!/usr/bin/env python3
"""
Simple YC Application - Minimal Token Usage
Just login with tarive22@gmail.com and apply to companies
"""

import os
from dotenv import load_dotenv
from yc_job_extractor import get_job_info

load_dotenv()

# Fixed credentials
YC_EMAIL = "tarive22@gmail.com" 
YC_PASSWORD = os.getenv('YC_PASSWORD')  # Set this in your .env file

BROWSERUSE_API_KEY = os.getenv('BROWSERUSE_API_KEY')

if not all([BROWSERUSE_API_KEY, YC_PASSWORD]):
    print("❌ Missing credentials!")
    print("Required in .env file:")
    print("  BROWSERUSE_API_KEY=your_key")
    print("  YC_PASSWORD=your_password")
    exit(1)

try:
    from browser_use_sdk import BrowserUse
except ImportError:
    print("❌ Run: source yc_env/bin/activate")
    exit(1)

def simple_yc_application(job_url: str = "https://www.workatastartup.com/jobs/78885"):
    """Simple YC login and application - minimal workflow"""
    
    client = BrowserUse(api_key=BROWSERUSE_API_KEY)
    
    # Get job information dynamically
    job_info = get_job_info(job_url)
    
    # Dynamic prompt based on job URL
    simple_prompt = f"""
{job_info['automation_prompt']}

CREDENTIALS:
- Email: {YC_EMAIL}
- Password: {YC_PASSWORD}

Use the proven navigation flow - be patient with modal text input.
    """
    
    print(f"🚀 Y Combinator Job Application")
    print(f"📧 Email: {YC_EMAIL}")
    print(f"🎯 Job URL: {job_url}")
    print(f"🆔 Job ID: {job_info['job_id']}")
    print()
    
    try:
        # Create minimal task
        task = client.tasks.create_task(
            task=simple_prompt,
            llm="claude-sonnet-4-20250514",  # Use successful 14.ai model
            start_url="https://www.workatastartup.com/jobs",  # Start with jobs page (proven pattern)
            max_steps=20,  # Allow more steps for login + application
            thinking=False,  # Save tokens
            vision=True,
            highlight_elements=False  # Save tokens
        )
        
        print(f"✅ Task created: {task.id}")
        print(f"⏰ Running simple workflow...")
        
        # Monitor briefly
        for step in task.stream():
            print(f"  • {step.description}")
        
        result = task.complete()
        
        print(f"\n🎯 Result: {result.status}")
        print(f"📊 Steps: {len(result.steps)}")
        
        if result.status == 'finished':
            print("🎉 SUCCESS! Applications submitted")
        else:
            print(f"⚠️ Status: {result.status}")
            
        return result.status == 'finished'
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == "__main__":
    import sys
    
    # Get job URL from command line or use default
    job_url = sys.argv[1] if len(sys.argv) > 1 else "https://www.workatastartup.com/jobs/78885"
    job_info = get_job_info(job_url)
    
    print("🎯 Y Combinator Job Application Tool")
    print("=" * 40)
    print(f"Email: {YC_EMAIL} (fixed)")
    print(f"Job URL: {job_url}")
    print(f"Job ID: {job_info['job_id']}")
    print("Workflow: Login → Apply Directly")
    print()
    
    confirm = input("Start application? (y/N): ").strip().lower()
    
    if confirm in ['y', 'yes']:
        success = simple_yc_application(job_url)
        
        if success:
            print("\n🎉 Job application completed successfully!")
        else:
            print("\n❌ Application failed - check logs")
    else:
        print("❌ Cancelled")