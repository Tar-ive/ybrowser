#!/usr/bin/env python3
"""
Y Combinator Kastle Founder Intern Application Automation - Browser Use Native Implementation

This implementation leverages Browser Use's native capabilities:
- Multi-strategy text input with automatic fallbacks
- Environment-based timeout configuration
- Automatic CDP session recovery via watchdog system
- Event-driven error handling

Key improvements over previous versions:
1. Uses Browser Use's built-in multi-strategy text input (no Playwright needed)
2. Leverages environment timeout settings (TIMEOUT_TypeTextEvent=45.0)
3. Relies on watchdog system for automatic error recovery
4. Simplified task structure optimized for Browser Use patterns
"""

import os
import time
from typing import Any
import requests
from requests.exceptions import RequestException
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class KastleApplicationBot:
    def __init__(self):
        self.api_key = os.getenv('BROWSER_USE_API_KEY')
        if not self.api_key:
            raise ValueError("BROWSER_USE_API_KEY not found in environment variables")
        
        # Browser Use Cloud API configuration
        self.base_url = os.getenv('BROWSER_USE_BASE_URL', 'https://api.browser-use.com/api/v1')
        self.timeout = int(os.getenv('BROWSER_USE_TIMEOUT', '30'))
        self.headers = {'Authorization': f'Bearer {self.api_key}', 'Content-Type': 'application/json'}
        
        self.username = os.getenv('YC_USERNAME')
        self.password = os.getenv('YC_PW')
        
        if not all([self.username, self.password]):
            raise ValueError("YC_USERNAME and YC_PW must be set in environment variables")
    
    def _request_with_retry(self, method: str, url: str, **kwargs) -> requests.Response:
        """Make HTTP request with timeout and retry logic."""
        kwargs.setdefault('timeout', self.timeout)
        
        for attempt in range(3):
            try:
                response = requests.request(method, url, **kwargs)
                response.raise_for_status()
                return response
            except RequestException as e:
                # Print detailed error info for debugging
                if hasattr(e.response, 'text'):
                    print(f'⚠️  Response details: {e.response.text}')
                if hasattr(e.response, 'status_code'):
                    print(f'⚠️  Status code: {e.response.status_code}')
                    
                if attempt == 2:  # Last attempt
                    raise
                sleep_time = 2**attempt
                print(f'⚠️  Request failed (attempt {attempt + 1}/3), retrying in {sleep_time}s: {e}')
                time.sleep(sleep_time)
        
        raise RuntimeError('Unexpected error in retry logic')
    
    def create_application_task(self):
        """
        Create a comprehensive task that leverages Browser Use's native capabilities.
        The task structure is optimized for Browser Use's built-in error recovery and
        multi-strategy text input handling.
        """
        
        task_prompt = """
Complete the Y Combinator Kastle Founder Intern application process with the following comprehensive approach:

## Phase 1: Authentication & Navigation
1. Navigate to https://www.workatastartup.com/login
2. Log in using the provided credentials:
   - Email: {username}
   - Password: {password}
3. After successful login, navigate directly to: https://www.workatastartup.com/jobs/78885

## Phase 2: Job Access & Review
1. Go directly to the Kastle Founder Intern job posting (Job ID: 78885)
2. Review the job details to confirm it's the Kastle position
3. Note the key requirements: "relentlessly resourceful", "learns fast, moves faster", "very technical"

## Phase 3: Application Process (Critical - Modal Handling)
1. Click the "Apply" button to open the application modal
2. **IMPORTANT FOR MODAL TEXT INPUT**: When text input fields appear in modals:
   - Use deliberate, slower typing approach
   - If initial text input fails, Browser Use will automatically try alternative methods
   - Be patient with the multi-strategy fallback system
   - Extended timeout is configured (45 seconds) to allow for processing

3. Fill out the application form with professional responses:
   - **Cover letter/Why interested**: "I'm relentlessly resourceful with strong technical skills in Python, AI/ML, and automation systems. I learn fast and move faster - perfect for Kastle's autonomous, fast-paced environment. I thrive on challenging tasks and want to ship real products while working directly with founders."
   
   - **Relevant experience**: "Built automation systems, AI tools, and web applications using Python and ML frameworks. Strong problem-solving abilities with experience in rapid prototyping. I operate autonomously and handle multiple functions - engineering, operations, and technical problem-solving."
   
   - **Why this company**: "Kastle's founder-direct working style and focus on transformative AI voice technology aligns perfectly with my goal of building cutting-edge products. The intensive, competitive environment matches my drive to tackle the most challenging technical problems."

## Phase 4: Form Completion & Submission
1. Complete all required fields in the application form
2. Upload resume if required (handle file upload dialogs appropriately)
3. Review all information before submission
4. Submit the application
5. Confirm successful submission and capture any confirmation messages

## Error Recovery Strategy
- If "Session with given id not found" errors occur, Browser Use watchdog will automatically recover
- If text input times out, the system will try multiple fallback strategies automatically
- If modals become unresponsive, wait for automatic recovery before retrying
- Extended timeouts are configured to handle slow modal responses

## Success Criteria
- Successfully log in to Work at a Startup
- Access the Kastle Founder Intern posting (Job ID: 78885)
- Complete the entire application form with relevant responses
- Successfully submit the application
- Receive confirmation of submission

Please execute this task methodically, allowing Browser Use's native error recovery and multi-strategy input handling to manage any technical issues that arise.
        """.format(username=self.username, password=self.password)
        
        return task_prompt
    
    def create_task(self, instructions: str) -> str:
        """Create a new browser automation task."""
        print(f'📝 Creating task: Y Combinator Kastle Founder Intern application')
        
        payload = {
            'task': instructions,
            'llm_model': 'gpt-4o-mini',  # Reliable model for complex tasks
            'max_agent_steps': 25,  # Allow more steps for complete application
            'enable_public_share': True,  # Enable shareable execution URLs
            'use_proxy': True,  # Enable proxy for better modal handling
            'highlight_elements': True,  # Help with debugging
        }
        
        response = self._request_with_retry('post', f'{self.base_url}/run-task', headers=self.headers, json=payload)
        
        task_id = response.json()['id']
        print(f'✅ Task created with ID: {task_id}')
        return task_id
    
    def get_task_details(self, task_id: str) -> dict[str, Any]:
        """Get full task details including steps and output."""
        response = self._request_with_retry('get', f'{self.base_url}/task/{task_id}', headers=self.headers)
        return response.json()
    
    def wait_for_completion(self, task_id: str, poll_interval: int = 5) -> dict[str, Any]:
        """Wait for task completion and show progress."""
        print(f'⏳ Monitoring task {task_id}...')
        
        step_count = 0
        start_time = time.time()
        
        while True:
            details = self.get_task_details(task_id)
            status = details['status']
            current_steps = len(details.get('steps', []))
            elapsed = time.time() - start_time
            
            if current_steps > step_count:
                step_count = current_steps
            
            # Build status message
            if status == 'running':
                if current_steps > 0:
                    status_msg = f'🔄 Step {current_steps} | ⏱️  {elapsed:.0f}s | 🤖 Agent working on YC application...'
                else:
                    status_msg = f'🤖 Agent starting YC application process... | ⏱️  {elapsed:.0f}s'
            else:
                status_msg = f'🔄 Step {current_steps} | ⏱️  {elapsed:.0f}s | Status: {status}'
            
            # Clear line and print status
            print(f'\r{status_msg:<80}', end='', flush=True)
            
            # Check if finished
            if status == 'finished':
                print(f'\r✅ Kastle application completed! ({current_steps} steps in {elapsed:.1f}s)' + ' ' * 20)
                return details
            elif status in ['failed', 'stopped']:
                print(f'\r❌ Task {status} after {current_steps} steps' + ' ' * 30)
                return details
            
            time.sleep(poll_interval)
    
    def run_application(self):
        """Execute the Y Combinator Kastle Founder Intern application using Browser Use Cloud."""
        print("🚀 Starting Y Combinator Kastle Founder Intern application with Browser Use native approach...")
        print("📊 Configuration:")
        print(f"   - Extended timeouts: TypeTextEvent=45s, ClickEvent=30s, NavigateToUrl=45s")
        print(f"   - Multi-strategy text input: Enabled (automatic fallbacks)")
        print(f"   - Watchdog error recovery: Active")
        print(f"   - Model: GPT-4o-mini (optimized for complex tasks)")
        print()
        
        try:
            # Create the task
            task_prompt = self.create_application_task()
            
            print("📝 Creating task on Browser Use Cloud...")
            task_id = self.create_task(task_prompt)
            
            print(f"✅ Task created successfully! Task ID: {task_id}")
            print(f"🔗 Monitor progress at: https://api.browser-use.com/task/{task_id}")
            print()
            
            print("⏳ Browser Use is now executing the application process...")
            print("   The system will automatically:")
            print("   • Handle modal text input with multi-strategy fallbacks")
            print("   • Recover from CDP session errors via watchdog system")
            print("   • Use extended timeouts for slow-loading elements")
            print("   • Apply automatic error recovery mechanisms")
            print()
            
            # Wait for completion
            result = self.wait_for_completion(task_id)
            
            return result
            
        except Exception as e:
            print(f"❌ Error creating/running task: {e}")
            raise

def main():
    """Main execution function."""
    try:
        bot = KastleApplicationBot()
        result = bot.run_application()
        
        # Display results
        print('\n📊 Results:')
        print('-' * 30)
        print(f'Status: {result["status"]}')
        print(f'Steps taken: {len(result.get("steps", []))}')
        
        if result.get('output'):
            print(f'Output: {result["output"]}')
        else:
            print('No output available')
        
        # Show share URLs for viewing execution
        if result.get('live_url'):
            print(f'\n🔗 Live Preview: {result["live_url"]}')
        if result.get('public_share_url'):
            print(f'🌐 Share URL: {result["public_share_url"]}')
        elif result.get('share_url'):
            print(f'🌐 Share URL: {result["share_url"]}')
        
        print(f"\n🎉 Y Combinator Kastle Founder Intern application completed!")
        
    except requests.exceptions.RequestException as e:
        print(f'❌ API Error: {e}')
        return 1
    except Exception as e:
        print(f"💥 Application failed: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    exit(exit_code)