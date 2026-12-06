variable "project_name" {
  type = string
}

variable "environment" {
  type = string
}

variable "tags" {
  type    = map(string)
  default = {}
}

variable "cdn_enabled" {
  description = "Create the optional CloudFront/OAC public presentation endpoint."
  type        = bool
  default     = true
}
