# Architecture Overview

This document describes the architecture, data flow, and design decisions for the Real-time E-commerce Analytics Pipeline.

## High-Level Architecture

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

## Components Deep Dive

### 1. Data Generator (`data-generator/`)

**Purpose**: Simulates realistic e-commerce user behavior

**Key Features**:
- Generates 3 event types: `product_view`, `add_to_cart`, `purchase`
- Simulates user sessions and realistic behavior patterns
- Configurable event rates and product catalogs
- Partitions events by user_id for session consistency

**Event Schema**:
```json
{
  "event_type": "product_view|add_to_cart|purchase",
  "event_id": "unique-uuid",
  "timestamp": "2024-01-15T10:30:00Z",
  "user_id": "user_12345",
  "session_id": "sess_abc123",
  "product_id": "prod_67890",
  "product_name": "Wireless Headphones",
  "category": "electronics",
  "price": 79.99
}
```

### 2. Kinesis Data Stream

**Purpose**: Ingests and buffers real-time event streams

**Configuration**:
- **Shard Count**: 1 (optimized for free tier)
- **Retention**: 24 hours
- **Encryption**: KMS with AWS managed keys
- **Partitioning**: By user_id for session consistency

**Capacity Planning**:
- 1 shard = 1,000 records/second OR 1 MB/second
- Free tier = 1M PUT records/month
- Recommended rate: ~50 events/minute for learning

### 3. Lambda Function (`lambda-processor/`)

**Purpose**: Real-time event processing and analytics generation

**Key Capabilities**:
- Processes Kinesis records in micro-batches
- Updates multiple DynamoDB tables atomically
- Implements real-time aggregations
- Detects anomalies and generates alerts
- Handles errors gracefully with DLQ

**Processing Logic**:
```python
# For each event:
1. Update user session tracking
2. Process event-specific metrics:
   - product_view → view_count, hourly_stats
   - add_to_cart → cart_additions  
   - purchase → revenue, conversion_rates
3. Check for anomalies (high-value purchases, rapid activity)
4. Write alerts if thresholds exceeded
```

**Performance**:
- **Memory**: 256 MB (optimized for cost)
- **Timeout**: 30 seconds
- **Concurrency**: Matches Kinesis shard count (1)
- **Error Handling**: Dead letter queue for failed records

### 4. DynamoDB Tables

#### ProductMetrics Table
**Purpose**: Real-time product analytics

| Attribute | Type | Description |
|-----------|------|-------------|
| product_id (PK) | String | Unique product identifier |
| product_name | String | Product display name |
| category | String | Product category |
| price | Number | Product price |
| view_count | Number | Total views |
| cart_additions | Number | Times added to cart |
| purchase_count | Number | Total purchases |
| total_revenue | Number | Revenue generated |
| last_viewed | String | Last view timestamp |

#### UserSessions Table  
**Purpose**: User behavior tracking

| Attribute | Type | Description |
|-----------|------|-------------|
| user_id (PK) | String | Unique user identifier |
| session_id | String | Current session ID |
| last_activity | String | Last event timestamp |
| total_events | Number | Total events by user |
| session_events | Number | Events in current session |
| device_type | String | User's device |
| ttl | Number | Auto-cleanup timestamp |

#### HourlyStats Table
**Purpose**: Time-based aggregations

| Attribute | Type | Description |
|-----------|------|-------------|
| hour_bucket (PK) | String | Hour key (YYYY-MM-DD-HH) |
| total_views | Number | Views in this hour |
| cart_additions | Number | Cart additions |
| total_orders | Number | Orders completed |
| total_revenue | Number | Revenue generated |
| last_updated | String | Last update timestamp |

#### Alerts Table
**Purpose**: Anomaly detection and notifications

| Attribute | Type | Description |
|-----------|------|-------------|
| alert_id (PK) | String | Unique alert identifier |
| alert_type | String | Type of alert |
| message | String | Human-readable message |
| timestamp | String | Alert creation time |
| event_data | Map | Related event data |
| status | String | Alert status (new/acknowledged) |

### 5. Monitoring & Alerting

**CloudWatch Integration**:
- Lambda execution logs and metrics
- Kinesis stream monitoring
- DynamoDB performance metrics
- Custom business metrics

