variable "project_name" {
  description = "Name des Projekts; wird als Prefix fuer Ressourcen-Namen verwendet."
  type        = string
  default     = "ris-dev2-mays-orders"

  # Naming-Safety (T013): ein vorhersagbarer, kompatibel nutzbarer Installationsname.
  # Kleinschreibung + Bindestrich ist über alle verwendeten Ressourcen hinweg gültig
  # (DynamoDB-Tabelle == project_name → min. 3 Zeichen; S3-Bucket ist kleinschreibungs-
  # pflichtig). Kein leading/trailing Bindestrich. Siehe terraform/README.md §9.
  validation {
    condition     = length(var.project_name) >= 3 && can(regex("^[a-z0-9][a-z0-9-]*$", var.project_name))
    error_message = "project_name muss mind. 3 Zeichen lang sein und darf nur Kleinbuchstaben, Ziffern und Bindestriche enthalten (kein fuehrender/trailender Bindestrich)."
  }
}

# MO-P0B: dokumentierte Zielversion der Bereitstellung. Wird als
# Terraform-Output `mo_version` im Remote-State abgelegt (State-Output, kein
# unabhaengiger Nachweis des laufenden Lambda-Codes).
variable "deployment_version" {
  description = "Semantische Version dieser Bereitstellung (major.minor.patch); wird als Output mo_version dokumentiert."
  type        = string
  default     = "0.1.0"

  validation {
    condition     = can(regex("^[0-9]+\\.[0-9]+\\.[0-9]+$", var.deployment_version))
    error_message = "deployment_version muss dem Format major.minor.patch entsprechen (z. B. 0.1.0)."
  }
}

variable "tags" {
  description = "Zusaetzliche Tags, die allen Ressourcen mitgegeben werden."
  type        = map(string)
  default     = {}
}

# T011-11 — CloudWatch Monitoring (Dashboard, Alarme, Logs)
# Fachquelle: monitoring/monitoring-design.md, cost/cost-analysis.md §2 CloudWatch.
# monitoring_enabled=false erzeugt KEINE Monitoring-Ressourcen (kostenbewusst);
# Standard ist aktiv, aber ohne unnötige Zusatzressourcen (kein SNS-Topic, keine
# Custom Metrics — siehe docs/reports/T011-11-CLOUDWATCH-MONITORING.md).
variable "monitoring_enabled" {
  description = "Erstellt CloudWatch-Dashboard, -Alarme und die Lambda-Log-Group (Retention)."
  type        = bool
  default     = true
}

variable "log_retention_days" {
  description = "CloudWatch-Log-Retention der Lambda-Log-Group in Tagen (kostenbewusst, monitoring-design.md §3)."
  type        = number
  default     = 7
}

variable "lambda_execution_boundary" {
  description = "Optional IAM permissions boundary ARN for the SQS worker Lambda role. If null, no permissions boundary is set."
  type        = string
  default     = null

  validation {
    condition     = var.lambda_execution_boundary == null || can(regex("^arn:aws:iam::[0-9]{12}:policy/", var.lambda_execution_boundary))
    error_message = "lambda_execution_boundary must be null or a valid IAM policy ARN (arn:aws:iam::<12-digit-account-id>:policy/<name>)."
  }
}

variable "additional_environment" {
  description = "Non-secret, non-reserved environment values for integrations such as RIS dispatch."
  type        = map(string)
  default     = {}
  validation {
    condition = alltrue([
      for key in keys(var.additional_environment) :
      can(regex("^[A-Za-z][A-Za-z0-9_]+$", key)) &&
      !startswith(upper(key), "AWS_") &&
      !startswith(upper(key), "ORDERS_") &&
      !startswith(upper(key), "PRIVACY_") &&
      !startswith(upper(key), "COGNITO_") &&
      !startswith(upper(key), "ORDER_RESULT_") &&
      !contains([
        "SQS_QUEUE_URL", "LAMBDA_TASK_ROOT", "LAMBDA_RUNTIME_DIR",
        "PATH", "TZ", "LANG", "HOME", "LD_LIBRARY_PATH", "NODE_PATH",
        "PYTHONPATH", "PYTHONHOME", "X_AMZN_TRACE_ID"
      ], upper(key))
    ])
    error_message = "additional_environment must not override reserved AWS, Orders, Privacy, Cognito, Result, or runtime variables."
  }
}

