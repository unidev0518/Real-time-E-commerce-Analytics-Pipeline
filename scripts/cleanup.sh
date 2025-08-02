#!/bin/bash

# Cleanup script for E-commerce Analytics Pipeline
# This script removes all AWS resources created by the pipeline

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${RED}🗑️  E-commerce Analytics Pipeline Cleanup${NC}"
echo -e "${RED}==========================================${NC}"

# Load environment variables
if [ -f ".env" ]; then
    source .env
else
    echo -e "${YELLOW}⚠️  Environment file not found. Using default values.${NC}"
    STACK_NAME="ecommerce-analytics-pipeline"
    AWS_REGION="us-east-1"
fi

echo -e "${YELLOW}📋 Stack to delete: ${STACK_NAME}${NC}"
echo -e "${YELLOW}📋 Region: ${AWS_REGION}${NC}"

# Confirmation prompt
echo -e "${RED}⚠️  WARNING: This will permanently delete all resources!${NC}"
echo -e "${RED}   • Kinesis Stream (and all data)${NC}"
echo -e "${RED}   • Lambda Function${NC}" 
echo -e "${RED}   • DynamoDB Tables (and all data)${NC}"
echo -e "${RED}   • CloudWatch Logs${NC}"
echo -e "${RED}   • IAM Roles${NC}"
echo ""
read -p "Are you sure you want to continue? (type 'yes' to confirm): " confirmation

if [ "$confirmation" != "yes" ]; then
    echo -e "${GREEN}✅ Cleanup cancelled${NC}"
    exit 0
fi

echo -e "${YELLOW}🔍 Checking if stack exists...${NC}"

# Check if stack exists
if aws cloudformation describe-stacks --stack-name "$STACK_NAME" --region "$AWS_REGION" &>/dev/null; then
    echo -e "${YELLOW}🗑️  Deleting CloudFormation stack...${NC}"
    
    # Delete the stack
    aws cloudformation delete-stack \
        --stack-name "$STACK_NAME" \
        --region "$AWS_REGION"
    
    echo -e "${YELLOW}⏳ Waiting for stack deletion to complete...${NC}"
    echo -e "${YELLOW}   This may take several minutes...${NC}"
    
    # Wait for deletion to complete
    aws cloudformation wait stack-delete-complete \
        --stack-name "$STACK_NAME" \
        --region "$AWS_REGION"
    
    echo -e "${GREEN}✅ Stack deleted successfully${NC}"
else
    echo -e "${YELLOW}⚠️  Stack '${STACK_NAME}' not found${NC}"
fi

# Optional: Clean up S3 bucket (SAM artifacts)
echo ""
echo -e "${YELLOW}🪣 Checking for SAM artifacts bucket...${NC}"

BUCKET_NAME="sam-artifacts-$(aws sts get-caller-identity --query Account --output text)-${AWS_REGION}"

if aws s3 ls "s3://${BUCKET_NAME}" 2>/dev/null; then
    echo -e "${YELLOW}Found SAM artifacts bucket: ${BUCKET_NAME}${NC}"
    read -p "Do you want to delete the SAM artifacts bucket too? (y/N): " delete_bucket
    
    if [ "$delete_bucket" = "y" ] || [ "$delete_bucket" = "Y" ]; then
        echo -e "${YELLOW}🗑️  Emptying and deleting S3 bucket...${NC}"
        
        # Empty the bucket first
        aws s3 rm "s3://${BUCKET_NAME}" --recursive
        
        # Delete the bucket
        aws s3 rb "s3://${BUCKET_NAME}"
        
        echo -e "${GREEN}✅ S3 bucket deleted${NC}"
    else
        echo -e "${YELLOW}⚠️  S3 bucket preserved${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  SAM artifacts bucket not found${NC}"
fi

# Clean up local files
echo ""
echo -e "${YELLOW}🧹 Cleaning up local files...${NC}"

if [ -f ".env" ]; then
    rm .env
    echo -e "${GREEN}✅ Removed .env file${NC}"
fi

if [ -d "infrastructure/.aws-sam" ]; then
    rm -rf infrastructure/.aws-sam
    echo -e "${GREEN}✅ Removed SAM build artifacts${NC}"
fi

echo ""
echo -e "${GREEN}🎉 Cleanup completed!${NC}"
echo -e "${GREEN}=====================${NC}"
echo ""
echo -e "${BLUE}📊 Summary:${NC}"
echo -e "${BLUE}  • CloudFormation stack deleted${NC}"
echo -e "${BLUE}  • All AWS resources removed${NC}"
echo -e "${BLUE}  • Local artifacts cleaned up${NC}"
echo ""
echo -e "${YELLOW}💡 To redeploy the pipeline:${NC}"
echo -e "${YELLOW}   ./scripts/deploy.sh${NC}"