variable "aws_region" {
  description = "AWS Region"
  type        = string
  default     = "eu-central-1"
}

variable "project_name" {
  description = "Proje ismi prefix olarak kullanılacak"
  type        = string
  default     = "sqs-lambda-ddb-app"
}
