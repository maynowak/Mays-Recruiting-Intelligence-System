variable "project_name" {
  description = "Name des Projekts; wird als Prefix fuer Ressourcen-Namen verwendet."
  type        = string
}

variable "tags" {
  description = "Zusaetzliche Tags, die den IAM-Ressourcen mitgegeben werden."
  type        = map(string)
  default     = {}
}

variable "s3_bucket_arn" {
  description = "ARN des S3-Buckets fuer S3-Berechtigungen in der IAM-Policy."
  type        = string
}

variable "environment" {
  type = string
}

variable "aws_region" {
  type = string
}
