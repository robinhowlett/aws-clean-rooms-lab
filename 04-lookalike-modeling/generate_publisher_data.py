#!/usr/bin/env python3
"""
Generate synthetic publisher engagement data for AWS Clean Rooms ML Lookalike Modeling.

This script creates realistic user-item interaction data for a travel content publisher.
The data represents user engagement with travel articles, videos, and destination guides.

Requirements for AWS Clean Rooms ML:
- Minimum 100,000 unique user IDs with at least 2 interactions each
- Minimum 1 million total records
- Required columns: user_id, item_id (interaction), timestamp
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import string

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Configuration
NUM_USERS = 150000  # More than minimum 100,000
AVG_INTERACTIONS_PER_USER = 8  # Ensures >2 interactions per user
TOTAL_RECORDS = NUM_USERS * AVG_INTERACTIONS_PER_USER  # ~1.2M records

# Content categories for travel publisher
CONTENT_CATEGORIES = [
    'destinations',
    'hotels',
    'flights',
    'activities',
    'travel-tips',
    'reviews',
    'deals',
    'guides'
]

# Device types
DEVICE_TYPES = ['desktop', 'mobile', 'tablet']

# Interaction types
INTERACTION_TYPES = ['page_view', 'video_watch', 'article_read', 'image_gallery', 'click']

def generate_user_id():
    """Generate a realistic user ID (alphanumeric)"""
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=12))

def generate_item_id(category):
    """Generate content item ID based on category"""
    return f"{category}_{random.randint(1000, 9999)}"

def generate_timestamp():
    """Generate timestamp within last 6 months"""
    days_ago = random.randint(0, 180)
    hours_ago = random.randint(0, 23)
    minutes_ago = random.randint(0, 59)
    seconds_ago = random.randint(0, 59)

    timestamp = datetime.now() - timedelta(
        days=days_ago,
        hours=hours_ago,
        minutes=minutes_ago,
        seconds=seconds_ago
    )
    return timestamp.strftime('%Y-%m-%d %H:%M:%S')

print("Generating publisher engagement data...")
print(f"Target: {NUM_USERS:,} unique users with ~{AVG_INTERACTIONS_PER_USER} interactions each")
print(f"Total records: ~{TOTAL_RECORDS:,}")

# Generate user base
user_ids = [generate_user_id() for _ in range(NUM_USERS)]

# Generate interactions
data = []
interaction_id_counter = 1

for user_idx, user_id in enumerate(user_ids):
    if user_idx % 10000 == 0:
        print(f"Processing user {user_idx:,}/{NUM_USERS:,}...")

    # Each user gets between 2-20 interactions (skewed towards lower numbers)
    num_interactions = max(2, int(np.random.exponential(scale=5)) + 2)

    # User preferences (some users prefer certain categories)
    preferred_category = random.choice(CONTENT_CATEGORIES)
    preferred_device = random.choice(DEVICE_TYPES)

    for _ in range(num_interactions):
        # 60% chance of interacting with preferred category
        if random.random() < 0.6:
            category = preferred_category
        else:
            category = random.choice(CONTENT_CATEGORIES)

        # 70% chance of using preferred device
        if random.random() < 0.7:
            device = preferred_device
        else:
            device = random.choice(DEVICE_TYPES)

        interaction_type = random.choice(INTERACTION_TYPES)
        item_id = generate_item_id(category)
        timestamp = generate_timestamp()

        # Time spent in seconds (varies by interaction type)
        if interaction_type == 'page_view':
            time_spent = random.randint(10, 300)
        elif interaction_type == 'video_watch':
            time_spent = random.randint(30, 600)
        elif interaction_type == 'article_read':
            time_spent = random.randint(60, 900)
        elif interaction_type == 'image_gallery':
            time_spent = random.randint(20, 180)
        else:  # click
            time_spent = random.randint(1, 30)

        # Engagement score (0-100)
        engagement_score = min(100, int(np.random.gamma(shape=3, scale=20)))

        data.append({
            'user_id': user_id,
            'item_id': item_id,
            'timestamp': timestamp,
            'interaction_type': interaction_type,
            'content_category': category,
            'device_type': device,
            'time_spent_seconds': time_spent,
            'engagement_score': engagement_score,
            'interaction_id': f'int_{interaction_id_counter:08d}'
        })

        interaction_id_counter += 1

print(f"\nGenerated {len(data):,} total interactions")

# Create DataFrame
df = pd.DataFrame(data)

# Sort by timestamp
df['timestamp_dt'] = pd.to_datetime(df['timestamp'])
df = df.sort_values('timestamp_dt')
df = df.drop('timestamp_dt', axis=1)

# Reorder columns to match AWS Clean Rooms ML requirements
# Put required columns first: user_id, item_id, timestamp
df = df[['user_id', 'item_id', 'timestamp', 'interaction_type',
         'content_category', 'device_type', 'time_spent_seconds',
         'engagement_score', 'interaction_id']]

# Validation
unique_users = df['user_id'].nunique()
interactions_per_user = df.groupby('user_id').size()
users_with_min_interactions = (interactions_per_user >= 2).sum()

print("\n=== Dataset Validation ===")
print(f"Total records: {len(df):,}")
print(f"Unique users: {unique_users:,}")
print(f"Users with ≥2 interactions: {users_with_min_interactions:,} ({users_with_min_interactions/unique_users*100:.1f}%)")
print(f"Average interactions per user: {interactions_per_user.mean():.1f}")
print(f"Median interactions per user: {interactions_per_user.median():.0f}")
print(f"Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")

# Check AWS Clean Rooms ML requirements
print("\n=== AWS Clean Rooms ML Requirements ===")
print(f"✓ Minimum 100,000 unique users: {unique_users >= 100000} ({unique_users:,})")
print(f"✓ Minimum 1M records: {len(df) >= 1000000} ({len(df):,})")
print(f"✓ Users with ≥2 interactions: {users_with_min_interactions >= 100000} ({users_with_min_interactions:,})")
print(f"✓ Has user_id column: True")
print(f"✓ Has item_id column: True")
print(f"✓ Has timestamp column: True")

# Save to Parquet
output_file = '../dataset/publisher_engagement.parquet'
df.to_parquet(output_file, engine='pyarrow', index=False, compression='snappy')
print(f"\n✓ Data saved to {output_file}")

# Display sample
print("\n=== Sample Data ===")
print(df.head(10).to_string())

print("\n=== Data Types ===")
print(df.dtypes)

print("\n=== Category Distribution ===")
print(df['content_category'].value_counts())
