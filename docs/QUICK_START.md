# Quick Start Guide

Get the Real-time E-commerce Analytics Pipeline running in 10 minutes!

## Prerequisites Check ✅

```bash
# Check AWS CLI
aws --version

# Check SAM CLI  
sam --version

# Check Python
python --version  # 3.7+
```

If any are missing, see [Setup Guide](SETUP.md) for installation instructions.

## 1. Configure AWS (2 minutes)

```bash
# Configure credentials
aws configure

# Test connection
aws sts get-caller-identity
```

## 2. Deploy Infrastructure (5 minutes)

```bash
# Clone and navigate to project
cd DataPipelineStreaming

# Deploy everything
./scripts/deploy.sh
```

This creates:
- ✅ Kinesis stream for events
- ✅ Lambda function for processing  
- ✅ DynamoDB tables for analytics
- ✅ CloudWatch monitoring

## 3. Generate Test Data (1 minute)

```bash
# Install dependencies
pip install -r data-generator/requirements.txt

# Start generating events (runs for 2 minutes)
python data-generator/generate_events.py \
  --stream-name dev-ecommerce-events \
  --rate 30 \
  --duration 2
```

## 4. View Results (2 minutes)

### AWS Console
1. **DynamoDB**: Go to Tables → `dev-ProductMetrics` → Items
2. **CloudWatch**: Go to Log groups → `/aws/lambda/dev-ecommerce-event-processor`
3. **Kinesis**: Go to Data streams → `dev-ecommerce-events` → Monitoring

### Command Line
```bash
# Run comprehensive test
./scripts/test_pipeline.sh

# View Lambda logs
sam logs -n dev-ecommerce-event-processor --tail
```

## 5. Explore Analytics

### Query Product Metrics
```bash
aws dynamodb scan \
  --table-name dev-ProductMetrics \
  --projection-expression "product_id, product_name, view_count, purchase_count, total_revenue" \
  --output table
```

### Check Recent Alerts
```bash
aws dynamodb scan \
  --table-name dev-Alerts \
  --output table
```

### View Hourly Statistics
```bash
aws dynamodb scan \
  --table-name dev-HourlyStats \
  --output table
```

## What You Just Built 🎉

### Real-time Processing Pipeline
- **Events Generated**: 60 events (30/minute × 2 minutes)
- **Lambda Invocations**: ~6 (batches of 10 events)
- **DynamoDB Updates**: 60+ writes (metrics + aggregations)
- **Processing Latency**: < 1 second end-to-end

### Analytics Capabilities
- **Product Analytics**: Views, purchases, revenue per product
- **User Behavior**: Session tracking, device types
- **Time-based Metrics**: Hourly sales and traffic patterns
- **Anomaly Detection**: High-value purchases, rapid activity

### Monitoring & Observability
- **Real-time Logs**: Every event processed and stored
- **CloudWatch Metrics**: Lambda performance, Kinesis throughput
- **Custom Alerts**: Business rule violations

## Next Steps 🚀

### Learn More
- Read [Architecture Guide](ARCHITECTURE.md) to understand how it works
- Follow [Learning Guide](LEARNING_GUIDE.md) for hands-on exercises
- Check [Setup Guide](SETUP.md) for detailed configuration

### Customize
- Modify `data-generator/generate_events.py` to add new event types
- Update `lambda-processor/lambda_function.py` for new analytics
- Extend DynamoDB schema for additional metrics

### Scale Up
- Increase Kinesis shards for higher throughput
- Add more Lambda functions for parallel processing
- Implement caching with ElastiCache

## Common Commands

```bash
# Deploy changes
./scripts/deploy.sh

# Test pipeline
./scripts/test_pipeline.sh

# View logs
sam logs -n dev-ecommerce-event-processor --tail

# Generate more events
python data-generator/generate_events.py --rate 60 --duration 10

# Clean up everything
./scripts/cleanup.sh
```

## Troubleshooting

### "No data in DynamoDB"
```bash
# Check Lambda logs for errors
sam logs -n dev-ecommerce-event-processor

# Verify events are reaching Kinesis
aws kinesis describe-stream --stream-name dev-ecommerce-events
```

### "Lambda timeout errors"  
```bash
# Increase timeout in infrastructure/template.yaml
Timeout: 60  # Change from 30 to 60 seconds

# Redeploy
./scripts/deploy.sh
```

### "Permission denied"
```bash
# Make scripts executable
chmod +x scripts/*.sh

# Check AWS permissions
aws sts get-caller-identity
```

## Cost Monitoring

```bash
# Check current usage
aws cloudwatch get-metric-statistics \
  --namespace AWS/Kinesis \
  --metric-name IncomingRecords \
  --dimensions Name=StreamName,Value=dev-ecommerce-events \
  --statistics Sum \
  --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 3600
```

**Free Tier Limits**:
- Kinesis: 1M records/month
- Lambda: 1M requests/month  
- DynamoDB: 25GB storage

This quick start used ~60 records, ~6 Lambda requests, and <1MB storage.

## Support

- 📖 Full documentation in `/docs` folder
- 🐛 Check CloudWatch logs for debugging
- 💡 Modify and experiment freely!

Ready to build something amazing! 🚀