**Alarms**:
- Lambda error rate > 5 errors in 5 minutes
- Kinesis incoming records = 0 (no data flowing)
- DynamoDB throttling events

## Data Flow

### Event Processing Flow
```
1. Data Generator creates event
   ↓
2. Event sent to Kinesis stream (partitioned by user_id)
   ↓  
3. Kinesis triggers Lambda with batch of events
   ↓
4. Lambda processes each event:
   a. Updates UserSessions table
   b. Updates event-specific metrics
   c. Updates hourly aggregations
   d. Checks for anomalies
   ↓
5. Results stored in DynamoDB
   ↓
6. CloudWatch logs metrics and potential alerts
```

### Example Processing Timeline
```
T+0ms:    Event generated and sent to Kinesis
T+100ms:  Kinesis buffers event (up to 5 seconds or 10 records)
T+200ms:  Lambda triggered with batch
T+500ms:  Lambda processes events and updates DynamoDB
T+600ms:  Processing complete, metrics available for queries
```

## Design Decisions

### 1. Why Kinesis vs SQS?
- **Real-time processing**: Kinesis offers lower latency
- **Multiple consumers**: Can add more processors later
- **Replay capability**: 24-hour retention for reprocessing
- **Ordering guarantees**: Per-partition ordering for user sessions

### 2. Why Lambda vs EC2/ECS?
- **Cost-effective**: Pay only for processing time
- **Auto-scaling**: Handles variable load automatically  
- **Serverless**: No infrastructure management
- **Perfect fit**: Event-driven, stateless processing

### 3. Why DynamoDB vs RDS?
- **Performance**: Consistent single-digit millisecond latency
- **Scaling**: Handles variable load without management
- **Cost**: Pay-per-use pricing model
- **Integration**: Native AWS service integration

### 4. Data Modeling Choices

**Denormalization Strategy**:
- Store aggregated metrics directly in tables
- Avoid complex joins for real-time queries
- Trade storage for query performance

**Partitioning Strategy**:
- UserSessions: By user_id for session lookups
- ProductMetrics: By product_id for product analytics
- HourlyStats: By time bucket for trend analysis

## Scalability Considerations

### Current Limits (Free Tier)
- **Kinesis**: 1M records/month = ~385 events/hour
- **Lambda**: 1M requests/month = ~1,370 invocations/hour  
- **DynamoDB**: 200M requests/month

### Scaling Path
1. **Phase 1** (Current): 1 shard, 50 events/minute
2. **Phase 2**: Multiple shards, 1000+ events/minute
3. **Phase 3**: Multiple streams, regional deployment
4. **Phase 4**: Multi-region, global scale

### Performance Optimizations
- **Kinesis**: Increase shard count for higher throughput
- **Lambda**: Adjust memory allocation and parallelization  
- **DynamoDB**: Use provisioned capacity for predictable load
- **Caching**: Add ElastiCache for frequently accessed data

## Security

### Data Protection
- **Encryption in transit**: HTTPS/TLS for all communications
- **Encryption at rest**: KMS encryption for Kinesis and DynamoDB
- **Access control**: IAM roles with least privilege

### Network Security
- **VPC deployment**: Optional for enhanced isolation
- **Security groups**: Restrict access to necessary ports
- **WAF integration**: For public-facing components

### Compliance Considerations
- **GDPR**: User data retention and deletion capabilities
- **PCI DSS**: If processing payment information
- **HIPAA**: If handling health-related data

## Monitoring Strategy

### Key Metrics
- **Business Metrics**: Orders/hour, revenue/hour, conversion rates
- **Technical Metrics**: Lambda duration, DynamoDB latency, error rates
- **Operational Metrics**: Cost per event, resource utilization

### Alerting Rules
- **Critical**: Lambda failures, DynamoDB throttling
- **Warning**: High latency, unusual traffic patterns
- **Info**: Daily/weekly summary reports

## Future Enhancements

### Short-term (1-2 weeks)
- Add data validation and schema enforcement
- Implement batch processing for historical data
- Create simple web dashboard for metrics

### Medium-term (1-2 months)  
- Add machine learning for advanced anomaly detection
- Implement real-time recommendations engine
- Add support for complex event processing

### Long-term (3+ months)
- Multi-region deployment for global scale
- Advanced analytics with Amazon QuickSight
- Integration with external systems (CRM, marketing tools)