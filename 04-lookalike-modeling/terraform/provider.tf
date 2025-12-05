terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.0"
    }
    time = {
      source  = "hashicorp/time"
      version = "~> 0.9"
    }
  }
}

provider "aws" {
  alias   = "account_1"
  profile = "aws-clean-rooms-lab-account-1"
  region  = "us-east-1"
}

provider "aws" {
  alias   = "account_2"
  profile = "aws-clean-rooms-lab-account-2"
  region  = "us-east-1"
}

provider "aws" {
  profile = "aws-clean-rooms-lab-account-1"
  region  = "us-east-1"
}
