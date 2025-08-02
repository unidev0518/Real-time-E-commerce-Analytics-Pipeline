# Analytics Queries

This document provides sample queries and analytics patterns for the E-commerce Analytics Pipeline.

## DynamoDB Query Patterns

### Product Analytics

#### Top Products by Views
```bash
aws dynamodb scan \
  --table-name dev-ProductMetrics \
  --projection-expression "product_id, product_name, view_count" \
  --output table | sort -k3 -nr
```

#### Products by Revenue
```bash
aws dynamodb scan \
  --table-name dev-ProductMetrics \
  --filter-expression "attribute_exists(total_revenue)" \
  --projection-expression "product_id, product_name, total_revenue, purchase_count" \
  --output table
```

#### Category Performance
```bash
aws dynamodb scan \
  --table-name dev-ProductMetrics \
  --projection-expression "category, view_count, purchase_count, total_revenue" \
  --output table | awk '{print $2}' | sort | uniq -c
```

#### Conversion Rates
```python
# Python script to calculate conversion rates
import boto3

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('dev-ProductMetrics')

response = table.scan(
    ProjectionExpression='product_id, product_name, view_count, purchase_count'
)

for item in response['Items']:
    views = item.get('view_count', 0)
    purchases = item.get('purchase_count', 0)
    
    if views > 0:
        conversion_rate = (purchases / views) * 100
        print(f"{item['product_name']}: {conversion_rate:.2f}% conversion")
```

### User Behavior Analytics

#### Active Users
```bash
aws dynamodb scan \
  --table-name dev-UserSessions \
  --filter-expression "last_activity > :timestamp" \
  --expression-attribute-values '{":timestamp":{"S":"2024-01-15T00:00:00Z"}}' \
  --output table
```

#### User Engagement Levels
```bash
aws dynamodb scan \
  --table-name dev-UserSessions \
  --projection-expression "user_id, total_events, session_events" \
  --output table
```

#### Device Type Distribution
```python
# Python script for device analytics
import boto3
from collections import Counter

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('dev-UserSessions')

response = table.scan(
    ProjectionExpression='device_type'
)

devices = [item.get('device_type', 'unknown') for item in response['Items']]
device_counts = Counter(devices)

for device, count in device_counts.items():
    print(f"{device}: {count} sessions")
```

### Time-based Analytics

#### Hourly Traffic Patterns
```bash
aws dynamodb scan \
  --table-name dev-HourlyStats \
  --projection-expression "hour_bucket, total_views, total_orders, total_revenue" \
  --output table | sort -k2
```

#### Peak Hours Analysis
```python
# Find peak traffic hours
import boto3

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('dev-HourlyStats')

response = table.scan()
hours_data = []

for item in response['Items']:
    hour = item['hour_bucket']
    views = item.get('total_views', 0)
    hours_data.append((hour, views))

# Sort by views descending
hours_data.sort(key=lambda x: x[1], reverse=True)

print("Top 5 Peak Hours:")
for hour, views in hours_data[:5]:
    print(f"{hour}: {views} views")
```

#### Revenue Trends
```bash
# Get revenue by hour for trend analysis
aws dynamodb scan \
  --table-name dev-HourlyStats \
  --filter-expression "attribute_exists(total_revenue)" \
  --projection-expression "hour_bucket, total_revenue" \
  --output json | jq '.Items | sort_by(.hour_bucket.S)'
```

## Advanced Analytics

### Customer Lifetime Value (CLV)
```python
import boto3
from decimal import Decimal

def calculate_clv():
    dynamodb = boto3.resource('dynamodb')
    sessions_table = dynamodb.Table('dev-UserSessions')
    
    # Get all users and their total events
    response = sessions_table.scan(
        ProjectionExpression='user_id, total_events'
    )
    
    # Simple CLV calculation (events * average value per event)
    avg_value_per_event = Decimal('2.50')  # Adjust based on your data
    
    clv_data = []
    for item in response['Items']:
        user_id = item['user_id']
        total_events = item.get('total_events', 0)
        clv = total_events * avg_value_per_event
        clv_data.append((user_id, float(clv)))
    
    # Sort by CLV descending
    clv_data.sort(key=lambda x: x[1], reverse=True)
    
    print("Top 10 Users by CLV:")
    for user_id, clv in clv_data[:10]:
        print(f"{user_id}: ${clv:.2f}")

calculate_clv()
```

