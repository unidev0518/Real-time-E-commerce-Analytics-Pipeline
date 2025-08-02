# Real-time E-commerce Analytics Pipeline

A production-ready serverless streaming data pipeline using **AWS Kinesis + Lambda + DynamoDB** to process real-time e-commerce events and generate actionable business insights.

Perfect for learning modern data engineering, serverless architectures, and AWS best practices!

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌────────────────┐    ┌─────────────────┐
│  Data Generator │───▶│  Kinesis Stream  │───▶│ Lambda Function │───▶│   DynamoDB      │
│   (Python)      │    │                  │    │   (Processor)   │    │   (Analytics)   │
└─────────────────┘    └──────────────────┘    └────────────────┘    └─────────────────┘
                                                         │
                                                         ▼
                                               ┌─────────────────┐
                                               │   CloudWatch    │
                                               │  (Monitoring)   │
                                               └─────────────────┘
```

## ✨ Features

### Real-time Processing
- **Event Ingestion**: Handles product views, cart actions, purchases
- **Stream Processing**: Sub-second latency from event to analytics
- **Auto-scaling**: Serverless components scale automatically
- **Fault Tolerance**: Built-in error handling and retry mechanisms

### Business Analytics
- **Product Performance**: Views, conversion rates, revenue by product
- **User Behavior**: Session tracking, customer journey analysis
- **Time-based Insights**: Hourly/daily trends and patterns
- **Anomaly Detection**: High-value purchases, unusual activity patterns

### Production Ready
- **Infrastructure as Code**: Complete CloudFormation/SAM templates
- **Monitoring**: CloudWatch dashboards, alarms, and logging
- **Security**: IAM roles, encryption at rest and in transit
- **Cost Optimized**: Designed for AWS Free Tier limits

## 🚀 Quick Start (10 minutes)

### Prerequisites Check
```bash
aws --version    # AWS CLI
sam --version    # SAM CLI  
python --version # Python 3.7+
```

### 1. Deploy Everything
```bash
git clone <this-repo>
cd DataPipelineStreaming

# Deploy complete infrastructure
./scripts/deploy.sh
```

### 2. Generate Test Data
```bash
# Install dependencies
pip install -r data-generator/requirements.txt

# Start generating events
python data-generator/generate_events.py \
  --stream-name dev-ecommerce-events \
  --rate 30 \
  --duration 2
```

### 3. View Results
```bash
# Run comprehensive tests
./scripts/test_pipeline.sh

# View real-time logs
sam logs -n dev-ecommerce-event-processor --tail
```

**See [Quick Start Guide](docs/QUICK_START.md) for detailed walkthrough**

## 📊 What You Get

### Analytics Tables
| Table | Purpose | Sample Queries |
|-------|---------|----------------|
| **ProductMetrics** | Product performance analytics | Top sellers, conversion rates |
| **UserSessions** | User behavior tracking | Active users, session duration |
| **HourlyStats** | Time-based aggregations | Peak hours, daily trends |
| **Alerts** | Anomaly notifications | High-value purchases, fraud detection |

### Sample Analytics Outputs
```bash
# Top products by revenue
aws dynamodb scan --table-name dev-ProductMetrics \
  --projection-expression "product_name, total_revenue, purchase_count"

# Hourly sales trends  
aws dynamodb scan --table-name dev-HourlyStats \
  --projection-expression "hour_bucket, total_orders, total_revenue"
```

## 📁 Project Structure

```
DataPipelineStreaming/
├── 📊 data-generator/           # Event simulation
│   ├── generate_events.py       # Realistic e-commerce events
│   └── requirements.txt
├── ⚡ lambda-processor/         # Stream processing
│   ├── lambda_function.py       # Real-time analytics logic
│   └── requirements.txt
├── 🏗️ infrastructure/           # AWS resources
│   ├── template.yaml            # SAM/CloudFormation template
│   └── samconfig.toml           # Deployment configuration
├── 🔧 scripts/                  # Automation
│   ├── deploy.sh               # One-click deployment
│   ├── test_pipeline.sh        # End-to-end testing
│   └── cleanup.sh              # Resource cleanup
└── 📚 docs/                     # Comprehensive guides
    ├── QUICK_START.md           # 10-minute setup
    ├── SETUP.md                 # Detailed installation
    ├── ARCHITECTURE.md          # Technical deep-dive
    ├── LEARNING_GUIDE.md        # Progressive exercises
    └── ANALYTICS_QUERIES.md     # Sample queries
