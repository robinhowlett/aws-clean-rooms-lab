data "aws_caller_identity" "account_1" {}

data "aws_caller_identity" "account_2" {
  provider = aws.account_2
}

data "aws_region" "current" {}

data "terraform_remote_state" "prepare_glue_database" {
  backend = "local"

  config = {
    path = "${path.module}/../../00-prepare-glue-database/terraform.tfstate"
  }
}

resource "random_string" "uid" {
  length  = 4
  upper   = false
  special = false
}

# Create Clean Rooms collaboration for lookalike modeling
resource "aws_cleanrooms_collaboration" "lookalike_collab" {
  name                     = "clean_rooms_lab_collab_04_lookalike"
  description              = "Lookalike modeling collaboration between advertiser and publisher"
  creator_member_abilities = []
  creator_display_name     = "advertiser"
  query_log_status         = "ENABLED"

  member {
    account_id       = data.aws_caller_identity.account_2.account_id
    display_name     = "publisher"
    member_abilities = []
  }
}

# Account 1 (Advertiser) membership - seed data provider
resource "aws_cloudformation_stack" "collab_membership_account_1" {
  name          = "aws-clean-rooms-lab-lookalike-membership-adv-${random_string.uid.id}"
  template_body = file("${path.module}/templates/create-collaboration-membership.yaml")

  parameters = {
    CollaborationId = aws_cleanrooms_collaboration.lookalike_collab.id
    RetainPolicy    = "Retain"
  }
}

# Account 2 (Publisher) membership - training data provider
resource "aws_cloudformation_stack" "collab_membership_account_2" {
  provider = aws.account_2

  name          = "aws-clean-rooms-lab-lookalike-membership-pub-${random_string.uid.id}"
  template_body = file("${path.module}/templates/create-collaboration-membership.yaml")

  parameters = {
    CollaborationId    = aws_cleanrooms_collaboration.lookalike_collab.id
    CreateResultConfig = "True"
    ResultBucketName   = data.terraform_remote_state.prepare_glue_database.outputs.query_result_bucket_account_2.id
    RetainPolicy       = "Delete"
  }
}

# IAM role for Clean Rooms ML to access training data (Account 2 - Publisher)
resource "aws_iam_role" "training_data_role_account_2" {
  provider = aws.account_2

  name = "aws-clean-rooms-ml-training-data-role-${random_string.uid.id}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "cleanrooms-ml.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })
}

resource "aws_iam_role_policy" "training_data_policy_account_2" {
  provider = aws.account_2

  name = "training-data-access-policy"
  role = aws_iam_role.training_data_role_account_2.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "glue:GetDatabase",
          "glue:GetTable",
          "glue:GetPartitions"
        ]
        Resource = [
          "arn:aws:glue:${data.aws_region.current.name}:${data.aws_caller_identity.account_2.account_id}:catalog",
          data.terraform_remote_state.prepare_glue_database.outputs.glue_database_account_2.arn,
          data.terraform_remote_state.prepare_glue_database.outputs.publisher_engagement_table.arn
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:ListBucket"
        ]
        Resource = [
          data.terraform_remote_state.prepare_glue_database.outputs.data_bucket_account_2.arn,
          "${data.terraform_remote_state.prepare_glue_database.outputs.data_bucket_account_2.arn}/*"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "s3:PutObject"
        ]
        Resource = [
          "${data.terraform_remote_state.prepare_glue_database.outputs.data_bucket_account_2.arn}/cleanrooms-ml/*"
        ]
      }
    ]
  })
}

# Note: The AWS Clean Rooms ML resources (AudienceModel, ConfiguredAudienceModel)
# are created via AWS Console or CloudFormation templates due to limited Terraform support.
# See README for manual configuration steps.
