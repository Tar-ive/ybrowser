# 🎭 YBrowser - Orchestrated YC Application Workflow

An intelligent, fully orchestrated workflow system for automating Y Combinator job applications with human oversight.

## 🚀 How It Works

The orchestrated workflow follows these steps:

1. **🔍 Job Scraping**: Browser Use agent extracts detailed job information from any YC posting
2. **🎨 AI Tailoring**: Claude AI creates personalized application materials based on job details + your resume  
3. **👁️ Human Review**: You review and approve the tailored application before submission
4. **📤 Final Submission**: Browser Use agent submits the approved application to YC

## ⚡ Quick Start

### 1. Start the Orchestrated App
```bash
cd /Users/tarive/yc-autoapply-demo
source venv/bin/activate
python orchestrated_app.py
```

### 2. Access the Interface
- Open: http://localhost:5002
- Complete YC-themed interface with workflow tracking

### 3. Complete the Workflow
1. **Enter Job URL**: Any YC job starting with `https://www.workatastartup.com/jobs/`
2. **Paste Your Resume**: Your background/resume content for AI tailoring
3. **Provide Credentials**: YC email, password, Browser Use API key
4. **Start Workflow**: The system handles scraping → tailoring → review
5. **Review & Approve**: Examine AI-generated materials before submission
6. **Final Submission**: Approved application gets submitted automatically

## 🎯 Key Features

### Intelligent Workflow Management
- **Real-time Progress Tracking**: Visual workflow steps with live updates
- **Error Handling & Recovery**: Graceful failure handling with detailed error messages
- **Human-in-the-Loop**: Mandatory human review before final submission

### AI-Powered Personalization
- **Claude 3.5 Sonnet Integration**: State-of-the-art AI for application tailoring
- **Confidence Scoring**: AI provides confidence ratings for application fit
- **Multi-section Generation**: Cover letters, messages, achievements, experience summaries

### Browser Automation Excellence
- **Claude Sonnet for Automation**: Uses `claude-sonnet-4-20250514` model for reliable web automation
- **Dynamic Job Parsing**: Works with any YC job URL - no hardcoded company data
- **Robust Error Recovery**: Multi-strategy approach for handling web automation challenges

## 🏗️ Architecture

### Core Components

1. **`workflow_orchestrator.py`**: Central orchestration engine
   - Manages workflow state and transitions
   - Coordinates between specialized agents
   - Tracks progress and handles errors

2. **`job_scraper_agent.py`**: Specialized scraping agent
   - Extracts comprehensive job details from YC postings
   - Parses requirements, skills, company info, contact methods
   - Uses Browser Use with Claude Sonnet for intelligent parsing

3. **`application_tailor_agent.py`**: AI tailoring specialist
   - Creates personalized application materials
   - Uses detailed prompting for high-quality output
   - Provides confidence scoring and reasoning

4. **`application_submission_agent.py`**: Final submission handler
   - Submits approved applications through YC portal
   - Handles both web form and email submission methods
   - Provides detailed success/failure reporting

5. **`orchestrated_app.py`**: Web interface and API
   - Flask-based web interface with YC branding
   - Real-time status monitoring and progress tracking
   - Human review and approval interface

### Data Structures

```python
@dataclass
class JobDetails:
    company: str
    position: str
    location: str
    compensation: str
    requirements: List[str]
    preferred_skills: List[str]
    company_description: str
    role_description: str
    application_instructions: str
    founder_email: Optional[str]
    contact_method: str

@dataclass
class TailoredApplication:
    cover_letter: str
    application_message: str
    key_achievements: List[str]
    relevant_experience: List[str]
    why_this_company: str
    why_this_role: str
    ai_confidence_score: float
    reasoning: str
```

### Workflow States

- `INITIALIZED`: Workflow created, ready to start
- `SCRAPING_JOB`: Browser agent extracting job details  
- `JOB_SCRAPED`: Job details successfully extracted
- `TAILORING_APPLICATION`: AI creating personalized materials
- `APPLICATION_TAILORED`: Materials created, ready for review
- `AWAITING_REVIEW`: Waiting for human approval
- `APPROVED`: Human approved, ready for submission
- `APPLYING`: Final submission in progress
- `COMPLETED`: Workflow successfully completed
- `FAILED`: Workflow failed with error details

## 🔧 Configuration

### Environment Variables (.env)
```bash
# Required for job scraping and submission
YC_USERNAME=your-yc-email@example.com
YC_PW=your-yc-password
BROWSER_USE_API_KEY=bu_your-browser-use-key

# Required for AI tailoring
ANTHROPIC_API_KEY=sk-ant-api03-your-claude-key

# Optional: Browser Use timeouts
TIMEOUT_TypeTextEvent=45.0
TIMEOUT_ClickEvent=30.0
TIMEOUT_NavigateToUrlEvent=45.0
```

### API Keys Required
1. **Browser Use API Key**: For web automation (scraping + submission)
2. **Claude API Key**: For AI-powered application tailoring
3. **YC Account**: Email and password for job portal access

## 🎨 Web Interface Features

### Modern YC-Themed Design
- Orange and gray Y Combinator color scheme
- Responsive design for all screen sizes
- Professional typography and spacing

### Real-Time Progress Tracking  
- Visual workflow step indicators
- Live status updates every 2 seconds
- Detailed progress messages and logs

### Comprehensive Review Interface
- Side-by-side job details and tailored application
- Confidence scoring with AI reasoning
- Easy approve/reject workflow with feedback

### Error Handling & Reporting
- Clear error messages with specific guidance
- API authentication error detection
- Workflow recovery suggestions

## 🧪 Testing

The system includes comprehensive test functions:

```python
# Test individual components
python job_scraper_agent.py          # Test scraping
python application_tailor_agent.py   # Test AI tailoring  
python application_submission_agent.py # Test submission

# Test complete workflow
python orchestrated_app.py           # Start web interface
```

## 🚦 Comparison with Simple Automation

| Feature | Simple Automation | Orchestrated Workflow |
|---------|------------------|----------------------|
| **Job Scraping** | Hardcoded prompts | Dynamic job parsing |
| **Personalization** | Basic templates | AI-powered tailoring |
| **Human Oversight** | None | Mandatory review |
| **Error Recovery** | Limited | Comprehensive |
| **Progress Tracking** | Basic logs | Real-time web interface |
| **Flexibility** | Single job type | Any YC job |

## 📊 Success Metrics

The orchestrated system tracks:
- **Workflow Completion Rate**: % of workflows that complete successfully
- **AI Confidence Scores**: Quality measurement for tailored applications  
- **Human Approval Rate**: % of AI-generated content approved by users
- **Submission Success Rate**: % of approved applications successfully submitted

## 🔮 Future Enhancements

1. **Multi-Job Batch Processing**: Apply to multiple jobs simultaneously
2. **Resume Optimization**: AI-powered resume improvements based on job analysis
3. **Application Analytics**: Track application success rates and optimize strategies
4. **Email Follow-up Automation**: Automated follow-up sequences post-application
5. **Integration with ATS Systems**: Direct integration with applicant tracking systems

## 🎯 Perfect for YC Applications

This orchestrated system is specifically designed for Y Combinator job applications:

- **YC Portal Expertise**: Deep understanding of YC job portal structure
- **Startup Culture Alignment**: AI trained on startup communication patterns  
- **Founder Email Detection**: Automatically finds founder contact information
- **YC Branding**: Interface matches Y Combinator's professional aesthetic
- **Speed & Quality**: Balances automation speed with application quality

The result: Professional, personalized YC job applications with human oversight and quality control.