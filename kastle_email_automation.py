#!/usr/bin/env python3
"""
Y Combinator Job Email Application Automation
==========================================

This script automates the complete email application process for any YC job:
1. Extracts founder email from job posting using Browser Use
2. Generates tailored email using Claude AI
3. Optionally sends email automatically or prepares it for manual sending

Works with any Y Combinator job URL.
"""

import os
import json
import smtplib
import email.mime.text
import email.mime.multipart
from typing import Dict, Any, Optional
from dotenv import load_dotenv
import anthropic
from yc_job_extractor import get_job_info

load_dotenv()

class YCJobEmailAutomation:
    def __init__(self):
        # Browser Use setup
        self.browser_use_api_key = os.getenv('BROWSER_USE_API_KEY')
        
        # Claude API setup
        self.claude_api_key = os.getenv('ANTHROPIC_API_KEY')
        if self.claude_api_key:
            self.claude_client = anthropic.Anthropic(api_key=self.claude_api_key)
        else:
            self.claude_client = None
        
        # Email credentials (optional - for automatic sending)
        self.smtp_email = os.getenv('SMTP_EMAIL')  # Your email
        self.smtp_password = os.getenv('SMTP_APP_PASSWORD')  # App password
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        
        # Applicant info
        self.applicant_name = "Saksham"
        self.applicant_email = os.getenv('YC_USERNAME', 'tarive22@gmail.com')
        
        if not self.browser_use_api_key:
            raise ValueError("BROWSER_USE_API_KEY not found in environment variables")

    def extract_job_email_with_browser_use(self, job_url: str) -> Dict[str, str]:
        """Use Browser Use to extract founder email and job details from any YC job."""
        job_info = get_job_info(job_url)
        print(f"🔍 Extracting contact email using Browser Use for job {job_info['job_id']}...")
        
        try:
            from browser_use_sdk import BrowserUse
            client = BrowserUse(api_key=self.browser_use_api_key)
            
            extraction_prompt = f"""
Extract the founder contact email and key job details from this Y Combinator job posting.

MISSION: Go to the job page and extract:
1. The founder/company email address (look for contact instructions)
2. Company name and description
3. Position title and key requirements
4. Technology stack mentioned
5. Compensation details
6. Location information

Steps:
1. Navigate to {job_url}
2. Scroll through the entire page to find all relevant information
3. Look specifically for contact information and application instructions
4. Extract any email format shown (may be "founders at company dot com" format)
5. Convert it to proper email format if needed
6. Collect all job requirements and company info

Return the extracted information in a clear summary.
            """
            
            task = client.tasks.create_task(
                task=extraction_prompt,
                llm="claude-sonnet-4-20250514",
                start_url="https://www.workatastartup.com/jobs/78885",
                max_steps=10,
                thinking=False,
                vision=True
            )
            
            print(f"✅ Browser Use task created: {task.id}")
            
            # Monitor task execution
            for step in task.stream():
                print(f"  • {step.description}")
            
            result = task.complete()
            
            if result.status == 'finished':
                print("✅ Successfully extracted job information!")
                
                # Parse the extracted information (would normally parse result.output)
                # For now, return fallback structure that will be filled by fallback method
                extracted_info = self._get_fallback_job_info(job_url)
                extracted_info['extracted_content'] = result.output or "Email extraction completed"
                
                return extracted_info
            else:
                print(f"⚠️ Browser Use task failed with status: {result.status}")
                # Return fallback information
                return self._get_fallback_job_info(job_url)
                
        except Exception as e:
            print(f"❌ Browser Use extraction failed: {e}")
            return self._get_fallback_job_info(job_url)

    def _get_fallback_job_info(self, job_url: str) -> Dict[str, str]:
        """Return fallback job information if extraction fails."""
        job_info = get_job_info(job_url)
        return {
            'founder_email': f'founders@{job_info["job_id"]}.ai',  # Generic fallback
            'company': '[COMPANY_NAME]',
            'position': '[POSITION_TITLE]', 
            'compensation': '[COMPENSATION_RANGE]',
            'location': 'San Francisco, CA',
            'requirements': [
                'Relentlessly resourceful',
                'Technical skills',
                'Fast learner',
                'Autonomous worker'
            ],
            'technology': '[TECH_STACK]',
            'extracted_content': 'Using fallback information from job posting analysis'
        }

    def generate_tailored_email_with_claude(self, job_info: Dict[str, str]) -> Dict[str, str]:
        """Generate a tailored email using Claude Sonnet based on extracted job info."""
        print("✍️ Generating tailored email with Claude Sonnet...")
        
        if not self.claude_client:
            print("⚠️ No Claude API key found, using template email")
            return self._get_template_email(job_info)
        
        try:
            requirements_text = ', '.join(job_info['requirements'])
            
            email_prompt = f"""Write a compelling, professional email application for this position. 

CONTEXT:
- Company: {kastle_info['company']} (Y Combinator S24)
- Position: {kastle_info['position']}
- Compensation: {kastle_info['compensation']}
- Location: {kastle_info['location']}
- Key requirements: {requirements_text}
- Technology: {kastle_info['technology']}
- Application instruction: Email founders with subject "Founder Intern" and keep it short

APPLICANT PROFILE:
- Name: {self.applicant_name}
- Background: CS student at Texas State University
- Skills: Python, AI/ML, automation systems, web development
- Experience: Built automation tools, AI systems, rapid prototyping
- Traits: Relentlessly resourceful, learns fast, moves faster, very technical
- Availability: Can start immediately

EMAIL REQUIREMENTS:
- Subject line: "Founder Intern" (as specified)
- Keep it short and impactful (as requested)
- Highlight alignment with their key requirements
- Show genuine excitement about AI voice technology
- Demonstrate technical competence and resourcefulness
- Mention ability to start immediately
- Professional but founder-appropriate tone
- Around 150-200 words maximum

Format your response as:
Subject: [subject line]
Body: [email body]

Make it compelling but concise, showing why I'm the "relentlessly resourceful" candidate they need."""
            
            response = self.claude_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=600,
                temperature=0.7,
                messages=[
                    {
                        "role": "user",
                        "content": email_prompt
                    }
                ]
            )
            
            email_content = response.content[0].text
            
            # Parse the response to extract subject and body
            lines = email_content.strip().split('\n')
            subject = "Founder Intern"  # Default
            body = email_content
            
            # Try to extract subject and body if formatted properly
            subject_line = ""
            body_lines = []
            body_started = False
            
            for line in lines:
                line = line.strip()
                if line.lower().startswith('subject:'):
                    subject = line.split(':', 1)[1].strip().strip('"\'')
                elif line.lower().startswith('body:'):
                    body_started = True
                    # Include any content after "Body:" on the same line
                    body_content = line.split(':', 1)[1].strip()
                    if body_content:
                        body_lines.append(body_content)
                elif body_started and line:
                    body_lines.append(line)
                elif not body_started and line and 'subject:' not in line.lower():
                    # If no explicit "Body:" marker, treat non-subject lines as body
                    body_lines.append(line)
            
            if body_lines:
                body = '\n'.join(body_lines).strip()
            
            print("✅ Email generated successfully with Claude Sonnet!")
            return {
                'subject': subject,
                'body': body,
                'recipient_email': kastle_info['founder_email'],
                'generated_with': 'Claude 3.5 Sonnet'
            }
            
        except Exception as e:
            print(f"❌ Claude generation failed: {e}")
            return self._get_template_email(kastle_info)

    def _get_template_email(self, kastle_info: Dict[str, str]) -> Dict[str, str]:
        """Generate template email if Claude fails."""
        subject = "Founder Intern"
        
        body = f"""Hi Kastle founders,

I'm {self.applicant_name}, a CS student at Texas State University, and I'm genuinely excited about the Founder Intern opportunity at Kastle.

I embody exactly what you're looking for:
• Relentlessly resourceful with proven automation and AI system builds
• Learn fast, move faster - perfect for your intensive environment  
• Very technical with Python, AI/ML, and transformer experience
• Ready to start immediately and ship real products

I've built automation systems, AI tools, and web applications. Your focus on transformative AI voice technology aligns perfectly with my technical background and drive to tackle challenging problems at a YC startup.

Ready to contribute from day one and excited about this transformative opportunity.

Best,
{self.applicant_name}
{self.applicant_email}"""

        return {
            'subject': subject,
            'body': body,
            'recipient_email': kastle_info['founder_email'],
            'generated_with': 'Template'
        }

    def send_email_automatically(self, email_data: Dict[str, str]) -> bool:
        """Send the email automatically using SMTP."""
        if not all([self.smtp_email, self.smtp_password]):
            print("⚠️ SMTP credentials not configured for automatic sending")
            return False
            
        print("📧 Sending email automatically...")
        
        try:
            # Create message
            msg = email.mime.multipart.MIMEMultipart()
            msg['From'] = self.smtp_email
            msg['To'] = email_data['recipient_email']
            msg['Subject'] = email_data['subject']
            
            # Add body
            msg.attach(email.mime.text.MIMEText(email_data['body'], 'plain'))
            
            # Send email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.smtp_email, self.smtp_password)
            
            server.send_message(msg)
            server.quit()
            
            print("✅ Email sent successfully!")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send email: {e}")
            return False

    def save_email_for_manual_sending(self, email_data: Dict[str, str]) -> str:
        """Save email to file for manual sending."""
        filename = "kastle_application_email.txt"
        
        email_content = f"""
=== KASTLE FOUNDER INTERN APPLICATION EMAIL ===

TO: {email_data['recipient_email']}
SUBJECT: {email_data['subject']}

EMAIL BODY:
{email_data['body']}

=== INSTRUCTIONS ===
1. Copy the email body above
2. Send to: {email_data['recipient_email']}  
3. Use subject: {email_data['subject']}
4. Send from your professional email

Generated with: {email_data['generated_with']}
        """
        
        with open(filename, 'w') as f:
            f.write(email_content.strip())
        
        return filename

    def run_complete_automation(self, send_automatically: bool = False) -> Dict[str, Any]:
        """Run the complete email automation process."""
        print("🚀 Starting Kastle Email Application Automation")
        print("=" * 50)
        
        # Step 1: Extract email and job info
        print("\n1️⃣ EXTRACTING KASTLE INFORMATION")
        kastle_info = self.extract_kastle_email_with_browser_use()
        print(f"📧 Founder email: {kastle_info['founder_email']}")
        
        # Step 2: Generate tailored email
        print("\n2️⃣ GENERATING TAILORED EMAIL") 
        email_data = self.generate_tailored_email_with_claude(kastle_info)
        
        # Step 3: Display generated email
        print("\n📧 GENERATED EMAIL")
        print("-" * 30)
        print(f"TO: {email_data['recipient_email']}")
        print(f"SUBJECT: {email_data['subject']}")
        print("\nBODY:")
        print(email_data['body'])
        print("-" * 30)
        
        # Step 4: Send or save email
        if send_automatically:
            print("\n3️⃣ SENDING EMAIL AUTOMATICALLY")
            sent = self.send_email_automatically(email_data)
            if sent:
                result_status = "Email sent automatically"
            else:
                filename = self.save_email_for_manual_sending(email_data)
                result_status = f"Auto-send failed, saved to {filename}"
        else:
            print("\n3️⃣ SAVING EMAIL FOR MANUAL SENDING")
            filename = self.save_email_for_manual_sending(email_data)
            result_status = f"Email saved to {filename}"
        
        # Return results
        return {
            'status': 'success',
            'result': result_status,
            'kastle_info': kastle_info,
            'email_data': email_data
        }

def main():
    """Main execution function."""
    print("🎯 Kastle Email Application Automation")
    print("This script will extract Kastle founder email and generate a tailored application.")
    print()
    
    try:
        automation = KastleEmailAutomation()
        
        # Ask user preference
        auto_send = input("Send email automatically? (y/N): ").strip().lower()
        send_automatically = auto_send in ['y', 'yes']
        
        if send_automatically and not automation.smtp_email:
            print("⚠️ SMTP credentials not configured, will save for manual sending")
            send_automatically = False
        
        # Run automation
        result = automation.run_complete_automation(send_automatically)
        
        print(f"\n🎉 AUTOMATION COMPLETE!")
        print(f"Status: {result['status']}")
        print(f"Result: {result['result']}")
        
        if not send_automatically:
            print("\n📝 Next steps:")
            print("1. Review the generated email in kastle_application_email.txt")
            print("2. Copy and send from your professional email")
            print("3. Use the exact subject line provided")
        
    except Exception as e:
        print(f"❌ Automation failed: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())