### Cohort Analysis
```python
import boto3
from datetime import datetime, timedelta
from collections import defaultdict

def cohort_analysis():
    dynamodb = boto3.resource('dynamodb')
    sessions_table = dynamodb.Table('dev-UserSessions')
    
    # Get user first seen dates (simplified - in reality, track signup date)
    response = sessions_table.scan()
    
    cohorts = defaultdict(list)
    
    for item in response['Items']:
        user_id = item['user_id']
        # In real implementation, you'd track actual signup date
        # For demo, using current session data
        first_seen = datetime.now().strftime('%Y-%m-%d')
        total_events = item.get('total_events', 0)
        
        cohorts[first_seen].append({
            'user_id': user_id,
            'events': total_events
        })
    
    print("Cohort Analysis:")
    for date, users in cohorts.items():
        avg_events = sum(u['events'] for u in users) / len(users)
        print(f"{date}: {len(users)} users, avg {avg_events:.1f} events")

cohort_analysis()
```

### Funnel Analysis
```python
def analyze_funnel():
    """Analyze conversion funnel: Views -> Cart -> Purchase"""
    import boto3
    
    dynamodb = boto3.resource('dynamodb')
    metrics_table = dynamodb.Table('dev-ProductMetrics')
    
    response = metrics_table.scan()
    
    total_views = 0
    total_cart_additions = 0
    total_purchases = 0
    
    for item in response['Items']:
        total_views += item.get('view_count', 0)
        total_cart_additions += item.get('cart_additions', 0)
        total_purchases += item.get('purchase_count', 0)
    
    print("Conversion Funnel Analysis:")
    print(f"Total Views: {total_views}")
    print(f"Cart Additions: {total_cart_additions}")
    print(f"Purchases: {total_purchases}")
    
    if total_views > 0:
        view_to_cart = (total_cart_additions / total_views) * 100
        cart_to_purchase = (total_purchases / total_cart_additions) * 100 if total_cart_additions > 0 else 0
        view_to_purchase = (total_purchases / total_views) * 100
        
        print(f"\nConversion Rates:")
        print(f"View to Cart: {view_to_cart:.2f}%")
        print(f"Cart to Purchase: {cart_to_purchase:.2f}%")
        print(f"View to Purchase: {view_to_purchase:.2f}%")

analyze_funnel()
```

## Anomaly Detection Queries

### High-Value Purchases
```bash
aws dynamodb scan \
  --table-name dev-Alerts \
  --filter-expression "alert_type = :type" \
  --expression-attribute-values '{":type":{"S":"high_value_purchase"}}' \
  --output table
```

### Rapid User Activity
```bash
aws dynamodb scan \
  --table-name dev-Alerts \
  --filter-expression "alert_type = :type" \
  --expression-attribute-values '{":type":{"S":"rapid_user_activity"}}' \
  --output table
```

### Recent Anomalies (Last Hour)
```python
import boto3
from datetime import datetime, timedelta

def recent_anomalies():
    dynamodb = boto3.resource('dynamodb')
    alerts_table = dynamodb.Table('dev-Alerts')
    
    # Calculate timestamp for 1 hour ago
    one_hour_ago = (datetime.utcnow() - timedelta(hours=1)).isoformat()
    
    response = alerts_table.scan(
        FilterExpression='#ts > :timestamp',
        ExpressionAttributeNames={'#ts': 'timestamp'},
        ExpressionAttributeValues={':timestamp': one_hour_ago}
    )
    
    print(f"Anomalies in the last hour: {len(response['Items'])}")
    for alert in response['Items']:
        print(f"- {alert['alert_type']}: {alert['message']}")

recent_anomalies()
```

## Business Intelligence Queries

### Daily Sales Summary
```python
def daily_sales_summary():
    import boto3
    from datetime import datetime
    
    dynamodb = boto3.resource('dynamodb')
    hourly_table = dynamodb.Table('dev-HourlyStats')
    
    # Get today's hour buckets
    today = datetime.now().strftime('%Y-%m-%d')
    
    response = hourly_table.scan(
        FilterExpression='begins_with(hour_bucket, :date)',
        ExpressionAttributeValues={':date': today}
    )
    
    total_orders = sum(item.get('total_orders', 0) for item in response['Items'])
    total_revenue = sum(float(item.get('total_revenue', 0)) for item in response['Items'])
    total_views = sum(item.get('total_views', 0) for item in response['Items'])
    
    print(f"Daily Summary for {today}:")
    print(f"Total Views: {total_views}")
    print(f"Total Orders: {total_orders}")
    print(f"Total Revenue: ${total_revenue:.2f}")
    print(f"Average Order Value: ${total_revenue/total_orders:.2f}" if total_orders > 0 else "No orders")

daily_sales_summary()
```

