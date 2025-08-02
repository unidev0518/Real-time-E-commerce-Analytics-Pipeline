#!/bin/bash

# Test script for E-commerce Analytics Pipeline
# This script tests the pipeline by sending sample events and verifying results

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🧪 E-commerce Analytics Pipeline Test${NC}"
echo -e "${BLUE}====================================${NC}"

# Load environment variables
if [ -f ".env" ]; then
    source .env
else
    echo -e "${RED}❌ Environment file not found. Please run ./scripts/deploy.sh first.${NC}"
    exit 1
fi

# Check prerequisites
echo -e "${YELLOW}📋 Checking prerequisites...${NC}"

# Check if Python dependencies are installed
if ! python -c "import boto3" 2>/dev/null; then
    echo -e "${YELLOW}📦 Installing Python dependencies...${NC}"
    pip install -r data-generator/requirements.txt
fi

echo -e "${GREEN}✅ Prerequisites check passed${NC}"

# Function to check DynamoDB table for data
check_dynamodb_data() {
    local table_name=$1
    local table_display_name=$2
    
    echo -e "${YELLOW}🔍 Checking ${table_display_name} table...${NC}"
    
    # Get item count (approximate)
    local item_count=$(aws dynamodb describe-table \
        --table-name "$table_name" \
        --region "$AWS_REGION" \
        --query 'Table.ItemCount' \
        --output text)
    
    echo -e "${GREEN}  Items in ${table_display_name}: ${item_count}${NC}"
    
    # Get a few sample items
    echo -e "${YELLOW}  Sample items:${NC}"
    aws dynamodb scan \
        --table-name "$table_name" \
        --region "$AWS_REGION" \
        --max-items 3 \
        --output table
}

# Test 1: Send a batch of test events
echo -e "${YELLOW}🚀 Test 1: Sending test events to Kinesis...${NC}"

echo -e "${YELLOW}Generating 20 events over 1 minute...${NC}"
python data-generator/generate_events.py \
    --stream-name "$KINESIS_STREAM_NAME" \
    --region "$AWS_REGION" \
    --rate 20 \
    --duration 1 &

GENERATOR_PID=$!

# Wait for the generator to finish
wait $GENERATOR_PID

echo -e "${GREEN}✅ Test events sent successfully${NC}"

# Test 2: Wait for Lambda processing
echo -e "${YELLOW}⏳ Waiting for Lambda processing (30 seconds)...${NC}"
sleep 30

# Test 3: Check Lambda function logs
echo -e "${YELLOW}📊 Test 2: Checking Lambda function logs...${NC}"

echo -e "${YELLOW}Recent Lambda logs:${NC}"
aws logs filter-log-events \
    --log-group-name "/aws/lambda/$LAMBDA_FUNCTION_NAME" \
    --region "$AWS_REGION" \
    --start-time $(date -d '5 minutes ago' +%s)000 \
    --query 'events[*].[timestamp,message]' \
    --output table

# Test 3: Check DynamoDB tables for data
echo -e "${YELLOW}📊 Test 3: Verifying data in DynamoDB tables...${NC}"

# Check each table
check_dynamodb_data "${ENVIRONMENT}-ProductMetrics" "Product Metrics"
echo ""

check_dynamodb_data "${ENVIRONMENT}-UserSessions" "User Sessions"  
echo ""

check_dynamodb_data "${ENVIRONMENT}-HourlyStats" "Hourly Stats"
echo ""

check_dynamodb_data "${ENVIRONMENT}-Alerts" "Alerts"
echo ""

# Test 4: Check CloudWatch metrics
echo -e "${YELLOW}📊 Test 4: Checking CloudWatch metrics...${NC}"

echo -e "${YELLOW}Kinesis incoming records (last 5 minutes):${NC}"
aws cloudwatch get-metric-statistics \
    --namespace AWS/Kinesis \
    --metric-name IncomingRecords \
    --dimensions Name=StreamName,Value="$KINESIS_STREAM_NAME" \
    --statistics Sum \
    --start-time $(date -u -d '5 minutes ago' +%Y-%m-%dT%H:%M:%S) \
    --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
    --period 300 \
    --region "$AWS_REGION" \
    --output table

echo ""
echo -e "${YELLOW}Lambda invocations (last 5 minutes):${NC}"
aws cloudwatch get-metric-statistics \
    --namespace AWS/Lambda \
    --metric-name Invocations \
    --dimensions Name=FunctionName,Value="$LAMBDA_FUNCTION_NAME" \
    --statistics Sum \
    --start-time $(date -u -d '5 minutes ago' +%Y-%m-%dT%H:%M:%S) \
    --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
    --period 300 \
    --region "$AWS_REGION" \
    --output table

# Test 5: Query specific data examples
echo -e "${YELLOW}📊 Test 5: Sample data queries...${NC}"

echo -e "${YELLOW}Top products by view count:${NC}"
aws dynamodb scan \
    --table-name "${ENVIRONMENT}-ProductMetrics" \
    --region "$AWS_REGION" \
    --projection-expression "product_id, product_name, view_count, purchase_count, total_revenue" \
    --output table

echo ""
echo -e "${YELLOW}Recent alerts:${NC}"
aws dynamodb scan \
    --table-name "${ENVIRONMENT}-Alerts" \
    --region "$AWS_REGION" \
    --projection-expression "alert_id, alert_type, message, timestamp" \
    --output table

# Test 6: Performance check
echo -e "${YELLOW}📊 Test 6: Performance metrics...${NC}"

echo -e "${YELLOW}Lambda duration (last 5 minutes):${NC}"
aws cloudwatch get-metric-statistics \
    --namespace AWS/Lambda \
    --metric-name Duration \
    --dimensions Name=FunctionName,Value="$LAMBDA_FUNCTION_NAME" \
    --statistics Average,Maximum \
    --start-time $(date -u -d '5 minutes ago' +%Y-%m-%dT%H:%M:%S) \
    --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
    --period 300 \
    --region "$AWS_REGION" \
    --output table

echo ""
echo -e "${YELLOW}Lambda errors (last 5 minutes):${NC}"
aws cloudwatch get-metric-statistics \
    --namespace AWS/Lambda \
    --metric-name Errors \
    --dimensions Name=FunctionName,Value="$LAMBDA_FUNCTION_NAME" \
    --statistics Sum \
    --start-time $(date -u -d '5 minutes ago' +%Y-%m-%dT%H:%M:%S) \
    --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
    --period 300 \
    --region "$AWS_REGION" \
    --output table

echo ""
echo -e "${GREEN}🎉 Pipeline test completed!${NC}"
echo -e "${GREEN}=========================${NC}"
echo ""
echo -e "${BLUE}💡 Tips for monitoring:${NC}"
echo -e "${BLUE}  • View real-time logs: sam logs -n ${LAMBDA_FUNCTION_NAME} --tail${NC}"
echo -e "${BLUE}  • AWS Console: CloudWatch > Log groups > /aws/lambda/${LAMBDA_FUNCTION_NAME}${NC}"
echo -e "${BLUE}  • DynamoDB Console: Check the tables for real-time data${NC}"
echo -e "${BLUE}  • Kinesis Console: Monitor stream metrics and throughput${NC}"