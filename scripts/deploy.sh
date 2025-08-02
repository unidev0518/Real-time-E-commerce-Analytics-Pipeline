#!/bin/bash

# Real-time E-commerce Analytics Pipeline - Deployment Script
# This script deploys the entire infrastructure using AWS SAM

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
STACK_NAME="ecommerce-analytics-pipeline"
REGION="us-east-1"
ENVIRONMENT="dev"

echo -e "${BLUE}🚀 E-commerce Analytics Pipeline Deployment${NC}"
echo -e "${BLUE}============================================${NC}"

# Check prerequisites
echo -e "${YELLOW}📋 Checking prerequisites...${NC}"

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo -e "${RED}❌ AWS CLI is not installed. Please install it first.${NC}"
    exit 1
fi

# Check if SAM CLI is installed
if ! command -v sam &> /dev/null; then
    echo -e "${RED}❌ SAM CLI is not installed. Please install it first.${NC}"
    echo -e "${YELLOW}Install with: pip install aws-sam-cli${NC}"
    exit 1
fi

# Check AWS credentials
if ! aws sts get-caller-identity &> /dev/null; then
    echo -e "${RED}❌ AWS credentials not configured. Please run 'aws configure' first.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Prerequisites check passed${NC}"

# Create S3 bucket for SAM artifacts if it doesn't exist
BUCKET_NAME="sam-artifacts-$(aws sts get-caller-identity --query Account --output text)-${REGION}"
echo -e "${YELLOW}📦 Checking S3 bucket for SAM artifacts...${NC}"

if ! aws s3 ls "s3://${BUCKET_NAME}" 2>/dev/null; then
    echo -e "${YELLOW}📦 Creating S3 bucket: ${BUCKET_NAME}${NC}"
    if [ "$REGION" = "us-east-1" ]; then
        aws s3 mb "s3://${BUCKET_NAME}"
    else
        aws s3 mb "s3://${BUCKET_NAME}" --region "$REGION"
    fi
    
    # Enable versioning
    aws s3api put-bucket-versioning \
        --bucket "$BUCKET_NAME" \
        --versioning-configuration Status=Enabled
        
    echo -e "${GREEN}✅ S3 bucket created successfully${NC}"
else
    echo -e "${GREEN}✅ S3 bucket already exists${NC}"
fi

# Update samconfig.toml with the correct bucket name
echo -e "${YELLOW}🔧 Updating SAM configuration...${NC}"
sed -i.bak "s/your-sam-artifacts-bucket/${BUCKET_NAME}/g" infrastructure/samconfig.toml
rm -f infrastructure/samconfig.toml.bak

# Navigate to infrastructure directory
cd infrastructure

# Build the SAM application
echo -e "${YELLOW}🔨 Building SAM application...${NC}"
sam build --use-container

# Deploy the application
echo -e "${YELLOW}🚀 Deploying infrastructure...${NC}"
sam deploy \
    --stack-name "$STACK_NAME" \
    --s3-bucket "$BUCKET_NAME" \
    --s3-prefix "ecommerce-analytics" \
    --region "$REGION" \
    --capabilities CAPABILITY_IAM \
    --parameter-overrides \
        Environment="$ENVIRONMENT" \
        KinesisShardCount=1 \
        KinesisRetentionHours=24 \
    --tags \
        Project=EcommerceAnalytics \
        Environment="$ENVIRONMENT" \
    --confirm-changeset

# Get stack outputs
echo -e "${YELLOW}📊 Retrieving stack outputs...${NC}"
KINESIS_STREAM_NAME=$(aws cloudformation describe-stacks \
    --stack-name "$STACK_NAME" \
    --region "$REGION" \
    --query 'Stacks[0].Outputs[?OutputKey==`KinesisStreamName`].OutputValue' \
    --output text)

LAMBDA_FUNCTION_NAME=$(aws cloudformation describe-stacks \
    --stack-name "$STACK_NAME" \
    --region "$REGION" \
    --query 'Stacks[0].Outputs[?OutputKey==`LambdaFunctionName`].OutputValue' \
    --output text)

# Navigate back to project root
cd ..

# Create environment file for easy reference
echo -e "${YELLOW}📝 Creating environment configuration...${NC}"
cat > .env << EOF
# E-commerce Analytics Pipeline Environment Variables
KINESIS_STREAM_NAME=${KINESIS_STREAM_NAME}
LAMBDA_FUNCTION_NAME=${LAMBDA_FUNCTION_NAME}
AWS_REGION=${REGION}
ENVIRONMENT=${ENVIRONMENT}
STACK_NAME=${STACK_NAME}
EOF

echo -e "${GREEN}🎉 Deployment completed successfully!${NC}"
echo -e "${GREEN}============================================${NC}"
echo -e "${GREEN}📊 Stack Information:${NC}"
echo -e "${GREEN}  Stack Name: ${STACK_NAME}${NC}"
echo -e "${GREEN}  Region: ${REGION}${NC}"
echo -e "${GREEN}  Kinesis Stream: ${KINESIS_STREAM_NAME}${NC}"
echo -e "${GREEN}  Lambda Function: ${LAMBDA_FUNCTION_NAME}${NC}"
echo ""
echo -e "${YELLOW}🚀 Next Steps:${NC}"
echo -e "${YELLOW}1. Install Python dependencies: pip install -r data-generator/requirements.txt${NC}"
echo -e "${YELLOW}2. Start generating events: python data-generator/generate_events.py --stream-name ${KINESIS_STREAM_NAME}${NC}"
echo -e "${YELLOW}3. Monitor results in AWS Console (DynamoDB tables)${NC}"
echo ""
echo -e "${BLUE}📚 Useful commands:${NC}"
echo -e "${BLUE}  View logs: sam logs -n ${LAMBDA_FUNCTION_NAME} --tail${NC}"
echo -e "${BLUE}  Test locally: ./scripts/test_pipeline.sh${NC}"
echo -e "${BLUE}  Cleanup: ./scripts/cleanup.sh${NC}"