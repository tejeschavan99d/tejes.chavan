#!/bin/bash
set -e

# Create .env file from Jenkins environment variables
echo "Creating .env file..."
cat > .env << EOF
JIRA_SERVER_URL=${JIRA_SERVER_URL}
JIRA_EMAIL=${JIRA_EMAIL}
JIRA_API_TOKEN=${JIRA_API_TOKEN}
JQL=${JQL}
EOF

# Build and run
docker build -t mhc-jira-debugger .

# Ensure attachments and output directories exist on the host
mkdir -p attachments output

docker run --rm \
  --name mhc-jira-debugger \
  -v $(pwd)/attachments:/app/attachments \
  -v $(pwd)/output:/app/output \
  mhc-jira-debugger

echo "JIRA debugger execution completed"