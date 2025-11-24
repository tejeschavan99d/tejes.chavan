# MHC JIRA Debugger

A Python tool for fetching and debugging JIRA issues using JQL (JIRA Query Language) queries. This tool connects to your JIRA instance and retrieves detailed information about issues matching your query criteria, including automatic attachment downloads and structured JSON output.

## Features

- Connect to JIRA using API token authentication
- Execute custom JQL queries
- Retrieve detailed issue information including:
  - Issue key and summary
  - Description and attachments
  - Status, type, and priority
  - Assignee information
  - Creation and update timestamps
- **Automatic attachment downloads** with organized file storage
- **Structured JSON output** with timestamps for easy processing
- **Jenkins integration** with predefined paths for CI/CD workflows
- **Volume mounting** for persistent attachment and output storage

## Prerequisites

- Python 3.12+ (if running locally)
- Docker (if using containerized approach)
- JIRA API token and server access
- Valid JIRA account with appropriate permissions

## Configuration

The tool requires the following environment variables:

- `JIRA_SERVER_URL`: Your JIRA server URL (e.g., `https://your-company.atlassian.net`)
- `JIRA_EMAIL`: Your JIRA account email address
- `JIRA_API_TOKEN`: Your JIRA API token (generate from JIRA account settings)
- `JQL`: The JQL query to execute (e.g., `project = "MY-PROJECT" AND status = "Open"`)

### Creating a .env file

Create a `.env` file in the project root with your configuration:

```env
JIRA_SERVER_URL=https://your-company.atlassian.net
JIRA_EMAIL=your-email@company.com
JIRA_API_TOKEN=your-api-token-here
JQL=project = "MY-PROJECT" AND status = "Open"
```

**Note**: Never commit your `.env` file to version control as it contains sensitive credentials.

## Running the Tool

### Option 1: Using Docker Compose (Local Development Only)

This is the easiest way to run the tool locally as it handles all dependencies automatically and includes volume mounts for attachments and output.

**Note**: Docker Compose is included for local development convenience only. On the MHC-runner Jenkins agent, Docker Compose is not available, so use Option 2 (Vanilla Docker) or the build script for CI/CD environments.

```bash
# Build and run with docker-compose
docker-compose up --build

# Run without rebuilding (if already built)
docker-compose up

# Run in detached mode
docker-compose up -d

# View logs (if running detached)
docker-compose logs -f
```

### Option 2: Using Vanilla Docker

If you prefer to use Docker directly:

```bash
# Build the Docker image
docker build -t mhc-jira-debugger .

# Run the container with volume mounts
docker run --rm \
  --env-file .env \
  -v $(pwd)/attachments:/app/attachments \
  -v $(pwd)/output:/app/output \
  mhc-jira-debugger

# Alternative: Run with environment variables directly
docker run --rm \
  -e JIRA_SERVER_URL="https://your-company.atlassian.net" \
  -e JIRA_EMAIL="your-email@company.com" \
  -e JIRA_API_TOKEN="your-api-token" \
  -e JQL="project = 'MY-PROJECT'" \
  -v $(pwd)/attachments:/app/attachments \
  -v $(pwd)/output:/app/output \
  mhc-jira-debugger
```

### Option 3: Local Python Execution

If you prefer to run the tool locally without Docker:

```bash
# Install dependencies
pip install -r requirements.txt

# Ensure your .env file is configured
# Then run the script
python fetcher.py
```

## Build Script

The project includes a `build.sh` script designed for CI/CD environments (like Jenkins) that:

1. Creates a `.env` file from environment variables
2. Builds the Docker image
3. Runs the container with proper volume mounts
4. Cleans up automatically

```bash
# Make the script executable
chmod +x build.sh

# Run the build script (requires environment variables to be set)
./build.sh
```

## Output Structure

The tool generates comprehensive output in two formats:

### 1. Console Output
Real-time processing information displayed during execution:
```
Processing issue: PROJECT-123
Downloaded: PROJECT-123_document.pdf -> attachments/PROJECT-123_document.pdf
Processed 5 issues
Results saved to: /root/mhcjenkins/workspace/MHC-Jira-Debugger/mhc-jira-debugger/output/20241201_143000_to_20241201_150000.json
```

### 2. JSON Output File
Structured data saved to the `output/` directory with timestamped filenames:

