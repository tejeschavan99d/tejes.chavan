from jira import JIRA
from dotenv import load_dotenv
import os
import requests
import subprocess
import platform
import json
from datetime import datetime, timedelta

load_dotenv()

jira = JIRA(
    os.getenv("JIRA_SERVER_URL"),
    basic_auth=(os.getenv("JIRA_EMAIL"), os.getenv("JIRA_API_TOKEN"))
)

def download_attachment(attachment, issue_key, download_folder="attachments"):
    """Download a JIRA attachment to the local filesystem"""
    # Create attachments folder if it doesn't exist
    os.makedirs(download_folder, exist_ok=True)
    
    # Get the attachment content
    attachment_content = attachment.get()
    
    # Create a safe filename with issue key prefix
    filename = f"{issue_key}_{attachment.filename}"
    filepath = os.path.join(download_folder, filename)
    
    # Save the attachment
    with open(filepath, 'wb') as f:
        f.write(attachment_content)
    
    print(f"Downloaded: {filename} -> {filepath}")
    
    # Construct the paths as required for Jenkins
    relative_path = os.path.join("./mhc-jira-debugger/attachments", filename)
    absolute_path = os.path.join("/root/mhcjenkins/workspace/MHC-Jira-Debugger/mhc-jira-debugger/attachments", filename)
    directory = os.path.join("/root/mhcjenkins/workspace/MHC-Jira-Debugger/mhc-jira-debugger/attachments")
    
    # Return both the relative and absolute path
    return {
        "relative_path": relative_path,
        "absolute_path": absolute_path,
        "directory": directory,
        "filename": filename
    }

# Initialize data structure to store all results
results = {
    "query": os.getenv('JQL'),
    "fetch_timestamp": datetime.now().isoformat(),
    "total_issues": 0,
    "metadata": {},  # Placeholder for metadata, will be updated later
    "issues": []
}

jql = os.getenv('JQL')
issues = jira.search_issues(jql, maxResults=100)
results["total_issues"] = len(issues)

for issue in issues:
    print(f"Processing issue: {issue.key}")
    
    # Create issue data structure
    issue_data = {
        "key": issue.key,
        "summary": issue.fields.summary,
        "description": issue.fields.description,
        "status": str(issue.fields.status),
        "issue_type": str(issue.fields.issuetype),
        "priority": str(issue.fields.priority) if issue.fields.priority else None,
        "assignee": str(issue.fields.assignee) if issue.fields.assignee else None,
        "created": issue.fields.created,
        "updated": issue.fields.updated,
        "attachments": [],
        "comments": []
    }
    
    # Handle attachments
    if issue.fields.attachment:
        for attachment in issue.fields.attachment:
            attachment_info = {
                "filename": attachment.filename,
                "size": attachment.size,
                "mime_type": attachment.mimeType,
                "created": attachment.created,
                "author": str(attachment.author) if attachment.author else None,
                "download_info": None,
                "download_error": None
            }
            
            # Download the attachment
            try:
                download_info = download_attachment(attachment, issue.key)
                attachment_info["download_info"] = download_info
                
            except Exception as e:
                error_msg = f"Error downloading {attachment.filename}: {e}"
                print(error_msg)
                attachment_info["download_error"] = str(e)
            
            issue_data["attachments"].append(attachment_info)
    
    # Handle comments
    try:
        comments = jira.comments(issue)
        for comment in comments:
            comment_info = {
                "id": comment.id,
                "author": str(comment.author) if comment.author else None,
                "author_display_name": comment.author.displayName if hasattr(comment.author, 'displayName') else None,
                "body": comment.body,
                "created": comment.created,
                "updated": comment.updated,
                "visibility": comment.visibility if hasattr(comment, 'visibility') and comment.visibility else None
            }
            issue_data["comments"].append(comment_info)
        
        print(f"  Retrieved {len(comments)} comments")
        
    except Exception as e:
        error_msg = f"Error fetching comments for {issue.key}: {e}"
        print(error_msg)
        # Add error info to issue data for debugging
        issue_data["comments_error"] = str(e)
    
    results["issues"].append(issue_data)

# Create output directory if it doesn't exist
output_folder = "output"
os.makedirs(output_folder, exist_ok=True)

# Create filename with current timestamp and timestamp from 30 minutes ago
current_time = datetime.now()
time_30min_ago = current_time - timedelta(minutes=30)
current_timestamp = current_time.strftime("%Y%m%d_%H%M%S")
past_timestamp = time_30min_ago.strftime("%Y%m%d_%H%M%S")
output_filename = f"{past_timestamp}_to_{current_timestamp}.json"

# Use the required paths for Jenkins
relative_output_path = os.path.join("./mhc-jira-debugger/output", output_filename)
absolute_output_path = os.path.join("/root/mhcjenkins/workspace/MHC-Jira-Debugger/mhc-jira-debugger/output", output_filename)

# Add metadata including file paths to the results
results["metadata"] = {
    "relative_path": relative_output_path,
    "absolute_path": absolute_output_path,
    "filename": output_filename
}

# Save to local output folder
output_filepath = os.path.join(output_folder, output_filename)

with open(output_filepath, 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, ensure_ascii=False, default=str)

print(f"\nProcessed {results['total_issues']} issues")

# Calculate total comments and attachments
total_comments = sum(len(issue.get("comments", [])) for issue in results["issues"])
total_attachments = sum(len(issue.get("attachments", [])) for issue in results["issues"])

print(f"Total comments retrieved: {total_comments}")
print(f"Total attachments downloaded: {total_attachments}")
print(f"Results saved to: {absolute_output_path}")