```

## 💰 Cost Optimization

### AWS Free Tier Limits
- **Kinesis**: 1M records/month (≈385 events/hour)
- **Lambda**: 1M requests + 400K GB-seconds/month
- **DynamoDB**: 25GB storage + 200M requests/month
- **CloudWatch**: 5GB logs + basic monitoring

### Estimated Costs
- **This project**: ~$0/month within free tier
- **Production scale**: $10-50/month for 10x traffic
- **Enterprise scale**: $100-500/month for 100x traffic

## 📖 Learning Path

### 🎯 Beginner (Week 1)
- [x] Deploy and run the basic pipeline
- [x] Understand each AWS service's role
- [x] Generate events and view results
- [x] Read CloudWatch logs and metrics

### 🎯 Intermediate (Week 2-3)
- [x] Modify event schemas and processing logic
- [x] Add custom analytics and metrics
- [x] Implement performance optimizations
- [x] Build custom monitoring dashboards

### 🎯 Advanced (Week 4+)
- [x] Add machine learning for anomaly detection
- [x] Implement multi-region deployment
- [x] Build real-time web dashboard
- [x] Integrate with external systems

**See [Learning Guide](docs/LEARNING_GUIDE.md) for hands-on exercises**

## 🎓 Skills You'll Learn

### Technical Skills
- **Serverless Architecture**: Event-driven design patterns
- **Stream Processing**: Real-time data ingestion and processing
- **NoSQL Modeling**: DynamoDB schema design and optimization
- **Infrastructure as Code**: CloudFormation/SAM deployment
- **Monitoring**: CloudWatch dashboards, alarms, and logging

### Business Skills  
- **Product Analytics**: KPIs, conversion funnels, cohort analysis
- **Customer Insights**: User behavior patterns and segmentation
- **Operational Metrics**: Performance monitoring and alerting
- **Cost Management**: AWS billing optimization and monitoring

## 🛠️ Advanced Usage

### Scale Up Production
```bash
# Increase throughput
aws kinesis update-shard-count \
  --stream-name ecommerce-events \
  --target-shard-count 5

# Add Lambda concurrency
aws lambda put-provisioned-concurrency-config \
  --function-name ecommerce-processor \
  --provisioned-concurrency-config AllocatedConcurrency=100
```

### Custom Analytics
```python
# Add to lambda_function.py
def calculate_customer_lifetime_value(user_events):
    # Your CLV calculation logic
    return clv_score

def detect_fraud_patterns(purchase_event):
    # Your fraud detection logic  
    return is_suspicious
```

### Integration Examples
```bash
# Export to S3 for data lake
aws dynamodb backup-table --table-name ProductMetrics \
  --backup-name daily-backup-$(date +%Y%m%d)

# Connect to BI tools
aws quicksight create-data-source \
  --data-source-id ecommerce-analytics
```

## 🤝 Contributing

We welcome contributions! Areas for enhancement:

- **New Event Types**: Social features, recommendations, reviews
- **Advanced Analytics**: ML models, predictive analytics, forecasting  
- **Visualizations**: React/Vue dashboards, QuickSight integration
- **Integrations**: Slack alerts, email notifications, webhooks
- **Performance**: Caching layers, query optimizations, cost reduction

## 📞 Support & Resources

### Documentation
- 📋 [Quick Start](docs/QUICK_START.md) - Get running in 10 minutes
- 🔧 [Setup Guide](docs/SETUP.md) - Detailed installation instructions  
- 🏗️ [Architecture](docs/ARCHITECTURE.md) - Technical deep-dive
- 📚 [Learning Guide](docs/LEARNING_GUIDE.md) - Progressive exercises
- 🔍 [Sample Queries](docs/ANALYTICS_QUERIES.md) - Analytics examples

### Community & Learning
- **AWS Documentation**: [Kinesis](https://docs.aws.amazon.com/kinesis/) | [Lambda](https://docs.aws.amazon.com/lambda/) | [DynamoDB](https://docs.aws.amazon.com/dynamodb/)
- **Certifications**: AWS Solutions Architect | Data Analytics Specialty
- **Books**: "Designing Data-Intensive Applications" | "Streaming Systems"

### Troubleshooting
```bash
# Check deployment status
aws cloudformation describe-stacks --stack-name ecommerce-analytics-pipeline

# View error logs
sam logs -n dev-ecommerce-event-processor --filter ERROR

# Test connectivity
aws kinesis describe-stream --stream-name dev-ecommerce-events
```

---

## 🎉 Ready to Build?

```bash
# Get started now!
git clone <this-repo>
cd DataPipelineStreaming
./scripts/deploy.sh
```

**Build something amazing with real-time data! 🚀**