```json
{
  "query": "project = 'MY-PROJECT' AND status = 'Open'",
  "fetch_timestamp": "2024-12-01T15:00:00.123456",
  "total_issues": 5,
  "metadata": {
    "relative_path": "./mhc-jira-debugger/output/20241201_143000_to_20241201_150000.json",
    "absolute_path": "/root/mhcjenkins/workspace/MHC-Jira-Debugger/mhc-jira-debugger/output/20241201_143000_to_20241201_150000.json",
    "filename": "20241201_143000_to_20241201_150000.json"
  },
  "issues": [
    {
      "key": "PROJECT-123",
      "summary": "Sample issue title",
      "description": "Detailed description of the issue...",
      "status": "In Progress",
      "issue_type": "Bug",
      "priority": "High",
      "assignee": "john.doe@company.com",
      "created": "2024-01-15T10:30:00.000+0000",
      "updated": "2024-01-16T14:20:00.000+0000",
      "attachments": [
        {
          "filename": "document.pdf",
          "size": 1024000,
          "mime_type": "application/pdf",
          "created": "2024-01-16T14:20:00.000+0000",
          "author": "john.doe@company.com",
          "download_info": {
            "relative_path": "./mhc-jira-debugger/attachments/PROJECT-123_document.pdf",
            "absolute_path": "/root/mhcjenkins/workspace/MHC-Jira-Debugger/mhc-jira-debugger/attachments/PROJECT-123_document.pdf",
            "directory": "/root/mhcjenkins/workspace/MHC-Jira-Debugger/mhc-jira-debugger/attachments",
            "filename": "PROJECT-123_document.pdf"
          },
          "download_error": null
        }
      ]
    }
  ]
}
```

## File Structure

After running the tool, you'll find the following structure:

```
jira-fetcher/
├── attachments/          # Downloaded JIRA attachments
│   ├── PROJECT-123_document.pdf
│   └── PROJECT-456_image.png
├── output/              # JSON output files with timestamps
│   ├── 20241201_143000_to_20241201_150000.json
│   └── 20241201_150000_to_20241201_153000.json
├── fetcher.py           # Main application script
├── requirements.txt     # Python dependencies
├── docker-compose.yml  # Docker Compose configuration
├── dockerfile          # Docker image definition
├── build.sh           # CI/CD build script
└── README.md          # This file
```

## Jenkins Integration

The tool is designed to work seamlessly with Jenkins CI/CD pipelines:

- **Predefined paths**: Uses Jenkins workspace paths for consistent file locations
- **Volume mounts**: Ensures attachments and output persist across builds
- **Environment variables**: Integrates with Jenkins environment variable injection
- **Build script**: Includes `build.sh` for automated deployment

**Jenkins Job**: [Jira-Fetcher](https://mhcjenkins.drtst.in/view/MHC%20Management/job/Jira-Fetcher/)

## Troubleshooting

### Common Issues

1. **Authentication Errors**: Verify your JIRA email and API token are correct
2. **Connection Errors**: Check your JIRA server URL and network connectivity
3. **Permission Errors**: Ensure your JIRA account has permission to view the requested issues and download attachments
4. **JQL Syntax Errors**: Validate your JQL query in JIRA's issue search interface first
5. **Disk Space Issues**: Ensure sufficient space for attachment downloads
6. **File Permission Errors**: Check write permissions for `attachments/` and `output/` directories

### Getting Help with JQL

- Use JIRA's built-in JQL help: Go to Issues → Search for Issues → Advanced
- Test your JQL queries in the JIRA web interface before using them in the tool
- Common JQL examples:
  - `project = "MY-PROJECT"` - All issues in a specific project
  - `assignee = currentUser()` - Issues assigned to you
  - `status = "Open" AND priority = "High"` - Open high-priority issues
  - `created >= -7d` - Issues created in the last 7 days
  - `attachments IS NOT EMPTY` - Issues with attachments

## Security Notes

- Store your API token securely and never share it
- Use environment variables or `.env` files for configuration
- Regularly rotate your JIRA API tokens
- Be mindful of the data you're accessing and logging
- Downloaded attachments may contain sensitive information - handle with care
- Consider implementing retention policies for downloaded files

## Dependencies

- `jira==3.10.5` - Python JIRA API client
- `python-dotenv==1.0.0` - Environment variable management
