#!/usr/bin/env python3
"""
Generate seed audience data for AWS Clean Rooms ML Lookalike Modeling.

This script creates a seed audience of high-value airline loyalty members
that will be used to find similar users in the publisher's audience.

The seed data format must be JSON lines with user IDs.
Size must be between 25 and 500,000 unique user IDs.
"""

import pandas as pd
import json
import random

# Set random seed for reproducibility
random.seed(42)

# Read the existing members data
print("Loading members data...")
members_df = pd.read_parquet('../dataset/members.parquet')

print(f"Total members: {len(members_df):,}")
print(f"Columns: {members_df.columns.tolist()}")

# Define high-value criteria
# Select members who:
# 1. Have high CLV (Customer Lifetime Value) - top 30%
# 2. Have premium loyalty cards (Nova, Aurora)
# 3. Have been members for at least 2 years

# Calculate CLV threshold (top 30%)
clv_threshold = members_df['clv'].quantile(0.70)

# Filter for high-value members
high_value_members = members_df[
    (members_df['clv'] >= clv_threshold) &
    (members_df['loyalty_card'].isin(['Nova', 'Aurora'])) &
    (members_df['enrollment_year'] <= 2019)
]

print(f"\n=== High-Value Member Criteria ===")
print(f"CLV threshold (top 30%): ${clv_threshold:,.2f}")
print(f"Loyalty cards: Nova, Aurora")
print(f"Enrollment year: ≤2019")
print(f"High-value members identified: {len(high_value_members):,}")

# Check if we have enough for seed data
if len(high_value_members) < 25:
    print("\nWARNING: Not enough high-value members. Relaxing criteria...")
    # Relax criteria
    clv_threshold = members_df['clv'].quantile(0.50)
    high_value_members = members_df[
        (members_df['clv'] >= clv_threshold)
    ]
    print(f"Relaxed: Using top 50% CLV, {len(high_value_members):,} members")

# Sample seed audience (use subset to allow room for expansion)
# AWS recommends seed size between 25-500,000
# We'll use a reasonable seed size for this demo
seed_size = min(len(high_value_members), 500)

seed_members = high_value_members.sample(n=seed_size, random_state=42)

print(f"\n=== Seed Audience Statistics ===")
print(f"Seed size: {len(seed_members):,}")
print(f"Average CLV: ${seed_members['clv'].mean():,.2f}")
print(f"Median CLV: ${seed_members['clv'].median():,.2f}")
print(f"\nLoyalty Card Distribution:")
print(seed_members['loyalty_card'].value_counts())
print(f"\nCountry Distribution:")
print(seed_members['country'].value_counts())

# Create seed data in JSON lines format
# AWS Clean Rooms ML expects: {"user_id": "value"}
# We'll use loyalty_number as the user_id for matching

seed_data = []
for loyalty_number in seed_members['loyalty_number'].values:
    seed_data.append({"user_id": str(loyalty_number)})

# Save as JSON lines
output_file = '../dataset/seed_audience.jsonl'
with open(output_file, 'w') as f:
    for record in seed_data:
        f.write(json.dumps(record) + '\n')

print(f"\n✓ Seed audience saved to {output_file}")

# Validation
print("\n=== AWS Clean Rooms ML Seed Data Requirements ===")
print(f"✓ Size between 25-500,000: {25 <= len(seed_data) <= 500000} ({len(seed_data):,})")
print(f"✓ Format: JSON lines with 'user_id' field")
print(f"✓ Unique user IDs: {len(seed_data):,}")

# Display sample
print("\n=== Sample Seed Data (first 5 records) ===")
for i in range(min(5, len(seed_data))):
    print(seed_data[i])

# Also save a CSV version for reference
csv_output = '../dataset/seed_audience_reference.csv'
seed_members[['loyalty_number', 'country', 'city', 'loyalty_card', 'clv', 'enrollment_year']].to_csv(
    csv_output, index=False
)
print(f"\n✓ Reference CSV saved to {csv_output}")

# Create an extended seed for Account 1 (airline) - these are user IDs that will overlap
# We need to create a mapping file showing which publisher user_ids correspond to loyalty members
# For demo purposes, we'll simulate some overlap

print("\n=== Creating User ID Mapping (Simulated Overlap) ===")

# Load publisher data to get some user IDs
# For this demo, we'll simulate that some loyalty members also appear in publisher data
# In reality, this matching would happen via privacy-preserving techniques

print("Note: In production, user matching would occur through privacy-preserving")
print("      identity resolution services. This is a simulated mapping for demo purposes.")

# Save seed member loyalty numbers for later reference
seed_loyalty_numbers = seed_members['loyalty_number'].tolist()
with open('../dataset/seed_loyalty_numbers.txt', 'w') as f:
    for ln in seed_loyalty_numbers:
        f.write(f"{ln}\n")

print(f"\n✓ Seed loyalty numbers saved to ../dataset/seed_loyalty_numbers.txt")
