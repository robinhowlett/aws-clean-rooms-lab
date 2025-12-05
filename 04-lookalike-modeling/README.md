# Lookalike Modeling for Advertising Audiences

In this session, we will explore **AWS Clean Rooms ML** and learn how to use **lookalike modeling** to expand advertising audiences in a privacy-preserving manner.

* [What is Lookalike Modeling?](#what-is-lookalike-modeling)
* [Scenario](#scenario)
* [How It Works](#how-it-works)
* [Setup](#setup)
   + [Automatic Deployment (Infrastructure)](#automatic-deployment-infrastructure)
   + [Manual Configuration (ML Resources)](#manual-configuration-ml-resources)
* [Exercise](#exercise)
* [Key Concepts](#key-concepts)

## What is Lookalike Modeling?

Lookalike modeling is a machine learning technique that identifies new potential customers who share similar characteristics with an existing high-value audience. In advertising, this helps brands:

- **Expand reach**: Find new prospects beyond their current customer base
- **Improve targeting**: Focus ad spend on users most likely to convert
- **Protect privacy**: Collaborate without sharing raw customer data

With **AWS Clean Rooms ML**, lookalike modeling enables two parties (e.g., an advertiser and a publisher) to:

1. **Advertiser** provides a "seed audience" (list of high-value customer IDs)
2. **Publisher** trains a lookalike model using their user engagement data
3. **Output**: Publisher identifies similar users in their audience, creating an expanded segment for targeted advertising

**Privacy benefits**: The advertiser never sees the publisher's raw user data, and the publisher never learns individual details about the advertiser's customers—only the matched segment.

## Scenario

In this session, we have two parties:

### Account 1: Advertiser (Airline Loyalty Program)
- Has a database of loyalty program members
- Wants to expand their audience to find new potential high-value customers
- Provides a **seed audience** of 500 high-value members (top CLV, premium cards)
- Goal: Find similar users in the publisher's audience to target with travel offers

### Account 2: Publisher (Travel Content Website)
- Operates a travel content website with ~150,000 users
- Has rich user engagement data (page views, article reads, video watches)
- Wants to monetize their audience through relevant advertising
- Provides **training data** for the lookalike model
- Goal: Help advertisers find relevant audiences while protecting user privacy

### Use Case

The airline wants to promote a new premium credit card to users who:
- Are interested in travel content
- Engage with luxury destinations and hotel reviews
- Have browsing patterns similar to existing high-value loyalty members

By using AWS Clean Rooms ML lookalike modeling, the airline can identify these prospects in the publisher's audience **without ever seeing** individual user browsing histories or personal data.

## How It Works

```
┌─────────────────────────────────────────────────────────────────────────┐
│                   AWS Clean Rooms ML Lookalike Workflow                  │
└─────────────────────────────────────────────────────────────────────────┘

Account 1 (Advertiser)              AWS Clean Rooms ML              Account 2 (Publisher)
┌──────────────────┐                                                ┌──────────────────┐
│ Seed Audience    │                                                │ Training Data    │
│ (500 high-value  │                                                │ (Publisher       │
│  loyalty members)│──────┐                                ┌────────│  engagement:     │
└──────────────────┘      │                                │        │  150K users,     │
                          │                                │        │  977K records)   │
                          ▼                                ▼        └──────────────────┘
                   ┌──────────────────────────────────────────┐
                   │    1. Create Audience Model              │
                   │       (Publisher trains on their data)   │
                   └──────────────────────────────────────────┘
                                      │
                                      ▼
                   ┌──────────────────────────────────────────┐
                   │    2. Configure Audience Model           │
                   │       (Set similarity threshold, etc.)   │
                   └──────────────────────────────────────────┘
                                      │
                                      ▼
                   ┌──────────────────────────────────────────┐
                   │    3. Associate Model to Collaboration   │
                   │       (Make available to advertiser)     │
                   └──────────────────────────────────────────┘
                                      │
                                      ▼
Account 1 (Advertiser)
┌──────────────────┐         ┌──────────────────────────────────────────┐
│ Submit Seed Data │────────▶│    4. Generate Lookalike Segment         │
│ (JSON lines)     │         │       (Match seed to training data)      │
└──────────────────┘         └──────────────────────────────────────────┘
                                      │
                                      ▼
                   ┌──────────────────────────────────────────┐
                   │    5. Export Results                     │
                   │       (Similar user IDs → S3)            │
                   └──────────────────────────────────────────┘
                                      │
                                      ▼
Account 1 (Advertiser)         Account 2 (Publisher)
┌──────────────────┐          ┌──────────────────┐
│ Receives:        │          │ Receives:        │
│ - Similarity     │          │ - Matched user   │
│   scores         │          │   segment        │
│ - Segment size   │          │ - Performance    │
│                  │          │   metrics        │
└──────────────────┘          └──────────────────┘
```

## Setup

### Automatic Deployment (Infrastructure)

This will set up the base infrastructure (collaboration, memberships, IAM roles).

1. Make sure you have completed [**Session 0: Prepare Glue database**](/00-prepare-glue-database) deployment.

2. Run the following scripts to deploy resources:

   ```bash
   cd 04-lookalike-modeling/terraform/
   terraform init
   terraform apply -auto-approve
   ```

3. Note the outputs, particularly the collaboration ID and membership IDs.

### Manual Configuration (ML Resources)

Due to limited Terraform support for AWS Clean Rooms ML, we'll configure the lookalike model through the AWS Console.

#### Step 1: Create Training Dataset (Account 2 - Publisher)

1. **Login** to AWS Clean Rooms console using **account 2** (Publisher) credentials.

2. Navigate to **Machine learning** → **Training datasets**.

3. Click **Create training dataset**.

   - **Name**: `publisher-engagement-training`
   - **Description**: `User engagement data for travel content`
   - **Database**: `aws-clean-rooms-lab`
   - **Table**: `publisher_engagement`

4. **Configure columns**:
   - **User identifier column**: `user_id`
   - **Item identifier column**: `item_id`
   - **Timestamp column**: `timestamp`

   **Optional feature columns** (include these for better model accuracy):
   - `interaction_type` (categorical)
   - `content_category` (categorical)
   - `device_type` (categorical)
   - `time_spent_seconds` (numerical)
   - `engagement_score` (numerical)

5. Click **Create training dataset**.

#### Step 2: Create Audience Model (Account 2 - Publisher)

1. Still in **account 2**, navigate to **Machine learning** → **Audience models**.

2. Click **Create audience model**.

   - **Name**: `travel-lookalike-model`
   - **Description**: `Lookalike model for travel content engagement`
   - **Training dataset**: Select `publisher-engagement-training` (created in Step 1)
   - **Model type**: `Lookalike`

3. **Training configuration** (defaults are usually good):
   - The model will train on user-item interaction patterns
   - Training typically takes 2-4 hours depending on data size

4. Click **Create and train model**.

5. **Wait** for training to complete. You can monitor progress in the console.

#### Step 3: Configure Audience Model (Account 2 - Publisher)

Once training completes:

1. Navigate to the trained model: **Machine learning** → **Audience models** → `travel-lookalike-model`.

2. Click **Create configured audience model**.

   - **Name**: `travel-lookalike-configured`
   - **Description**: `Configured lookalike model for advertising collaboration`

   **Output configuration**:
   - **Minimum matching seed size**: `25` (minimum overlap required between seed and training data)
   - **Similarity threshold**: `0.7` (similarity score 0-1; higher = more similar)

   **Sharing configuration**:
   - **Share audience metrics**: `Yes` (allows advertiser to see segment size, similarity scores)
   - **Share audience members**: `Yes` (required for advertiser to receive matched user IDs)

3. Click **Create configured audience model**.

#### Step 4: Associate Model to Collaboration (Account 2 - Publisher)

1. Still in **account 2**, go to **Collaborations** → `clean_rooms_lab_collab_04_lookalike`.

2. Navigate to the **Machine learning** tab.

3. Click **Associate configured audience model**.

   - **Configured audience model**: Select `travel-lookalike-configured`
   - **Association name**: `travel-lookalike-association`
   - **Description**: `Lookalike model for advertiser collaboration`

4. Click **Associate**.

5. The model is now available to the advertiser (account 1).

#### Step 5: Generate Lookalike Segment (Account 1 - Advertiser)

1. **Login** to AWS Clean Rooms console using **account 1** (Advertiser) credentials.

2. Navigate to **Collaborations** → `clean_rooms_lab_collab_04_lookalike`.

3. Go to the **Machine learning** tab.

4. You should see the associated model `travel-lookalike-association`.

5. Click **Generate audience**.

   - **Seed data source**: `Amazon S3`
   - **S3 URI**: `s3://<your-account-1-data-bucket>/lookalike-modeling/seed/seed_audience.jsonl`

     **Tip**: Get the bucket name from the Terraform output or Session 0 deployment.

     Example: `s3://123456789012-aws-clean-rooms-lab-data-abcd/lookalike-modeling/seed/seed_audience.jsonl`

   - **Seed data format**: `JSON lines`
   - **User ID field**: `user_id`

6. **Output configuration**:
   - **Output S3 location**: `s3://<your-account-1-result-bucket>/lookalike-segments/`
   - **Output format**: `CSV`

7. Click **Generate audience**.

8. The job will run for several minutes. You can monitor progress in the console.

#### Step 6: Review Results (Account 1 - Advertiser)

1. Once complete, navigate to **Amazon S3** console in **account 1**.

2. Go to your result bucket → `lookalike-segments/` folder.

3. Download the output CSV file.

4. The file contains:
   - **user_id**: Matched user IDs from the publisher's audience
   - **similarity_score**: How similar each user is to your seed audience (0-1)
   - **rank**: Ranking of users by similarity

## Exercise

### Exercise 1: Analyze the Lookalike Segment

1. Download the lookalike segment results from S3.

2. Examine the output:
   ```bash
   # View first 10 matches
   head -10 lookalike_segment_output.csv
   ```

3. **Questions**:
   - How many users were matched?
   - What is the similarity score distribution?
   - How many users have similarity ≥ 0.8 (high similarity)?

4. Try creating a chart:
   ```python
   import pandas as pd
   import matplotlib.pyplot as plt

   df = pd.read_csv('lookalike_segment_output.csv')
   df['similarity_score'].hist(bins=20)
   plt.xlabel('Similarity Score')
   plt.ylabel('Number of Users')
   plt.title('Lookalike Segment Similarity Distribution')
   plt.show()
   ```

### Exercise 2: Experiment with Different Thresholds

1. In **account 2** (Publisher), modify the configured audience model:
   - **Settings** → **Edit**
   - Change **similarity threshold** to `0.9` (very strict)

2. Re-generate the audience in **account 1**.

3. Compare results:
   - How does segment size change?
   - How do similarity scores change?
   - What's the trade-off between reach and precision?

### Exercise 3: Test with Different Seed Audiences

1. Create a new seed audience with different criteria:
   ```python
   # Example: Select members from specific cities
   seed_cities = members_df[members_df['city'].isin(['Toronto', 'Vancouver'])]

   # Or: Select members with specific enrollment patterns
   seed_recent = members_df[members_df['enrollment_year'] >= 2020]
   ```

2. Generate new lookalike segments.

3. Analyze how seed characteristics affect model outputs.

### Exercise 4: Privacy Analysis

1. **Question**: What information does the advertiser learn about the publisher's users?

   <details>
   <summary>Answer</summary>

   The advertiser only learns:
   - User IDs that match the criteria (but these are publisher's IDs, not linked to PII)
   - Similarity scores (aggregated similarity, not individual behaviors)
   - Segment size

   The advertiser does NOT learn:
   - Individual browsing histories
   - Content preferences
   - Engagement patterns
   - Any demographic information
   </details>

2. **Question**: What prevents the advertiser from reverse-engineering the publisher's data?

   <details>
   <summary>Answer</summary>

   - Minimum matching seed size (prevents small group queries)
   - Similarity threshold (filters out low-confidence matches)
   - Aggregated scoring (model outputs similarity, not raw features)
   - No access to training data or model weights
   </details>

## Key Concepts

### Training Data Requirements

For AWS Clean Rooms ML lookalike models:
- **Minimum users**: 100,000 unique user IDs with ≥2 interactions each
- **Minimum records**: 1,000,000 total interaction records
- **Required columns**: `user_id`, `item_id`, `timestamp`
- **Optional features**: Categorical or numerical features improve accuracy

### Seed Data Requirements

- **Format**: JSON lines with `user_id` field
- **Size**: Between 25 and 500,000 unique user IDs
- **Matching**: Must have overlap with training data user IDs

### Model Parameters

**Minimum Matching Seed Size**:
- Minimum number of seed users that must match training data
- Higher values = more privacy protection, but requires larger overlap
- Typical range: 25-100

**Similarity Threshold**:
- Score from 0.0 (least similar) to 1.0 (most similar)
- Controls the precision vs. reach trade-off
- `0.7` = balanced, `0.8+` = high precision, `0.5-` = high reach

### Cost Considerations

AWS Clean Rooms ML pricing includes:
- **Model training**: One-time charge per model (based on data size)
- **Audience generation**: Per-segment generation charge
- **Data transfer**: S3 storage and transfer costs

See [AWS Clean Rooms ML Pricing](https://aws.amazon.com/clean-rooms/pricing/) for current rates.

### Privacy Protections

1. **No raw data sharing**: Only model outputs (user IDs + scores) are shared
2. **Minimum match thresholds**: Prevents small group identification
3. **Aggregation**: Similarity scores are computed on aggregated patterns
4. **Access controls**: IAM policies restrict who can access models and segments
5. **Audit logs**: Query logs track all model usage

## Next Steps

After completing this session, explore:
- **Session 5**: Custom Model Training (bring your own ML model)
- **Session 7**: Synthetic Dataset Generation (privacy-enhanced training)
- **Session 8**: Cryptographic Computing (C3R) with encrypted data

## Additional Resources

- [AWS Clean Rooms ML Documentation](https://docs.aws.amazon.com/clean-rooms/latest/userguide/machine-learning.html)
- [Working with Lookalike Models](https://docs.aws.amazon.com/clean-rooms/latest/userguide/create-ml-model.html)
- [Seed Data Requirements](https://docs.aws.amazon.com/clean-rooms/latest/userguide/ml-seed-data-requirements.html)
- [Training Data Requirements](https://docs.aws.amazon.com/clean-rooms/latest/userguide/ml-training-data-requirements.html)