variable "enable_agent_transport" {
  description = "Creates the optional Orders-owned signed result queue and consumer."
  type        = bool
  default     = false
}

variable "ris_result_producer_role_arns" {
  description = "RIS IAM role ARNs allowed to send signed result messages."
  type        = list(string)
  default     = []
}

# MO-RC4-P02C: SQS-Zuverlaessigkeit. Fehlgeschlagene Auftraege landen in einer DLQ
# statt stillschweigend zu verschwinden; Ablaufzeiten sind konfigurierbar.
variable "sqs_message_retention_seconds" {
  description = "Aufbewahrung der Order-Queue in Sekunden (60..1209600). Default 4 Tage."
  type        = number
  default     = 345600
}

variable "sqs_dlq_message_retention_seconds" {
  description = "Aufbewahrung der Dead-Letter-Queue in Sekunden (60..1209600). Default 14 Tage."
  type        = number
  default     = 1209600
}

variable "sqs_visibility_timeout_seconds" {
  description = "Visibility Timeout der Order-Queue in Sekunden (0..43200). Sollte >= 6x Worker-Lambda-Timeout sein (Default 60 s bei 10 s Timeout)."
  type        = number
  default     = 60
}

variable "sqs_max_receive_count" {
  description = "Zustellversuche bis zur DLQ (1..1000). Default 1: erster Fehlversuch fuehrt beim naechsten Empfang in die DLQ."
  type        = number
  default     = 1
}

# Restore-safe erasure ledger remains disabled until retention/key policy is approved.
variable "erasure_ledger_enabled" {
  description = "Creates and wires the independent erasure ledger. Keep false until retention and key rules are approved."
  type        = bool
  default     = false
}

variable "erasure_ledger_hmac_secret_arn" {
  description = "Out-of-band managed HMAC key secret ARN; required only when erasure_ledger_enabled is true."
  type        = string
  default     = ""

  validation {
    condition = (
      var.erasure_ledger_hmac_secret_arn == "" ||
      can(regex("^arn:aws:secretsmanager:[a-z0-9-]+:[0-9]{12}:secret:[A-Za-z0-9/_+=.@-]{1,512}$", var.erasure_ledger_hmac_secret_arn))
    )
    error_message = "erasure_ledger_hmac_secret_arn must be empty or an exact Secrets Manager ARN."
  }
}

# Cognito-Bereitstellungsart (MAYS-ORDERS-EXTERNAL-COGNITO-INTEGRATION-01):
# null (Default) = MANAGED: das Modul erstellt und verwaltet den eigenen
# Cognito User Pool + App Client + Gruppe "staff" (bisheriges Verhalten).
# Objekt gesetzt  = EXTERNAL: ein vorhandener Pool/Client des integrierenden
# Projekts wird verwendet; das Modul erzeugt KEINE Cognito-Ressourcen und
# verändert KEINE fremden Ressourcen. Der JWT-Authorizer bleibt in beiden
# Varianten aktiv (fail-closed: unvollständige Referenzen werden abgelehnt).
variable "external_cognito" {
  description = "Externe Cognito-Referenzen (EXTERNAL) oder null fuer eigenen Pool (MANAGED, Standard)."
  type = object({
    user_pool_endpoint  = string # Pool-Endpoint OHNE Scheme (api-Modul ergaenzt https://)
    user_pool_client_id = string # App-Client-ID (Audience des JWT-Authorizers)
  })
  default = null

  validation {
    condition = var.external_cognito == null || (
      can(regex("^cognito-idp\\.[a-z0-9-]+\\.amazonaws\\.com/[a-zA-Z0-9_-]+$", var.external_cognito.user_pool_endpoint))
      && var.external_cognito.user_pool_client_id != ""
    )
    error_message = "external_cognito erfordert einen vollstaendigen user_pool_endpoint im Format 'cognito-idp.<region>.amazonaws.com/<pool-id>' (ohne https://) und eine nicht leere user_pool_client_id - unvollstaendige Referenzen werden fail-closed abgelehnt."
  }
}
