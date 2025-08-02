#!/usr/bin/env python3
"""
E-commerce Event Data Generator for Kinesis Stream
Simulates realistic user behavior patterns for testing the analytics pipeline.
"""

import json
import random
import time
import uuid
from datetime import datetime, timezone
from typing import Dict, List, Any
import boto3
from botocore.exceptions import ClientError
import argparse


class EcommerceEventGenerator:
    """Generates realistic e-commerce events for testing."""
    
    def __init__(self, stream_name: str, region: str = 'us-east-1'):
        self.kinesis_client = boto3.client('kinesis', region_name=region)
        self.stream_name = stream_name
        
        # Product catalog for realistic data
        self.products = [
            {"id": "prod_001", "name": "Wireless Headphones", "category": "electronics", "price": 79.99},
            {"id": "prod_002", "name": "Laptop Stand", "category": "accessories", "price": 45.00},
            {"id": "prod_003", "name": "Coffee Mug", "category": "home", "price": 12.99},
            {"id": "prod_004", "name": "Bluetooth Speaker", "category": "electronics", "price": 129.99},
            {"id": "prod_005", "name": "Desk Lamp", "category": "home", "price": 34.50},
            {"id": "prod_006", "name": "Phone Case", "category": "accessories", "price": 19.99},
            {"id": "prod_007", "name": "Gaming Mouse", "category": "electronics", "price": 89.99},
            {"id": "prod_008", "name": "Water Bottle", "category": "home", "price": 24.99},
        ]
        
        # User pool for session simulation
        self.active_users = {}
        self.user_preferences = {}
        
    def generate_user_id(self) -> str:
        """Generate or reuse existing user ID to simulate sessions."""
        if random.random() < 0.7 and self.active_users:  # 70% chance to reuse existing user
            return random.choice(list(self.active_users.keys()))
        
        user_id = f"user_{uuid.uuid4().hex[:8]}"
        self.active_users[user_id] = {
            "session_id": f"sess_{uuid.uuid4().hex[:8]}",
            "session_start": datetime.now(timezone.utc),
            "events_in_session": 0
        }
        
        # Generate user preferences for realistic behavior
        self.user_preferences[user_id] = {
            "preferred_categories": random.choices(
                ["electronics", "home", "accessories"], 
                weights=[0.4, 0.3, 0.3], 
                k=random.randint(1, 2)
            ),
            "price_sensitivity": random.choice(["low", "medium", "high"]),
            "engagement_level": random.choice(["browser", "engaged", "buyer"])
        }
        
        return user_id
    
    def get_product_for_user(self, user_id: str) -> Dict[str, Any]:
        """Select product based on user preferences."""
        user_prefs = self.user_preferences.get(user_id, {})
        preferred_categories = user_prefs.get("preferred_categories", ["electronics"])
        
        # Filter products by user preferences
        relevant_products = [
            p for p in self.products 
            if p["category"] in preferred_categories
        ]
        
        if not relevant_products:
            relevant_products = self.products
            
        return random.choice(relevant_products)
    
    def generate_product_view_event(self, user_id: str) -> Dict[str, Any]:
        """Generate a product view event."""
        product = self.get_product_for_user(user_id)
        session_info = self.active_users[user_id]
        
        return {
            "event_type": "product_view",
            "event_id": str(uuid.uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "user_id": user_id,
            "session_id": session_info["session_id"],
            "product_id": product["id"],
            "product_name": product["name"],
            "category": product["category"],
            "price": product["price"],
            "page_source": random.choice(["search", "category", "recommendation", "direct"]),
            "device_type": random.choice(["desktop", "mobile", "tablet"]),
            "user_agent": "EcommerceApp/1.0"
        }
    
    def generate_add_to_cart_event(self, user_id: str, product_id: str = None) -> Dict[str, Any]:
        """Generate an add to cart event."""
        if product_id:
            product = next((p for p in self.products if p["id"] == product_id), None)
        else:
            product = self.get_product_for_user(user_id)
            
        session_info = self.active_users[user_id]
        quantity = random.choices([1, 2, 3], weights=[0.7, 0.2, 0.1])[0]
        
        return {
            "event_type": "add_to_cart",
            "event_id": str(uuid.uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "user_id": user_id,
            "session_id": session_info["session_id"],
            "product_id": product["id"],
            "product_name": product["name"],
            "category": product["category"],
            "price": product["price"],
            "quantity": quantity,
            "cart_total_items": random.randint(1, 5)
        }
    
    def generate_purchase_event(self, user_id: str) -> Dict[str, Any]:
        """Generate a purchase event."""
        # Simulate multiple items in purchase
        items = []
        total_amount = 0
        
        for _ in range(random.randint(1, 3)):
            product = self.get_product_for_user(user_id)
            quantity = random.randint(1, 2)
            item_total = product["price"] * quantity
            
            items.append({
                "product_id": product["id"],
                "product_name": product["name"],
                "category": product["category"],
                "price": product["price"],
                "quantity": quantity,
                "item_total": round(item_total, 2)
            })
            total_amount += item_total
        
        session_info = self.active_users[user_id]
        
        return {
            "event_type": "purchase",
            "event_id": str(uuid.uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "user_id": user_id,
            "session_id": session_info["session_id"],
            "order_id": f"order_{uuid.uuid4().hex[:8]}",
            "items": items,
            "total_amount": round(total_amount, 2),
            "currency": "USD",
            "payment_method": random.choice(["credit_card", "debit_card", "paypal"]),
            "is_first_purchase": random.choice([True, False]),
            "discount_applied": random.choice([0, 5, 10, 15]) if random.random() < 0.3 else 0
        }
    
    def generate_event(self) -> Dict[str, Any]:
        """Generate a random event based on realistic user behavior patterns."""
        user_id = self.generate_user_id()
        session_info = self.active_users[user_id]
        user_prefs = self.user_preferences[user_id]
        
        # Increment events in session
        session_info["events_in_session"] += 1
        
        # Determine event type based on user behavior and session progress
        engagement_level = user_prefs["engagement_level"]
        events_in_session = session_info["events_in_session"]
        
        # Event probabilities based on user type and session progress
        if engagement_level == "browser":
            weights = [0.85, 0.10, 0.05]  # Mostly views, few cart additions, rare purchases
        elif engagement_level == "engaged":
            weights = [0.60, 0.30, 0.10]  # More balanced behavior
        else:  # buyer
            weights = [0.40, 0.35, 0.25]  # Higher conversion rate
        
        # Adjust weights based on session progress
        if events_in_session > 5:
            weights[2] *= 2  # Increase purchase probability in longer sessions
            weights = [w / sum(weights) for w in weights]  # Normalize
        
        event_type = random.choices(
            ["product_view", "add_to_cart", "purchase"],
            weights=weights
        )[0]
        
        if event_type == "product_view":
            return self.generate_product_view_event(user_id)
        elif event_type == "add_to_cart":
            return self.generate_add_to_cart_event(user_id)
        else:
            return self.generate_purchase_event(user_id)
    
    def send_event_to_kinesis(self, event: Dict[str, Any]) -> bool:
        """Send event to Kinesis stream."""
        try:
            response = self.kinesis_client.put_record(
                StreamName=self.stream_name,
                Data=json.dumps(event, default=str),
                PartitionKey=event["user_id"]  # Partition by user for session consistency
            )
            
            print(f"✅ Sent {event['event_type']} event: {event['event_id']}")
            return True
            
        except ClientError as e:
            print(f"❌ Error sending event: {e}")
            return False
    
    def cleanup_old_sessions(self):
        """Remove old inactive sessions to prevent memory buildup."""
        current_time = datetime.now(timezone.utc)
        inactive_users = []
        
        for user_id, session_info in self.active_users.items():
            session_duration = (current_time - session_info["session_start"]).total_seconds()
            if session_duration > 1800:  # 30 minutes
                inactive_users.append(user_id)
        
        for user_id in inactive_users:
            del self.active_users[user_id]
            if user_id in self.user_preferences:
                del self.user_preferences[user_id]
    
    def run(self, events_per_minute: int = 30, duration_minutes: int = 60):
        """Run the event generator."""
        print(f"🚀 Starting event generation...")
        print(f"📊 Rate: {events_per_minute} events/minute for {duration_minutes} minutes")
        print(f"📡 Stream: {self.stream_name}")
        print("-" * 50)
        
        event_interval = 60.0 / events_per_minute  # seconds between events
        total_events = 0
        start_time = time.time()
        end_time = start_time + (duration_minutes * 60)
        
        try:
            while time.time() < end_time:
                event = self.generate_event()
                
                if self.send_event_to_kinesis(event):
                    total_events += 1
                
                # Cleanup old sessions periodically
                if total_events % 100 == 0:
                    self.cleanup_old_sessions()
                
                # Wait for next event
                time.sleep(event_interval)
            
        except KeyboardInterrupt:
            print("\n🛑 Stopping event generation...")
        
        elapsed_time = time.time() - start_time
        print(f"\n📈 Generation complete!")
        print(f"📊 Total events sent: {total_events}")
        print(f"⏱️  Duration: {elapsed_time:.1f} seconds")
        print(f"📈 Average rate: {total_events / (elapsed_time / 60):.1f} events/minute")


def main():
    parser = argparse.ArgumentParser(description="Generate e-commerce events for Kinesis")
    parser.add_argument("--stream-name", default="ecommerce-events", help="Kinesis stream name")
    parser.add_argument("--region", default="us-east-1", help="AWS region")
    parser.add_argument("--rate", type=int, default=30, help="Events per minute")
    parser.add_argument("--duration", type=int, default=60, help="Duration in minutes")
    
    args = parser.parse_args()
    
    generator = EcommerceEventGenerator(args.stream_name, args.region)
    generator.run(args.rate, args.duration)


if __name__ == "__main__":
    main()