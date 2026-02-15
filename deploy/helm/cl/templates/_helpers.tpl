{{- define "cl.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "cl.fullname" -}}
{{- if .Values.fullnameOverride -}}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" -}}
{{- else -}}
{{- printf "%s-%s" .Release.Name (include "cl.name" .) | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- end -}}

{{- define "cl.labels" -}}
app.kubernetes.io/name: {{ include "cl.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
helm.sh/chart: {{ printf "%s-%s" .Chart.Name .Chart.Version }}
{{- end -}}

{{- define "cl.selectorLabels" -}}
app.kubernetes.io/name: {{ include "cl.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}

{{- define "cl.postgresHost" -}}
{{- if .Values.externalServices.postgresHost -}}
{{- .Values.externalServices.postgresHost -}}
{{- else -}}
{{- printf "%s-postgresql" .Release.Name -}}
{{- end -}}
{{- end -}}

{{- define "cl.redisHost" -}}
{{- if .Values.externalServices.redisHost -}}
{{- .Values.externalServices.redisHost -}}
{{- else if .Values.redisStandalone.enabled -}}
{{- printf "%s-redis" (include "cl.fullname" .) -}}
{{- else -}}
{{- printf "%s-bitnamiRedis-master" .Release.Name -}}
{{- end -}}
{{- end -}}
