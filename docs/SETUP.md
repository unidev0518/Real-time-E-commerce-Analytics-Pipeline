# Setup Guide

This guide will walk you through setting up the Real-time E-commerce Analytics Pipeline from scratch.

## Prerequisites

### 1. AWS Account
- Active AWS account with administrator permissions
- AWS Free Tier recommended for learning
- Access to services: Kinesis, Lambda, DynamoDB, CloudWatch

### 2. Local Development Environment

#### Install AWS CLI
```bash
# macOS
brew install awscli

# Linux
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install

# Windows (using pip)
pip install awscli
```

#### Install SAM CLI
```bash
# macOS
brew install aws-sam-cli

# Linux/Windows
pip install aws-sam-cli
```

#### Install Python Dependencies
```bash
pip install -r data-generator/requirements.txt
```

## Step-by-Step Setup

### 1. Configure AWS Credentials
```bash
aws configure
```
Provide:
- AWS Access Key ID
- AWS Secret Access Key  
- Default region (e.g., `us-east-1`)
- Default output format: `json`

Verify configuration:
```bash
aws sts get-caller-identity
```

### 2. Deploy Infrastructure
```bash
./scripts/deploy.sh
```

This script will:
- ✅ Check prerequisites
- ✅ Create S3 bucket for SAM artifacts
- ✅ Build and deploy CloudFormation stack
- ✅ Create environment configuration file

### 3. Verify Deployment
```bash
./scripts/test_pipeline.sh
```

This will:
- ✅ Send test events to Kinesis
- ✅ Verify Lambda processing
- ✅ Check DynamoDB data
- ✅ Display CloudWatch metrics

## What Gets Created

### AWS Resources
| Resource | Purpose | Free Tier Limit |
|----------|---------|-----------------|
| **Kinesis Data Stream** | Ingests real-time events | 1M records/month |
| **Lambda Function** | Processes events | 1M requests/month |
| **DynamoDB Tables** | Stores analytics data | 25GB storage |
| **CloudWatch Logs** | Monitoring and debugging | 5GB logs |
| **IAM Roles** | Security permissions | No charge |

### DynamoDB Tables
- **ProductMetrics**: Real-time product analytics
- **UserSessions**: User behavior tracking  
- **HourlyStats**: Time-based aggregations
- **Alerts**: Anomaly notifications

### Monitoring
- CloudWatch alarms for errors and metrics
- Log groups for debugging
- Performance dashboards

## Configuration Options

### Environment Variables
Edit `infrastructure/samconfig.toml` to customize:

```toml
parameter_overrides = [
    "Environment=dev",           # dev, staging, prod
    "KinesisShardCount=1",       # 1 for free tier
    "KinesisRetentionHours=24"   # 24-168 hours
]
```

### Data Generator Settings
Configure in `data-generator/generate_events.py`:

```python
# Event generation rate
events_per_minute = 30  # Adjust based on needs

# Product catalog
products = [
    # Add your own products here
]
```

## Troubleshooting

### Common Issues

#### 1. "Stack already exists" Error
```bash
# Delete existing stack first
./scripts/cleanup.sh

# Then redeploy
./scripts/deploy.sh
```

#### 2. S3 Bucket Creation Failed
```bash
# Manually create bucket with unique name
aws s3 mb s3://your-unique-bucket-name-12345
```

#### 3. Permission Denied Errors
Ensure your AWS user has these policies:
- `IAMFullAccess`
- `AWSCloudFormationFullAccess`
- `AmazonKinesisFullAccess`
- `AWSLambda_FullAccess`
- `AmazonDynamoDBFullAccess`

#### 4. Lambda Function Timeout
Increase timeout in `infrastructure/template.yaml`:
```yaml
Globals:
  Function:
    Timeout: 60  # Increase from 30
```

### Getting Help

#### View Logs
```bash
# Real-time Lambda logs
sam logs -n dev-ecommerce-event-processor --tail

# CloudWatch logs
aws logs filter-log-events \
  --log-group-name "/aws/lambda/dev-ecommerce-event-processor" \
  --start-time $(date -d '1 hour ago' +%s)000
```

#### Check Resource Status
```bash
# Stack status
aws cloudformation describe-stacks \
  --stack-name ecommerce-analytics-pipeline

# DynamoDB tables
aws dynamodb list-tables

# Kinesis streams  
aws kinesis list-streams
```

## Cost Optimization

### Free Tier Limits
- **Kinesis**: 1M PUT records per month
- **Lambda**: 1M requests + 400K GB-seconds
- **DynamoDB**: 25GB storage + 200M requests
- **CloudWatch**: 5GB logs + basic monitoring

### Stay Within Limits
1. **Use 1 Kinesis shard** (default configuration)
2. **Limit event generation rate** to ~50 events/minute
3. **Monitor usage** in AWS Billing dashboard
4. **Set up billing alerts** for cost monitoring

### Cleanup When Done
```bash
./scripts/cleanup.sh
```

## Next Steps

1. **Explore Data**: Check DynamoDB tables in AWS Console
2. **Monitor Performance**: View CloudWatch dashboards
3. **Customize Events**: Modify data generator for your use case
4. **Add Features**: Extend Lambda processor with new analytics
5. **Build Dashboard**: Create web interface to visualize data

## Learning Resources

- [AWS Kinesis Developer Guide](https://docs.aws.amazon.com/kinesis/latest/dev/)
- [AWS Lambda Developer Guide](https://docs.aws.amazon.com/lambda/latest/dg/)  
- [DynamoDB Developer Guide](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/)
- [SAM Developer Guide](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/)