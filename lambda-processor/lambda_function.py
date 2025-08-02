"""
Real-time E-commerce Analytics Lambda Processor
Processes Kinesis events and writes analytics to DynamoDB
"""

import json
import boto3
import base64
from datetime import datetime, timezone
from decimal import Decimal
from typing import Dict, List, Any, Optional
import logging
import os

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize AWS clients
dynamodb = boto3.resource('dynamodb')

# DynamoDB table names from environment variables
PRODUCT_METRICS_TABLE = os.environ.get('PRODUCT_METRICS_TABLE', 'ProductMetrics')
USER_SESSIONS_TABLE = os.environ.get('USER_SESSIONS_TABLE', 'UserSessions')
HOURLY_STATS_TABLE = os.environ.get('HOURLY_STATS_TABLE', 'HourlyStats')
ALERTS_TABLE = os.environ.get('ALERTS_TABLE', 'Alerts')

# Get table references
product_metrics_table = dynamodb.Table(PRODUCT_METRICS_TABLE)
user_sessions_table = dynamodb.Table(USER_SESSIONS_TABLE)
hourly_stats_table = dynamodb.Table(HOURLY_STATS_TABLE)
alerts_table = dynamodb.Table(ALERTS_TABLE)


class EcommerceAnalyticsProcessor:
    """Processes e-commerce events and generates real-time analytics."""
    
    def __init__(self):
        self.high_value_threshold = Decimal('500.00')  # Alert threshold for high-value purchases
        self.rapid_events_threshold = 10  # Alert threshold for rapid events from same user
    
    def process_product_view(self, event: Dict[str, Any]) -> None:
        """Process product view event and update metrics."""
        try:
            product_id = event['product_id']
            category = event['category']
            price = Decimal(str(event['price']))
            timestamp = event['timestamp']
            
            # Update product metrics
            response = product_metrics_table.update_item(
                Key={'product_id': product_id},
                UpdateExpression="""
                    SET 
                        product_name = :name,
                        category = :category,
                        price = :price,
                        last_viewed = :timestamp
                    ADD 
                        view_count :one,
                        total_views_today :one
                """,
                ExpressionAttributeValues={
                    ':name': event['product_name'],
                    ':category': category,
                    ':price': price,
                    ':timestamp': timestamp,
                    ':one': 1
                },
                ReturnValues='ALL_NEW'
            )
            
            # Update hourly stats
            hour_key = datetime.fromisoformat(timestamp.replace('Z', '+00:00')).strftime('%Y-%m-%d-%H')
            hourly_stats_table.update_item(
                Key={'hour_bucket': hour_key},
                UpdateExpression="""
                    ADD 
                        total_views :one,
                        unique_products_viewed :zero
                    SET 
                        last_updated = :timestamp
                """,
                ExpressionAttributeValues={
                    ':one': 1,
                    ':zero': 0,
                    ':timestamp': timestamp
                }
            )
            
            logger.info(f"Processed product view for {product_id}")
            
        except Exception as e:
            logger.error(f"Error processing product view: {str(e)}")
            raise
    
    def process_add_to_cart(self, event: Dict[str, Any]) -> None:
        """Process add to cart event and update metrics."""
        try:
            product_id = event['product_id']
            quantity = event['quantity']
            timestamp = event['timestamp']
            
            # Update product metrics
            product_metrics_table.update_item(
                Key={'product_id': product_id},
                UpdateExpression="""
                    ADD 
                        cart_additions :one,
                        total_quantity_added :quantity
                    SET 
                        last_added_to_cart = :timestamp
                """,
                ExpressionAttributeValues={
                    ':one': 1,
                    ':quantity': quantity,
                    ':timestamp': timestamp
                }
            )
            
            # Update hourly stats
            hour_key = datetime.fromisoformat(timestamp.replace('Z', '+00:00')).strftime('%Y-%m-%d-%H')
            hourly_stats_table.update_item(
                Key={'hour_bucket': hour_key},
                UpdateExpression='ADD cart_additions :one',
                ExpressionAttributeValues={':one': 1}
            )
            
            logger.info(f"Processed add to cart for {product_id}")
            
        except Exception as e:
            logger.error(f"Error processing add to cart: {str(e)}")
            raise
    
    def process_purchase(self, event: Dict[str, Any]) -> None:
        """Process purchase event and update metrics."""
        try:
            user_id = event['user_id']
            order_id = event['order_id']
            total_amount = Decimal(str(event['total_amount']))
            items = event['items']
            timestamp = event['timestamp']
            
            # Process each item in the purchase
            for item in items:
                product_id = item['product_id']
                quantity = item['quantity']
                item_total = Decimal(str(item['item_total']))
                
                # Update product metrics
                product_metrics_table.update_item(
                    Key={'product_id': product_id},
                    UpdateExpression="""
                        ADD 
                            purchase_count :one,
                            total_revenue :revenue,
                            total_quantity_sold :quantity
                        SET 
                            last_purchased = :timestamp
                    """,
                    ExpressionAttributeValues={
                        ':one': 1,
                        ':revenue': item_total,
                        ':quantity': quantity,
                        ':timestamp': timestamp
                    }
                )
            
            # Update hourly stats
            hour_key = datetime.fromisoformat(timestamp.replace('Z', '+00:00')).strftime('%Y-%m-%d-%H')
            hourly_stats_table.update_item(
                Key={'hour_bucket': hour_key},
                UpdateExpression="""
                    ADD 
                        total_orders :one,
                        total_revenue :revenue
                    SET 
                        last_updated = :timestamp
                """,
                ExpressionAttributeValues={
                    ':one': 1,
                    ':revenue': total_amount,
                    ':timestamp': timestamp
                }
            )
            
            # Check for high-value purchase alert
            if total_amount >= self.high_value_threshold:
                self.create_alert(
                    alert_type='high_value_purchase',
                    message=f'High-value purchase: ${total_amount} by user {user_id}',
                    event_data={
                        'user_id': user_id,
                        'order_id': order_id,
                        'amount': float(total_amount),
                        'timestamp': timestamp
                    }
                )
            
            logger.info(f"Processed purchase {order_id} for ${total_amount}")
            
        except Exception as e:
            logger.error(f"Error processing purchase: {str(e)}")
            raise
    
    def update_user_session(self, event: Dict[str, Any]) -> None:
        """Update user session information."""
        try:
            user_id = event['user_id']
            session_id = event['session_id']
            event_type = event['event_type']
            timestamp = event['timestamp']
            
            # Update or create user session
            user_sessions_table.update_item(
                Key={'user_id': user_id},
                UpdateExpression="""
                    SET 
                        session_id = :session_id,
                        last_activity = :timestamp,
                        device_type = :device_type
                    ADD 
                        total_events :one,
                        session_events :one
                """,
                ExpressionAttributeValues={
                    ':session_id': session_id,
                    ':timestamp': timestamp,
                    ':device_type': event.get('device_type', 'unknown'),
                    ':one': 1
                }
            )
            
            # Count events per user in short time window to detect rapid activity
            # This is a simplified version - in production, you'd use a sliding window
            current_session_events = self.get_session_event_count(user_id)
            
            if current_session_events > self.rapid_events_threshold:
                self.create_alert(
                    alert_type='rapid_user_activity',
                    message=f'User {user_id} has {current_session_events} events in current session',
                    event_data={
                        'user_id': user_id,
                        'session_id': session_id,
                        'event_count': current_session_events,
                        'timestamp': timestamp
                    }
                )
            
        except Exception as e:
            logger.error(f"Error updating user session: {str(e)}")
            raise
    
    def get_session_event_count(self, user_id: str) -> int:
        """Get current session event count for a user."""
        try:
            response = user_sessions_table.get_item(Key={'user_id': user_id})
            if 'Item' in response:
                return response['Item'].get('session_events', 0)
            return 0
        except Exception as e:
            logger.error(f"Error getting session event count: {str(e)}")
            return 0
    
    def create_alert(self, alert_type: str, message: str, event_data: Dict[str, Any]) -> None:
        """Create an alert for unusual activity."""
        try:
            alert_id = f"{alert_type}_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}_{event_data.get('user_id', 'unknown')}"
            
            alerts_table.put_item(
                Item={
                    'alert_id': alert_id,
                    'alert_type': alert_type,
                    'message': message,
                    'timestamp': datetime.now(timezone.utc).isoformat(),
                    'event_data': event_data,
                    'status': 'new'
                }
            )
            
            logger.warning(f"Alert created: {message}")
            
        except Exception as e:
            logger.error(f"Error creating alert: {str(e)}")
    
    def process_event(self, event: Dict[str, Any]) -> None:
        """Process a single e-commerce event."""
        event_type = event.get('event_type')
        
        # Update user session for all events
        self.update_user_session(event)
        
        # Process based on event type
        if event_type == 'product_view':
            self.process_product_view(event)
        elif event_type == 'add_to_cart':
            self.process_add_to_cart(event)
        elif event_type == 'purchase':
            self.process_purchase(event)
        else:
            logger.warning(f"Unknown event type: {event_type}")


def lambda_handler(event, context):
    """Main Lambda handler for processing Kinesis events."""
    processor = EcommerceAnalyticsProcessor()
    
    # Process records from Kinesis
    for record in event['Records']:
        try:
            # Decode the Kinesis data
            kinesis_data = record['kinesis']['data']
            decoded_data = base64.b64decode(kinesis_data).decode('utf-8')
            event_data = json.loads(decoded_data)
            
            logger.info(f"Processing event: {event_data.get('event_type')} - {event_data.get('event_id')}")
            
            # Process the event
            processor.process_event(event_data)
            
        except Exception as e:
            logger.error(f"Error processing record: {str(e)}")
            logger.error(f"Record data: {record}")
            # Continue processing other records even if one fails
            continue
    
    return {
        'statusCode': 200,
        'body': json.dumps({
            'message': f'Successfully processed {len(event["Records"])} records'
        })
    }