### Product Performance Report
```python
def product_performance_report():
    import boto3
    
    dynamodb = boto3.resource('dynamodb')
    metrics_table = dynamodb.Table('dev-ProductMetrics')
    
    response = metrics_table.scan()
    
    products = []
    for item in response['Items']:
        product_data = {
            'id': item['product_id'],
            'name': item.get('product_name', 'Unknown'),
            'category': item.get('category', 'Unknown'),
            'views': item.get('view_count', 0),
            'purchases': item.get('purchase_count', 0),
            'revenue': float(item.get('total_revenue', 0))
        }
        
        # Calculate metrics
        if product_data['views'] > 0:
            product_data['conversion_rate'] = (product_data['purchases'] / product_data['views']) * 100
        else:
            product_data['conversion_rate'] = 0
            
        products.append(product_data)
    
    # Sort by revenue
    products.sort(key=lambda x: x['revenue'], reverse=True)
    
    print("Product Performance Report:")
    print("-" * 80)
    print(f"{'Product':<20} {'Views':<8} {'Purchases':<10} {'Revenue':<10} {'Conv %':<8}")
    print("-" * 80)
    
    for product in products[:10]:  # Top 10
        print(f"{product['name'][:19]:<20} {product['views']:<8} {product['purchases']:<10} ${product['revenue']:<9.2f} {product['conversion_rate']:<7.1f}%")

product_performance_report()
```

## Export Queries

### Export to CSV
```python
import boto3
import csv
from datetime import datetime

def export_product_metrics_to_csv():
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table('dev-ProductMetrics')
    
    response = table.scan()
    
    filename = f"product_metrics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    with open(filename, 'w', newline='') as csvfile:
        fieldnames = ['product_id', 'product_name', 'category', 'view_count', 
                     'cart_additions', 'purchase_count', 'total_revenue']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        
        for item in response['Items']:
            row = {
                'product_id': item.get('product_id', ''),
                'product_name': item.get('product_name', ''),
                'category': item.get('category', ''),
                'view_count': item.get('view_count', 0),
                'cart_additions': item.get('cart_additions', 0),
                'purchase_count': item.get('purchase_count', 0),
                'total_revenue': float(item.get('total_revenue', 0))
            }
            writer.writerow(row)
    
    print(f"Data exported to {filename}")

export_product_metrics_to_csv()
```

## CloudWatch Insights Queries

### Lambda Performance Analysis
```sql
fields @timestamp, @message
| filter @message like /Processing event/
| stats count() by bin(5m)
```

### Error Analysis
```sql
fields @timestamp, @message
| filter @message like /ERROR/
| sort @timestamp desc
| limit 20
```

### Event Type Distribution
```sql
fields @message
| filter @message like /Processing event/
| parse @message "Processing event: * -" as event_type
| stats count() by event_type
```

## Monitoring Queries

### Health Check Dashboard
```python
def health_check():
    import boto3
    from datetime import datetime, timedelta
    
    # Check recent Lambda invocations
    cloudwatch = boto3.client('cloudwatch')
    
    end_time = datetime.utcnow()
    start_time = end_time - timedelta(minutes=15)
    
    # Lambda invocations
    response = cloudwatch.get_metric_statistics(
        Namespace='AWS/Lambda',
        MetricName='Invocations',
        Dimensions=[
            {'Name': 'FunctionName', 'Value': 'dev-ecommerce-event-processor'}
        ],
        StartTime=start_time,
        EndTime=end_time,
        Period=300,
        Statistics=['Sum']
    )
    
    total_invocations = sum(point['Sum'] for point in response['Datapoints'])
    
    print(f"Health Check (Last 15 minutes):")
    print(f"Lambda Invocations: {total_invocations}")
    
    # Check for errors
    error_response = cloudwatch.get_metric_statistics(
        Namespace='AWS/Lambda',
        MetricName='Errors',
        Dimensions=[
            {'Name': 'FunctionName', 'Value': 'dev-ecommerce-event-processor'}
        ],
        StartTime=start_time,
        EndTime=end_time,
        Period=300,
        Statistics=['Sum']
    )
    
    total_errors = sum(point['Sum'] for point in error_response['Datapoints'])
    error_rate = (total_errors / total_invocations * 100) if total_invocations > 0 else 0
    
    print(f"Lambda Errors: {total_errors}")
    print(f"Error Rate: {error_rate:.2f}%")
    
    # Health status
    if error_rate < 1:
        print("Status: HEALTHY ✅")
    elif error_rate < 5:
        print("Status: WARNING ⚠️")
    else:
        print("Status: CRITICAL ❌")

health_check()
```

These queries provide a comprehensive foundation for analyzing your e-commerce streaming data. Modify them based on your specific analytics needs and business requirements!